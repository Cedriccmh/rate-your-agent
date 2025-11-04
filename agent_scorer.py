"""
Agent Scorer - AI Agent 决策质量评分系统
基于程序规则 + LLM 评估的混合打分方法
"""
import json
import re
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from decision_extractor import HybridDecisionExtractor, DecisionExtraction


@dataclass
class DimensionScore:
    """单个维度的评分结果"""
    score: float  # 0-100
    weight: float
    weighted_score: float
    details: Dict[str, float]
    reasoning: Optional[str] = None


@dataclass
class AgentScore:
    """Agent 总体评分结果"""
    trace_id: str
    total_score: float  # 0-100
    grade: str  # S, A, B, C, D
    dimensions: Dict[str, DimensionScore]
    statistics: Dict[str, any]
    llm_assessment: Optional[Dict] = None


class ProgrammaticScorer:
    """基于程序规则的评分器"""
    
    def __init__(self):
        self.weights = {
            'decision_quality': 0.30,
            'execution_efficiency': 0.25,
            'problem_understanding': 0.20,
            'code_quality': 0.15,
            'task_completion': 0.10
        }
    
    def score_conversation(self, trace_data: dict, decisions: List[DecisionExtraction]) -> AgentScore:
        """评估整个对话的质量"""
        
        # 计算各维度得分
        dimension_scores = {
            'decision_quality': self._score_decision_quality(decisions),
            'execution_efficiency': self._score_efficiency(trace_data, decisions),
            'problem_understanding': self._score_understanding(trace_data, decisions),
            'code_quality': self._score_code_quality(trace_data),
            'task_completion': self._score_completion(trace_data)
        }
        
        # 计算加权总分
        total_score = sum(
            dim_score.weighted_score 
            for dim_score in dimension_scores.values()
        )
        
        # 确定等级
        grade = self._get_grade(total_score)
        
        # 统计信息
        statistics = self._calculate_statistics(trace_data, decisions)
        
        return AgentScore(
            trace_id=trace_data.get('trace_id', 'unknown'),
            total_score=total_score,
            grade=grade,
            dimensions=dimension_scores,
            statistics=statistics
        )
    
    def _score_decision_quality(self, decisions: List[DecisionExtraction]) -> DimensionScore:
        """评分维度1: 决策质量 (30%)"""
        if not decisions:
            return DimensionScore(0, 0.30, 0, {})
        
        total_clarity = 0
        total_relevance = 0
        total_completeness = 0
        total_confidence = 0
        
        for decision in decisions:
            # 明确性 (30分)
            clarity = 0
            if re.search(r'\w+\.(py|lua|cpp|h|json|md|txt|js)', decision.decision_text):
                clarity += 15  # 有具体文件名
            if 'action_verb' in decision.matched_patterns:
                clarity += 10  # 有明确行动
            if 'intent_verb' in decision.matched_patterns:
                clarity += 5   # 有意图说明
            
            # 相关性 (30分) - 基于模式匹配
            relevance = 0
            if 'concrete_object' in decision.matched_patterns:
                relevance += 15
            if 'intent_action_combo' in decision.matched_patterns:
                relevance += 10
            if len(decision.matched_patterns) >= 4:
                relevance += 5
            
            # 完整性 (20分)
            completeness = 0
            if re.search(r'[/\\]|\.', decision.decision_text):
                completeness += 10  # 包含路径/参数
            if len(decision.decision_text) > 20:
                completeness += 5   # 有足够信息
            if decision.confidence > 0.7:
                completeness += 5   # 高置信度
            
            # 置信度 (20分)
            if decision.confidence >= 0.9:
                confidence_score = 20
            elif decision.confidence >= 0.7:
                confidence_score = 15
            elif decision.confidence >= 0.5:
                confidence_score = 10
            else:
                confidence_score = 5
            
            total_clarity += clarity
            total_relevance += relevance
            total_completeness += completeness
            total_confidence += confidence_score
        
        # 平均分
        n = len(decisions)
        avg_clarity = total_clarity / n
        avg_relevance = total_relevance / n
        avg_completeness = total_completeness / n
        avg_confidence = total_confidence / n
        
        score = avg_clarity + avg_relevance + avg_completeness + avg_confidence
        
        return DimensionScore(
            score=score,
            weight=self.weights['decision_quality'],
            weighted_score=score * self.weights['decision_quality'],
            details={
                'clarity': avg_clarity,
                'relevance': avg_relevance,
                'completeness': avg_completeness,
                'confidence': avg_confidence
            }
        )
    
    def _score_efficiency(self, trace_data: dict, decisions: List[DecisionExtraction]) -> DimensionScore:
        """评分维度2: 执行效率 (25%)"""
        conversation = trace_data.get('conversation', [])
        
        # 步骤数量评分 (30分)
        total_steps = len(conversation)
        if total_steps <= 10:
            step_score = 30
        elif total_steps <= 20:
            step_score = 25
        elif total_steps <= 30:
            step_score = 20
        else:
            step_score = max(10, 30 - (total_steps - 30) * 2)
        
        # 工具使用效率 (30分)
        tool_calls = [msg for msg in conversation if msg.get('tool_call')]
        successful_tools = [t for t in tool_calls if t.get('tool_call', {}).get('status') == 'completed']

        if tool_calls:
            success_rate = len(successful_tools) / len(tool_calls)
            tool_score = success_rate * 30
        else:
            tool_score = 15  # 无工具调用，中等分

        # 时间效率 (20分)
        thinking_times = [
            msg.get('thinking_duration_ms', 0)
            for msg in conversation
            if 'thinking_duration_ms' in msg
        ]

        if thinking_times:
            avg_thinking_time = sum(thinking_times) / len(thinking_times)
            if avg_thinking_time < 5000:
                time_score = 20
            elif avg_thinking_time < 10000:
                time_score = 15
            elif avg_thinking_time < 20000:
                time_score = 10
            else:
                time_score = 5
        else:
            time_score = 10

        # 错误恢复 (20分)
        errors = [msg for msg in conversation if 'error' in str(msg).lower()]
        if not errors:
            error_score = 20
        elif len(errors) <= 2:
            error_score = 15
        else:
            error_score = max(5, 20 - len(errors) * 3)

        score = step_score + tool_score + time_score + error_score

        return DimensionScore(
            score=score,
            weight=self.weights['execution_efficiency'],
            weighted_score=score * self.weights['execution_efficiency'],
            details={
                'step_count': step_score,
                'tool_efficiency': tool_score,
                'time_efficiency': time_score,
                'error_recovery': error_score
            }
        )

    def _score_understanding(self, trace_data: dict, decisions: List[DecisionExtraction]) -> DimensionScore:
        """评分维度3: 问题理解 (20%)"""
        conversation = trace_data.get('conversation', [])

        # 获取用户请求
        user_messages = [msg for msg in conversation if msg.get('type') == 'USER']
        if not user_messages:
            return DimensionScore(50, 0.20, 10, {})

        user_request = user_messages[0].get('text', '')

        # 提取关键词
        keywords = self._extract_keywords(user_request)

        # 需求覆盖 (40分)
        coverage_score = 0
        for keyword in keywords[:4]:  # 最多4个关键词
            # 检查关键词是否在决策中被提及
            mentioned = any(keyword.lower() in d.decision_text.lower() for d in decisions)
            if mentioned:
                coverage_score += 10

        # 上下文理解 (30分)
        context_score = 15  # 基础分
        if len(decisions) > 3:
            # 检查是否有引用之前的内容
            context_score += 15

        # 澄清行为 (30分)
        clarification_score = 0
        assistant_messages = [msg for msg in conversation if msg.get('type') == 'ASSISTANT']
        for msg in assistant_messages:
            text = msg.get('text', '').lower()
            if any(word in text for word in ['是否', '确认', '需要', '可以', '?', '？']):
                clarification_score = 20
                break

        score = coverage_score + context_score + clarification_score

        return DimensionScore(
            score=score,
            weight=self.weights['problem_understanding'],
            weighted_score=score * self.weights['problem_understanding'],
            details={
                'coverage': coverage_score,
                'context': context_score,
                'clarification': clarification_score
            }
        )

    def _score_code_quality(self, trace_data: dict) -> DimensionScore:
        """评分维度4: 代码质量 (15%)"""
        conversation = trace_data.get('conversation', [])

        # 检查是否有代码操作
        code_operations = [
            msg for msg in conversation
            if msg.get('tool_call', {}).get('name') in ['write', 'str_replace_editor']
        ]

        if not code_operations:
            # 无代码操作，给予中等分
            return DimensionScore(70, 0.15, 10.5, {'no_code': True})

        # 语法正确性 (30分) - 检查是否有语法错误
        syntax_score = 30  # 假设正确，除非发现错误

        # 代码风格 (25分)
        style_score = 20  # 基础分

        # 最佳实践 (25分)
        practice_score = 20  # 基础分

        # 可维护性 (20分)
        maintainability_score = 18  # 基础分

        score = syntax_score + style_score + practice_score + maintainability_score

        return DimensionScore(
            score=score,
            weight=self.weights['code_quality'],
            weighted_score=score * self.weights['code_quality'],
            details={
                'syntax': syntax_score,
                'style': style_score,
                'practice': practice_score,
                'maintainability': maintainability_score
            }
        )

    def _score_completion(self, trace_data: dict) -> DimensionScore:
        """评分维度5: 任务完成度 (10%)"""
        conversation = trace_data.get('conversation', [])

        # 目标达成 (50分) - 基于对话是否正常结束
        last_message = conversation[-1] if conversation else {}

        if last_message.get('type') == 'ASSISTANT':
            # 检查是否有完成标志
            text = last_message.get('text', '').lower()
            if any(word in text for word in ['完成', '成功', 'done', 'completed', 'success']):
                goal_score = 50
            else:
                goal_score = 35
        else:
            goal_score = 25

        # 结果验证 (30分)
        verification_score = 15  # 基础分

        # 用户满意度指标 (20分)
        user_messages = [msg for msg in conversation if msg.get('type') == 'USER']
        if len(user_messages) <= 2:
            # 用户没有重复请求
            satisfaction_score = 20
        else:
            satisfaction_score = 10

        score = goal_score + verification_score + satisfaction_score

        return DimensionScore(
            score=score,
            weight=self.weights['task_completion'],
            weighted_score=score * self.weights['task_completion'],
            details={
                'goal_achievement': goal_score,
                'verification': verification_score,
                'satisfaction': satisfaction_score
            }
        )

    def _extract_keywords(self, text: str) -> List[str]:
        """从文本中提取关键词"""
        # 简单实现：提取长度>3的单词
        words = re.findall(r'\b\w{4,}\b', text)
        # 过滤常见词
        stop_words = {'the', 'this', 'that', 'with', 'from', 'have', 'need', 'want', 'should'}
        keywords = [w for w in words if w.lower() not in stop_words]
        return keywords[:10]  # 最多10个

    def _calculate_statistics(self, trace_data: dict, decisions: List[DecisionExtraction]) -> Dict:
        """计算统计信息"""
        conversation = trace_data.get('conversation', [])

        thinking_times = [
            msg.get('thinking_duration_ms', 0)
            for msg in conversation
            if 'thinking_duration_ms' in msg
        ]

        tool_calls = [msg for msg in conversation if msg.get('tool_call')]
        errors = [msg for msg in conversation if 'error' in str(msg).lower()]

        return {
            'total_decisions': len(decisions),
            'avg_confidence': sum(d.confidence for d in decisions) / len(decisions) if decisions else 0,
            'total_thinking_time_ms': sum(thinking_times),
            'avg_thinking_time_ms': sum(thinking_times) / len(thinking_times) if thinking_times else 0,
            'tool_calls': len(tool_calls),
            'errors_encountered': len(errors),
            'conversation_length': len(conversation)
        }

    def _get_grade(self, score: float) -> str:
        """根据分数确定等级"""
        if score >= 90:
            return 'S'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        else:
            return 'D'


