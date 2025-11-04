"""
Decision 提取器
基于规则提取 + LLM 验证的混合方法
"""
import re
import json
from typing import Optional, Dict, List, Tuple
from dataclasses import dataclass, asdict

# 导入配置
from decision_extractor_config import (
    INTENT_PATTERNS,
    ACTION_PATTERNS,
    CONCRETE_OBJECT_PATTERNS,
    PENALTY_PATTERNS,
    CONFIDENCE_THRESHOLD,
    CONFIDENCE_WEIGHTS,
    SENTENCE_SPLIT_PATTERNS,
    PRIORITY_EXTRACTION_PATTERNS,
    CONFIG_VERSION
)


@dataclass
class DecisionExtraction:
    """Decision 提取结果"""
    decision_text: str
    analysis_text: str
    confidence: float
    matched_patterns: List[str]
    has_paragraph_break: bool
    extraction_source: str  # 'last_paragraph' or 'last_sentence'
    llm_validated: Optional[bool] = None
    llm_confidence: Optional[float] = None
    final_confidence: Optional[float] = None


class RuleBasedDecisionExtractor:
    """
    基于规则的 Decision 提取器

    核心逻辑：
    1. 优先查找包含"意图动词+行动动词"模式的文本
    2. 如果没找到，再判断是否有 \n\n，提取最后一段
    3. 否则提取最后一句
    4. 基于多种模式计算置信度

    配置从decision_extractor_config.py导入
    """
    
    def __init__(self):
        """
        初始化提取器，使用从decision_extractor_config.py导入的配置
        """
        # 使用导入的配置
        intent_patterns = INTENT_PATTERNS
        action_patterns = ACTION_PATTERNS
        concrete_patterns = CONCRETE_OBJECT_PATTERNS
        penalty_patterns = PENALTY_PATTERNS
        self.config_version = CONFIG_VERSION

        # 编译正则表达式
        self.intent_regex = self._compile_patterns(intent_patterns)
        self.action_regex = self._compile_patterns(action_patterns)
        self.object_regex = re.compile('|'.join(concrete_patterns))

        # 编译惩罚模式（每个类型单独编译）
        self.penalty_regexes = {}
        for category, data in penalty_patterns.items():
            self.penalty_regexes[category] = {
                'regex': re.compile('|'.join(data['patterns']), re.IGNORECASE),
                'penalty': data['penalty']
            }

        # 保存阈值
        self.confidence_threshold = CONFIDENCE_THRESHOLD
    
    def _compile_patterns(self, pattern_dict: Dict[str, List[str]]) -> re.Pattern:
        """编译中英文模式"""
        all_patterns = []
        for lang_patterns in pattern_dict.values():
            all_patterns.extend(lang_patterns)
        return re.compile('|'.join(all_patterns), re.IGNORECASE)
    
    def extract(self, thinking: str) -> Optional[DecisionExtraction]:
        """
        主提取方法
        
        核心逻辑：
        1. 优先查找包含"意图动词+行动动词"模式的文本
        2. 如果没找到，检查是否有 \n\n
        3. 有则提取最后一段，无则提取最后一句
        4. 基于模式计算置信度
        """
        if not thinking or len(thinking.strip()) < 5:
            return None
        
        thinking = thinking.strip()
        
        # Step 1: 优先尝试提取意图+行动模式
        candidate_text, analysis_text, source = self._extract_intent_action_pattern(thinking)
        has_para_break = '\n\n' in thinking
        
        # Step 2: 如果没找到意图+行动模式，使用原来的段落/句子逻辑
        if not candidate_text:
            if has_para_break:
                candidate_text, analysis_text = self._extract_last_paragraph(thinking)
                source = 'last_paragraph'
            else:
                candidate_text, analysis_text = self._extract_last_sentence(thinking)
                source = 'last_sentence'
        
        if not candidate_text:
            return None
        
        # Step 2: 计算基础置信度
        confidence, matched_patterns = self._calculate_confidence(
            candidate_text, 
            thinking,
            has_para_break
        )
        
        # Step 3: 应用惩罚（如果匹配负面模式）
        penalties_applied = []
        total_penalty = 0.0
        
        # 动态判断too_short惩罚
        if len(candidate_text) < 15:
            # 特殊豁免："现在/接下来+动词"模式（明确的简短决策）
            is_now_action = bool(re.search(
                r'^(现在|接下来|然后)\s*(推送|提交|创建|检查|运行|修改|添加|测试|重启|配置)',
                candidate_text
            ))
            
            if is_now_action:
                # 豁免too_short惩罚：这是明确的简短决策
                pass
            else:
                # 检查是否有明确行动词
                has_clear_action = bool(self.action_regex.search(candidate_text))
                
                if not has_clear_action:
                    # 短且模糊，应用惩罚
                    total_penalty += 0.15
                    penalties_applied.append("too_short_vague(-0.15)")
        
        # 应用其他惩罚
        has_completion_with_action = False
        for category, regex_data in self.penalty_regexes.items():
            if category == 'too_short_vague':
                # 已经动态处理，跳过
                continue
            
            if regex_data['regex'].search(candidate_text):
                penalty = regex_data['penalty']
                total_penalty += penalty
                penalties_applied.append(f"{category}(-{penalty:.2f})")
                
                if category == 'completion_with_action':
                    has_completion_with_action = True
        
        # 如果匹配了completion_with_action，移除completion_status惩罚（避免重复惩罚）
        if has_completion_with_action:
            for i, penalty_str in enumerate(penalties_applied):
                if penalty_str.startswith('completion_status'):
                    # 移除这个惩罚
                    total_penalty -= 0.5  # 减去completion_status的惩罚值
                    penalties_applied[i] = 'completion_status(-0.50)[removed by completion_with_action]'
                    break
        
        # 应用总惩罚
        if total_penalty > 0:
            confidence = max(0.0, confidence - total_penalty)
            matched_patterns.extend(penalties_applied)
        
        # Step 4: 低置信度直接返回 None
        if confidence < self.confidence_threshold:  # 使用配置的阈值
            return None
        
        return DecisionExtraction(
            decision_text=candidate_text,
            analysis_text=analysis_text,
            confidence=confidence,
            matched_patterns=matched_patterns,
            has_paragraph_break=has_para_break,
            extraction_source=source
        )
    
    def _extract_intent_action_pattern(self, thinking: str) -> Tuple[Optional[str], str, str]:
        """
        优先提取包含"意图动词+行动动词"模式的文本
        
        返回: (candidate_text, analysis_text, source)
        """
        # 最高优先级："现在/接下来+动词"模式（非常明确的决策）
        # 示例："现在推送到GitHub"、"接下来检查错误"
        now_action_pattern = r'(现在|接下来|然后)\s*([需要|推送|提交|创建|检查|运行|修改|添加|测试|重启|配置|验证].*?)(?:[。！]|$)'
        match = re.search(now_action_pattern, thinking)
        if match:
            action_text = match.group(0).strip()
            # 去除末尾标点
            action_text = re.sub(r'[。！]+$', '', action_text).strip()
            if len(action_text) >= 5:  # 至少5个字符
                analysis = thinking[:match.start()]
                return action_text, analysis, 'now_action'
        
        # 特殊处理："已完成陈述 + 新行动"模式
        # 示例："好的，我已经创建了文档。现在让我创建总结。"
        completion_action_pattern = r'(已经|已|完成了|添加了|创建了|配置完成|更新了).*?[。！，：]+\s*(现在|然后|接下来|需要|让我|我需要|我会|我应该|推送|提交|创建|检查)(.+?)(?:[。！]|$)'
        match = re.search(completion_action_pattern, thinking)
        if match:
            full_match = match.group(0)
            
            # 优先策略1：提取"让我..."到句号的完整片段
            letme_match = re.search(r'让我.*?(?:[。！]|$)', full_match)
            if letme_match:
                action_part = letme_match.group(0).strip()
                # 去除末尾标点
                action_part = re.sub(r'[。！]+$', '', action_part).strip()
                # 降低长度要求：让我+动词即可，即使很短
                if len(action_part) >= 4:  # "让我xx"最少4字符
                    analysis = thinking[:thinking.find(action_part)]
                    return action_part, analysis, 'completion_action'
            
            # 优先策略2：提取"现在..."到句号的完整片段
            now_match = re.search(r'(现在|接下来|然后).*?(?:[。！]|$)', full_match)
            if now_match:
                action_part = now_match.group(0).strip()
                action_part = re.sub(r'[。！]+$', '', action_part).strip()
                if len(action_part) > 5:
                    analysis = thinking[:thinking.find(action_part)]
                    return action_part, analysis, 'completion_action'
            
            # 降级策略：按标点分隔后查找
            parts = re.split(r'[。！，：]', full_match)
            for part in reversed(parts):
                part = part.strip()
                if len(part) >= 4:  # 降低长度要求
                    has_intent = bool(self.intent_regex.search(part))
                    has_action = bool(self.action_regex.search(part))
                    
                    if has_intent or has_action:
                        analysis = thinking[:thinking.find(part)]
                        return part, analysis, 'completion_action'
        
        # 先尝试按段落查找
        if '\n\n' in thinking:
            paragraphs = thinking.split('\n\n')
            paragraphs = [p.strip() for p in paragraphs if p.strip()]
            
            # 从后往前查找包含意图+行动的段落
            for i in range(len(paragraphs) - 1, -1, -1):
                para = paragraphs[i]
                if self.intent_regex.search(para) and self.action_regex.search(para):
                    analysis = '\n\n'.join(paragraphs[:i])
                    return para, analysis, 'intent_action_paragraph'
        
        # 如果段落级别没找到，尝试按句子查找
        # 使用改进的中文分句（不分割反引号内容）
        # 先临时替换反引号内容
        backtick_contents = []
        def replace_backtick(match):
            backtick_contents.append(match.group(0))
            return f"__BACKTICK_{len(backtick_contents)-1}__"
        
        temp_thinking = re.sub(r'`[^`]+`', replace_backtick, thinking)
        
        # 中文分句：在 。！？： 处分句
        # 注意：冒号后的内容也应该被视为新句子
        sentences = re.split(r'[。！？：]+', temp_thinking)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # 如果只有一句，尝试英文分句
        if len(sentences) == 1:
            sentences = re.split(
                r'(?<![a-zA-Z0-9])\.(?=\s+[A-Z\u4e00-\u9fff])|[!?](?:\s+|$)', 
                temp_thinking
            )
            sentences = [s.strip() for s in sentences if s.strip()]
        
        # 恢复反引号内容
        def restore_backtick(text):
            for i, content in enumerate(backtick_contents):
                text = text.replace(f"__BACKTICK_{i}__", content)
            return text
        
        sentences = [restore_backtick(s) for s in sentences]
        
        # 从后往前查找包含意图+行动的句子
        for i in range(len(sentences) - 1, -1, -1):
            sent = sentences[i]
            if self.intent_regex.search(sent) and self.action_regex.search(sent):
                analysis = '。'.join(sentences[:i])
                return sent, analysis, 'intent_action_sentence'
        
        # 没找到符合条件的
        return None, "", ""
    
    def _extract_last_paragraph(self, thinking: str) -> Tuple[str, str]:
        """提取最后一段"""
        paragraphs = thinking.split('\n\n')
        paragraphs = [p.strip() for p in paragraphs if p.strip()]
        
        if not paragraphs:
            return None, ""
        
        last_para = paragraphs[-1]
        analysis = '\n\n'.join(paragraphs[:-1])
        
        return last_para, analysis
    
    def _extract_last_sentence(self, thinking: str) -> Tuple[str, str]:
        """提取最后一句（支持中英文分句，避免在缩写和文件名处分句）"""
        # 改进的句子分隔：
        # 1. 中文句号：[。！？] 后面可选空格
        # 2. 英文句号：确保不在单词、数字、文件扩展名中间
        # 3. 不分割反引号内的内容
        
        # 先处理反引号内的内容，临时替换
        backtick_contents = []
        def replace_backtick(match):
            backtick_contents.append(match.group(0))
            return f"__BACKTICK_{len(backtick_contents)-1}__"
        
        temp_thinking = re.sub(r'`[^`]+`', replace_backtick, thinking)
        
        # 中文分句：在 。！？： 处分句，但要确保不在反引号内
        # 注意：冒号后的内容也应该被视为新句子
        sentences = re.split(r'[。！？：]+', temp_thinking)
        sentences = [s.strip() for s in sentences if s.strip()]
        
        # 如果只有一句，尝试英文分句
        if len(sentences) == 1:
            # 英文分句：在 . ! ? 处分句，但避免文件扩展名、缩写
            sentences = re.split(
                r'(?<![a-zA-Z0-9])\.(?=\s+[A-Z\u4e00-\u9fff])|[!?](?:\s+|$)', 
                temp_thinking
            )
            sentences = [s.strip() for s in sentences if s.strip()]
        
        if not sentences:
            return None, ""
        
        # 恢复反引号内容
        def restore_backtick(text):
            for i, content in enumerate(backtick_contents):
                text = text.replace(f"__BACKTICK_{i}__", content)
            return text
        
        last_sent = restore_backtick(sentences[-1])
        analysis = '。'.join(restore_backtick(s) for s in sentences[:-1])
        
        return last_sent, analysis
    
    def _calculate_confidence(
        self, 
        candidate: str, 
        full_thinking: str,
        has_para_break: bool
    ) -> Tuple[float, List[str]]:
        """
        计算置信度（基于多个模式）
        
        返回: (confidence, matched_patterns)
        """
        confidence = 0.0
        matched = []
        
        # 特征1: 意图动词 (0.3)
        if self.intent_regex.search(candidate):
            confidence += 0.3
            matched.append('intent_verb')
        
        # 特征2: 行动动词 (0.25)
        if self.action_regex.search(candidate):
            confidence += 0.25
            matched.append('action_verb')
        
        # 特征3: 具体对象 (0.2)
        if self.object_regex.search(candidate):
            confidence += 0.2
            matched.append('concrete_object')
        
        # 特征4: 段落分隔 (0.1)
        if has_para_break:
            confidence += 0.1
            matched.append('paragraph_break')
        
        # 特征5: 简洁性 (0.1)
        if 10 < len(candidate) < 200:
            confidence += 0.1
            matched.append('appropriate_length')
        
        # 特征6: 位置权重 (0.05)
        position_ratio = len(full_thinking) - len(candidate)
        position_ratio = position_ratio / len(full_thinking) if full_thinking else 0
        if position_ratio > 0.6:
            confidence += 0.05
            matched.append('end_position')
        
        # 特征7: 意图+行动组合 (bonus 0.1)
        if self.intent_regex.search(candidate) and self.action_regex.search(candidate):
            confidence += 0.1
            matched.append('intent_action_combo')
        
        return min(confidence, 1.0), matched


