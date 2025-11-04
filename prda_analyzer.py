"""
PRDA Analyzer - 第二轮分析
从 reasoning 和 decision 中提取 tool use error 和 key insights
"""
import json
from typing import List, Dict, Optional
from prda_extractor import PRDAExtractor, PRDACycle, PRDASegment, PRDAType, Priority


class PRDAAnalyzer:
    """PRDA 分析器 - 第二轮分析"""
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        self.extractor = PRDAExtractor()
    
    def analyze_trace(self, trace_file: str, use_llm: bool = False) -> List[PRDACycle]:
        """完整分析 trace 文件"""
        
        # 第一轮：基础 PRDA 分段
        print("🔄 Phase 1: Basic PRDA Segmentation...")
        cycles = self.extractor.extract_from_trace(trace_file)
        
        # 从 reasoning 中提取 decision
        print("🔄 Phase 1.5: Extracting decisions from reasoning...")
        cycles = self.extractor.extract_decisions_from_reasoning(cycles)
        
        # 第二轮：提取 tool use error 和 key insights
        print("🔄 Phase 2: Analyzing errors and key insights...")
        
        if use_llm and self.llm_client:
            cycles = self._extract_key_insights_with_llm(cycles)
        else:
            cycles = self._extract_key_insights_heuristic(cycles)
        
        return cycles
    
    def _extract_key_insights_heuristic(self, cycles: List[PRDACycle]) -> List[PRDACycle]:
        """使用启发式方法提取关键洞察"""
        
        for cycle in cycles:
            # 从 decision 中识别关键洞察
            for decision_seg in cycle.decision:
                confidence = decision_seg.metadata.get('confidence', 0)
                
                # 高置信度的决策可能是关键洞察
                if confidence >= 0.9:
                    # 检查是否包含关键词
                    content_lower = decision_seg.content.lower()
                    key_indicators = [
                        'need to', 'must', 'should', 'important', 'critical',
                        '需要', '必须', '应该', '重要', '关键', '核心'
                    ]
                    
                    if any(indicator in content_lower for indicator in key_indicators):
                        # 创建 key insight segment
                        insight_seg = PRDASegment(
                            type=PRDAType.KEY_INSIGHTS,
                            priority=Priority.MOST_IMPORTANT,
                            message_index=decision_seg.message_index,
                            content=decision_seg.content,
                            thinking=decision_seg.thinking,
                            metadata={
                                **decision_seg.metadata,
                                'identified_as_key_insight': True,
                                'method': 'heuristic'
                            }
                        )
                        cycle.key_insights.append(insight_seg)
        
        return cycles
    
    def _extract_key_insights_with_llm(self, cycles: List[PRDACycle]) -> List[PRDACycle]:
        """使用 LLM 提取关键洞察"""
        
        if not self.llm_client:
            return self._extract_key_insights_heuristic(cycles)
        
        # 收集所有决策
        all_decisions = []
        for cycle in cycles:
            for decision_seg in cycle.decision:
                all_decisions.append({
                    'cycle_id': cycle.cycle_id,
                    'content': decision_seg.content,
                    'segment': decision_seg
                })
        
        if not all_decisions:
            return cycles
        
        # 构建 LLM 提示词
        prompt = self._build_key_insights_prompt(all_decisions)
        
        try:
            # 调用 LLM
            response = self.llm_client.messages.create(
                model="claude-sonnet-4.5",
                max_tokens=2000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result_text = response.content[0].text
            result = json.loads(result_text)
            
            # 标记关键洞察
            key_decision_indices = result.get('key_decisions', [])
            
            for idx in key_decision_indices:
                if 0 <= idx < len(all_decisions):
                    decision_info = all_decisions[idx]
                    cycle_id = decision_info['cycle_id']
                    segment = decision_info['segment']
                    
                    # 找到对应的 cycle
                    for cycle in cycles:
                        if cycle.cycle_id == cycle_id:
                            # 创建 key insight segment
                            insight_seg = PRDASegment(
                                type=PRDAType.KEY_INSIGHTS,
                                priority=Priority.MOST_IMPORTANT,
                                message_index=segment.message_index,
                                content=segment.content,
                                thinking=segment.thinking,
                                metadata={
                                    **segment.metadata,
                                    'identified_as_key_insight': True,
                                    'method': 'llm'
                                }
                            )
                            cycle.key_insights.append(insight_seg)
                            break
        
        except Exception as e:
            print(f"⚠️  LLM analysis failed: {e}")
            print("   Falling back to heuristic method...")
            return self._extract_key_insights_heuristic(cycles)
        
        return cycles
    
    def _build_key_insights_prompt(self, decisions: List[Dict]) -> str:
        """构建关键洞察提取的提示词"""
        
        decisions_text = "\n".join([
            f"{i}. {d['content'][:200]}"
            for i, d in enumerate(decisions)
        ])
        
        return f"""分析以下 AI Agent 的决策序列，识别哪些是对实现目标有决定性作用的关键决策。

决策列表：
{decisions_text}

请识别关键决策（key insights）的索引。关键决策的特征：
1. 对最终目标的实现有决定性作用
2. 改变了问题解决的方向或策略
3. 发现了关键问题或突破点
4. 做出了重要的架构或设计决策

返回 JSON 格式：
{{
  "key_decisions": [0, 3, 7],  // 关键决策的索引列表
  "reasoning": "识别理由"
}}
"""
    
    def generate_report(self, cycles: List[PRDACycle], output_file: str = None):
        """生成分析报告"""
        
        report = {
            'summary': {
                'total_cycles': len(cycles),
                'total_perception': sum(len(c.perception) for c in cycles),
                'total_reasoning': sum(len(c.reasoning) for c in cycles),
                'total_decision': sum(len(c.decision) for c in cycles),
                'total_action': sum(len(c.action) for c in cycles),
                'total_errors': sum(len(c.errors) for c in cycles),
                'total_key_insights': sum(len(c.key_insights) for c in cycles)
            },
            'cycles': []
        }
        
        for cycle in cycles:
            cycle_data = {
                'cycle_id': cycle.cycle_id,
                'perception_count': len(cycle.perception),
                'reasoning_count': len(cycle.reasoning),
                'decision_count': len(cycle.decision),
                'action_count': len(cycle.action),
                'error_count': len(cycle.errors),
                'key_insights_count': len(cycle.key_insights),
                'key_insights': [
                    {
                        'content': seg.content,
                        'confidence': seg.metadata.get('confidence', 0),
                        'method': seg.metadata.get('method', 'unknown')
                    }
                    for seg in cycle.key_insights
                ]
            }
            report['cycles'].append(cycle_data)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            print(f"✅ Report saved to {output_file}")
        
        return report


# ================ 使用示例 ================

def demo_prda_analysis():
    """演示 PRDA 分析功能"""
    
    analyzer = PRDAAnalyzer()
    
    trace_file = 'examples/cursor_trace_Adjust_visibility_rules_for_PersonaEffectActor_20251103_193744.json'
    
    print("=" * 80)
    print("PRDA Analysis Demo")
    print("=" * 80)
    print(f"\n📁 Analyzing: {trace_file}\n")
    
    # 完整分析
    cycles = analyzer.analyze_trace(trace_file, use_llm=False)
    
    # 打印摘要
    analyzer.extractor.print_summary(cycles)
    
    # 生成报告
    report = analyzer.generate_report(cycles, 'prda_analysis_report.json')
    
    # 打印关键洞察
    print(f"\n{'='*80}")
    print(f"Key Insights Summary")
    print(f"{'='*80}\n")
    print(f"Total Key Insights: {report['summary']['total_key_insights']}\n")
    
    for cycle_data in report['cycles']:
        if cycle_data['key_insights']:
            print(f"Cycle {cycle_data['cycle_id']}:")
            for insight in cycle_data['key_insights']:
                print(f"  ⭐ {insight['content'][:100]}...")
                print(f"     Confidence: {insight['confidence']:.2f}, Method: {insight['method']}")
            print()


if __name__ == '__main__':
    demo_prda_analysis()