class LLMScorer:
    """基于 LLM 的评分器"""

    def __init__(self, llm_client=None, provider='anthropic'):
        self.client = llm_client
        self.provider = provider

    def score_conversation(self, trace_data: dict, decisions: List[DecisionExtraction]) -> Dict:
        """使用 LLM 评估对话质量"""
        if not self.client:
            return None

        prompt = self._build_scoring_prompt(trace_data, decisions)

        # 调用 LLM
        try:
            if self.provider == 'anthropic':
                response = self.client.messages.create(
                    model="claude-sonnet-4.5",
                    max_tokens=2000,
                    messages=[{"role": "user", "content": prompt}]
                )
                result_text = response.content[0].text
            else:
                # 其他 provider 的实现
                result_text = "{}"

            # 解析 JSON 响应
            scores = json.loads(result_text)
            return scores

        except Exception as e:
            print(f"LLM scoring error: {e}")
            return None

    def _build_scoring_prompt(self, trace_data: dict, decisions: List[DecisionExtraction]) -> str:
        """构建评分提示词"""
        conversation = trace_data.get('conversation', [])
        user_request = next(
            (msg.get('text', '') for msg in conversation if msg.get('type') == 'USER'),
            'N/A'
        )

        decisions_text = '\n'.join([
            f"{i+1}. {d.decision_text} (confidence: {d.confidence:.2f})"
            for i, d in enumerate(decisions)
        ])

        return f"""你是一个 AI Agent 评估专家。请评估以下 AI Agent 的表现。

**用户请求**:
{user_request}

**Agent 决策序列** ({len(decisions)} 个决策):
{decisions_text}

**对话长度**: {len(conversation)} 轮

请从以下5个维度评分（每个维度0-100分）：

1. **决策质量**: 决策是否明确、相关、完整？
2. **执行效率**: Agent 是否高效完成任务？
3. **问题理解**: Agent 是否准确理解用户需求？
4. **代码质量**: 生成的代码质量如何？（如无代码操作则给70分）
5. **任务完成度**: Agent 是否成功完成任务？

返回 JSON 格式：
{{
    "decision_quality": {{
        "score": 0-100,
        "reasoning": "评分理由"
    }},
    "execution_efficiency": {{
        "score": 0-100,
        "reasoning": "评分理由"
    }},
    "problem_understanding": {{
        "score": 0-100,
        "reasoning": "评分理由"
    }},
    "code_quality": {{
        "score": 0-100,
        "reasoning": "评分理由"
    }},
    "task_completion": {{
        "score": 0-100,
        "reasoning": "评分理由"
    }},
    "overall_assessment": "总体评价（2-3句话）",
    "strengths": ["优点1", "优点2", "优点3"],
    "weaknesses": ["缺点1", "缺点2"],
    "suggestions": ["改进建议1", "改进建议2"]
}}
"""