class LLMValidator:
    """
    LLM 验证器
    对规则提取的结果进行二次验证
    """
    
    def __init__(self, llm_client=None, provider: str = 'anthropic'):
        """
        Args:
            llm_client: LLM 客户端实例
            provider: 'anthropic', 'openai', or 'local'
        """
        self.client = llm_client
        self.provider = provider
    
    def validate(
        self, 
        original_thinking: str, 
        extracted_decision: str,
        rule_confidence: float
    ) -> Dict:
        """
        验证提取的 decision
        
        Returns:
            {
                'is_valid': bool,
                'llm_confidence': float,
                'explanation': str,
                'suggested_revision': Optional[str]
            }
        """
        if not self.client:
            # 无 LLM，返回规则结果
            return {
                'is_valid': True,
                'llm_confidence': rule_confidence,
                'explanation': 'No LLM validation (client not provided)',
                'suggested_revision': None
            }
        
        prompt = self._build_validation_prompt(
            original_thinking, 
            extracted_decision,
            rule_confidence
        )
        
        # 调用 LLM
        response = self._call_llm(prompt)
        
        # 解析响应
        return self._parse_validation_response(response)
    
    def _build_validation_prompt(
        self, 
        thinking: str, 
        decision: str,
        confidence: float
    ) -> str:
        """构建验证提示词"""
        return f"""你是一个专门验证 AI 推理提取的专家。

**任务**：判断以下提取的 "decision" 是否正确。

**原始 Thinking**：
'''
{thinking}
'''

**规则方法提取的 Decision**：
'''
{decision}
'''

**规则置信度**: {confidence:.2f}

**Decision 的定义**：
- 明确指出下一步要采取的具体行动
- 包含意图词（我需要、让我、现在等）+ 行动词（读取、搜索、分析等）
- 指向具体对象（文件、函数、配置等）
- 通常在 thinking 末尾

**请验证并返回 JSON**：
```json
{{
    "is_valid": true/false,
    "llm_confidence": 0.0-1.0,
    "explanation": "简短解释（1-2句话）",
    "suggested_revision": "如果提取不准确，建议的正确文本（可选）"
}}
```

只返回 JSON，不要其他说明。"""
    
    def _call_llm(self, prompt: str) -> str:
        """调用 LLM"""
        if self.provider == 'anthropic':
            response = self.client.messages.create(
                model="claude-3-5-haiku-20241022",  # 使用便宜的模型验证
                max_tokens=300,
                temperature=0,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.content[0].text
        
        elif self.provider == 'openai':
            response = self.client.chat.completions.create(
                model="gpt-4o-mini",  # 使用便宜的模型
                max_tokens=300,
                temperature=0,
                messages=[{"role": "user", "content": prompt}]
            )
            return response.choices[0].message.content
        
        else:
            raise ValueError(f"Unsupported provider: {self.provider}")
    
    def _parse_validation_response(self, response: str) -> Dict:
        """解析 LLM 验证响应"""
        try:
            # 提取 JSON
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
        except json.JSONDecodeError:
            pass
        
        # 解析失败，尝试简单判断
        if 'true' in response.lower() or 'yes' in response.lower():
            return {
                'is_valid': True,
                'llm_confidence': 0.7,
                'explanation': 'Parsed from text response',
                'suggested_revision': None
            }
        
        return {
            'is_valid': False,
            'llm_confidence': 0.3,
            'explanation': 'Failed to parse LLM response',
            'suggested_revision': None
        }


class HybridDecisionExtractor:
    """
    混合提取器：规则提取 + LLM 验证
    """
    
    def __init__(self, llm_client=None, provider: str = 'anthropic'):
        self.rule_extractor = RuleBasedDecisionExtractor()
        self.llm_validator = LLMValidator(llm_client, provider)
    
    def extract(
        self, 
        thinking: str,
        use_llm_validation: bool = True
    ) -> Optional[DecisionExtraction]:
        """
        提取 decision（带可选的 LLM 验证）
        
        Args:
            thinking: 原始 thinking 文本
            use_llm_validation: 是否使用 LLM 验证
        """
        # Step 1: 规则提取
        rule_result = self.rule_extractor.extract(thinking)
        
        if not rule_result:
            return None
        
        # Step 2: LLM 验证（可选）
        if use_llm_validation and self.llm_validator.client:
            validation = self.llm_validator.validate(
                thinking,
                rule_result.decision_text,
                rule_result.confidence
            )
            
            # 更新结果
            rule_result.llm_validated = validation['is_valid']
            rule_result.llm_confidence = validation['llm_confidence']
            
            # 计算最终置信度（加权平均）
            if validation['is_valid']:
                # 验证通过，提升置信度
                rule_result.final_confidence = (
                    rule_result.confidence * 0.4 + 
                    validation['llm_confidence'] * 0.6
                )
            else:
                # 验证失败，降低置信度
                rule_result.final_confidence = rule_result.confidence * 0.5
            
            # 如果有建议修订，使用修订文本
            if validation.get('suggested_revision'):
                rule_result.decision_text = validation['suggested_revision']
        else:
            # 无 LLM 验证
            rule_result.final_confidence = rule_result.confidence
        
        return rule_result
    
    def process_trace_file(
        self, 
        filepath: str,
        use_llm: bool = True,
        output_file: Optional[str] = None
    ) -> Dict:
        """
        处理整个 trace 文件
        
        Args:
            filepath: trace JSON 文件路径
            use_llm: 是否使用 LLM 验证
            output_file: 输出文件路径
        """
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        results = []
        stats = {
            'total_thinking_blocks': 0,
            'decisions_extracted': 0,
            'llm_validated': 0,
            'llm_confirmed': 0,
            'llm_rejected': 0
        }
        
        for item in data.get('conversation', []):
            if item.get('type') != 'ASSISTANT':
                continue
            
            # 收集所有thinking内容（包括thinking字段和tool_call中的thought字段）
            thinking_texts = []
            
            # 1. 顶层thinking字段
            if item.get('thinking'):
                thinking_texts.append({
                    'text': item['thinking'],
                    'source': 'thinking',
                    'tool_name': None
                })
            
            # 2. tool_call中的thought字段
            if item.get('tool_call'):
                raw_args = item['tool_call'].get('raw_args', {})
                # raw_args可能是字符串或字典
                if isinstance(raw_args, dict) and raw_args.get('thought'):
                    thinking_texts.append({
                        'text': raw_args['thought'],
                        'source': 'thought',
                        'tool_name': item['tool_call'].get('name')
                    })
            
            # 处理每个thinking/thought
            for thinking_data in thinking_texts:
                thinking_text = thinking_data['text']
                
                if not thinking_text or len(thinking_text.strip()) < 5:
                    continue
                
                stats['total_thinking_blocks'] += 1
                
                # 清理用户添加的标签
                cleaned_thinking = self._clean_user_tags(thinking_text)
                
                # 提取 decision
                extraction = self.extract(cleaned_thinking, use_llm_validation=use_llm)
                
                if extraction:
                    stats['decisions_extracted'] += 1
                    
                    if extraction.llm_validated is not None:
                        stats['llm_validated'] += 1
                        if extraction.llm_validated:
                            stats['llm_confirmed'] += 1
                        else:
                            stats['llm_rejected'] += 1
                    
                    results.append({
                        'index': item['index'],
                        'created_at': item.get('created_at'),
                        'thinking_duration_ms': item.get('thinking_duration_ms'),
                        'segment_type': item.get('segment_type'),
                        'source_field': thinking_data['source'],  # 'thinking' or 'thought'
                        'tool_name': thinking_data['tool_name'],  # MCP工具名称（如果是thought）
                        **asdict(extraction)
                    })
        
        output_data = {
            'metadata': {
                'source_file': filepath,
                'composer_id': data.get('composer_metadata', {}).get('id'),
                'composer_name': data.get('composer_metadata', {}).get('name'),
            },
            'stats': stats,
            'decisions': results
        }
        
        # 保存结果
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(output_data, f, ensure_ascii=False, indent=2)
            print(f"✅ 结果已保存到: {output_file}")
        
        return output_data
    
    def _clean_user_tags(self, thinking: str) -> str:
        """移除用户添加的标签"""
        tags = [
            r'\[clarify status\]',
            r'\[clarify findings\]',
            r'\[reasoning\]',
            r'\[decision\]',
            r'\[explain\]',
        ]
        
        cleaned = thinking
        for tag in tags:
            cleaned = re.sub(tag, '', cleaned)
        
        return cleaned.strip()


# ================ 使用示例 ================

def demo_extraction():
    """演示提取功能（不使用 LLM）"""
    extractor = HybridDecisionExtractor()
    
    test_cases = [
        # 测试用例 1: 段落分隔 + 意图动词
        """用户想要查看 RaidMatcherNew.lua 文件中关于 OnRaidIconClicked 函数的逻辑。

首先，我需要读取 RaidMatcherNew.lua 文件来查看相关逻辑。""",
        
        # 测试用例 2: 单句 + 转折
        """文件太大了，我需要先搜索 OnRaidIconClicked 相关的内容。""",
        
        # 测试用例 3: 英文
        """The file is too large. Let me search for the OnRaidIconClicked function first.""",
        
        # 测试用例 4: 应该排除的
        """好的，继续思考。""",
        
        # 测试用例 5: 列表后行动
        """从代码中可以看到：
1. MapIconTips 是通过 GetMapIconClickPanel 获得的
2. 数据是通过 RaidManager 获取的

让我再查找一下具体的配置。""",
    ]
    
    print("=" * 80)
    print("Decision 提取测试（仅规则，无 LLM）")
    print("=" * 80)
    
    for i, thinking in enumerate(test_cases, 1):
        print(f"\n【测试 {i}】")
        print(f"输入: {thinking[:80]}...")
        
        result = extractor.extract(thinking, use_llm_validation=False)
        
        if result:
            print(f"✅ 提取成功")
            print(f"   Decision: {result.decision_text}")
            print(f"   来源: {result.extraction_source}")
            print(f"   置信度: {result.confidence:.2f}")
            print(f"   匹配模式: {', '.join(result.matched_patterns)}")
        else:
            print(f"❌ 未提取到 decision")
        print("-" * 80)


def demo_with_llm():
    """演示带 LLM 验证的提取（需要 API key）"""
    try:
        from anthropic import Anthropic
        
        # 初始化 LLM 客户端
        client = Anthropic(api_key="your-api-key-here")
        
        extractor = HybridDecisionExtractor(
            llm_client=client,
            provider='anthropic'
        )
        
        # 测试
        thinking = """用户想要查看文件逻辑。

首先，我需要读取 RaidMatcherNew.lua 文件。"""
        
        print("\n" + "=" * 80)
        print("带 LLM 验证的提取")
        print("=" * 80)
        
        result = extractor.extract(thinking, use_llm_validation=True)
        
        if result:
            print(f"\n✅ 提取结果:")
            print(f"   Decision: {result.decision_text}")
            print(f"   规则置信度: {result.confidence:.2f}")
            print(f"   LLM 验证: {'通过' if result.llm_validated else '失败'}")
            print(f"   LLM 置信度: {result.llm_confidence:.2f}")
            print(f"   最终置信度: {result.final_confidence:.2f}")
            print(f"   匹配模式: {', '.join(result.matched_patterns)}")
        
    except ImportError:
        print("⚠️ 需要安装: pip install anthropic")
    except Exception as e:
        print(f"❌ 错误: {e}")


def batch_process_traces():
    """批量处理 trace 文件"""
    import glob
    
    # 不使用 LLM（快速模式）
    extractor = HybridDecisionExtractor()
    
    trace_files = glob.glob('cursor_trace_*.json')
    
    print(f"找到 {len(trace_files)} 个 trace 文件\n")
    
    all_results = {}
    
    for i, filepath in enumerate(trace_files, 1):
        print(f"[{i}/{len(trace_files)}] 处理: {filepath}")
        
        output_file = filepath.replace('.json', '_decisions.json')
        
        result = extractor.process_trace_file(
            filepath,
            use_llm=False,  # 批量处理时不使用 LLM
            output_file=output_file
        )
        
        all_results[filepath] = result
        
        print(f"   ✓ Thinking blocks: {result['stats']['total_thinking_blocks']}")
        print(f"   ✓ Decisions found: {result['stats']['decisions_extracted']}")
        print()
    
    # 总体统计
    print("=" * 80)
    print("批量处理完成")
    print("=" * 80)
    
    total_thinking = sum(r['stats']['total_thinking_blocks'] for r in all_results.values())
    total_decisions = sum(r['stats']['decisions_extracted'] for r in all_results.values())
    
    print(f"总 Thinking blocks: {total_thinking}")
    print(f"总 Decisions: {total_decisions}")
    print(f"提取率: {(total_decisions / total_thinking * 100):.1f}%")


if __name__ == '__main__':
    # 运行演示
    demo_extraction()
    
    # 如果想测试 LLM 验证，取消下面的注释
    # demo_with_llm()
    
    # 如果想批量处理，取消下面的注释
    # batch_process_traces()