class HybridScorer:
    """混合评分器：程序规则 + LLM 校准"""

    def __init__(self, llm_client=None):
        self.programmatic_scorer = ProgrammaticScorer()
        self.llm_scorer = LLMScorer(llm_client) if llm_client else None
        self.decision_extractor = HybridDecisionExtractor()

    def score_trace_file(self, trace_file: str, use_llm_calibration: bool = True) -> AgentScore:
        """评估单个 trace 文件"""

        # 加载 trace 数据
        with open(trace_file, 'r', encoding='utf-8') as f:
            trace_data = json.load(f)

        trace_data['trace_id'] = trace_file

        # 提取决策
        decisions = self._extract_decisions(trace_data)

        # 程序规则评分
        programmatic_score = self.programmatic_scorer.score_conversation(trace_data, decisions)

        # LLM 校准（可选）
        if use_llm_calibration and self.llm_scorer and self._should_use_llm(programmatic_score):
            llm_assessment = self.llm_scorer.score_conversation(trace_data, decisions)

            if llm_assessment:
                # 融合评分
                programmatic_score = self._merge_scores(programmatic_score, llm_assessment)
                programmatic_score.llm_assessment = llm_assessment

        return programmatic_score

    def _extract_decisions(self, trace_data: dict) -> List[DecisionExtraction]:
        """从 trace 数据中提取决策"""
        decisions = []
        conversation = trace_data.get('conversation', [])

        for msg in conversation:
            thinking = msg.get('thinking', '') or msg.get('thought', '')
            if thinking:
                result = self.decision_extractor.extract(thinking, use_llm_validation=False)
                if result:
                    decisions.append(result)

        return decisions

    def _should_use_llm(self, score: AgentScore) -> bool:
        """判断是否需要 LLM 校准"""
        # 不确定区间
        if 40 <= score.total_score <= 60:
            return True

        # 随机抽样 10%
        import random
        if random.random() < 0.1:
            return True

        return False

    def _merge_scores(self, programmatic: AgentScore, llm_assessment: Dict) -> AgentScore:
        """融合程序规则和 LLM 评分"""
        # 简单实现：使用 LLM 的 reasoning 更新 programmatic 的 reasoning
        for dim_name in programmatic.dimensions:
            if dim_name in llm_assessment:
                programmatic.dimensions[dim_name].reasoning = llm_assessment[dim_name].get('reasoning')

        return programmatic

    def batch_score(self, trace_files: List[str], use_llm: bool = False) -> Dict:
        """批量评分"""
        results = []

        for trace_file in trace_files:
            try:
                score = self.score_trace_file(trace_file, use_llm_calibration=use_llm)
                results.append(asdict(score))
            except Exception as e:
                print(f"Error scoring {trace_file}: {e}")

        # 生成汇总报告
        report = self._generate_report(results)

        return report

    def _generate_report(self, results: List[Dict]) -> Dict:
        """生成批量评分报告"""
        if not results:
            return {}

        scores = [r['total_score'] for r in results]
        grades = [r['grade'] for r in results]

        return {
            'report_metadata': {
                'total_traces': len(results),
                'scoring_method': 'hybrid'
            },
            'summary': {
                'average_score': sum(scores) / len(scores),
                'median_score': sorted(scores)[len(scores) // 2],
                'grade_distribution': {
                    grade: grades.count(grade)
                    for grade in ['S', 'A', 'B', 'C', 'D']
                }
            },
            'detailed_results': results
        }


# ================ 使用示例 ================

def demo_scoring():
    """演示评分功能"""
    scorer = HybridScorer()

    # 评估单个文件
    trace_file = 'examples/cursor_trace_Adjust_visibility_rules_for_PersonaEffectActor_20251103_193744.json'

    print("=" * 80)
    print("Agent Scoring Demo")
    print("=" * 80)

    score = scorer.score_trace_file(trace_file, use_llm_calibration=False)

    print(f"\n📊 Overall Score: {score.total_score:.1f}/100")
    print(f"🏆 Grade: {score.grade}")
    print(f"\n📈 Dimension Scores:")

    for dim_name, dim_score in score.dimensions.items():
        print(f"  {dim_name}: {dim_score.score:.1f}/100 (weight: {dim_score.weight*100:.0f}%)")

    print(f"\n📉 Statistics:")
    for key, value in score.statistics.items():
        print(f"  {key}: {value}")


if __name__ == '__main__':
    demo_scoring()


