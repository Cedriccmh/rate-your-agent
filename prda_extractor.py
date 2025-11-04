"""
PRDA Extractor - Perception-Reasoning-Decision-Action 提取器
将 Cursor trace 中的消息分类到 PRDA 框架的不同阶段
"""
import json
from typing import List, Dict, Optional
from dataclasses import dataclass, field
from enum import Enum


class PRDAType(Enum):
    """PRDA 类型枚举"""
    PERCEPTION = "perception"      # 获取上下文
    REASONING = "reasoning"        # 推理类思考
    DECISION = "decision"          # 核心决策
    ACTION = "action"              # 写/操作
    TOOL_USE_ERROR = "tool_use_error"  # 工具失败
    KEY_INSIGHTS = "key_insights"  # 关键洞察


class Priority(Enum):
    """优先级枚举"""
    MOST_IMPORTANT = "most_important"
    SECOND = "second"
    THIRD = "third"
    NOT_IMPORTANT = "not_important"


@dataclass
class PRDASegment:
    """PRDA 片段"""
    type: PRDAType
    priority: Priority
    message_index: int
    content: str
    tool_call: Optional[Dict] = None
    thinking: Optional[str] = None
    metadata: Dict = field(default_factory=dict)
    
    # 可视化颜色
    color: str = ""
    
    def __post_init__(self):
        """设置可视化颜色"""
        color_map = {
            PRDAType.PERCEPTION: "#808080",      # 灰色
            PRDAType.REASONING: "#4A90E2",       # 蓝色
            PRDAType.DECISION: "#FFB84D",        # 金色/亮橙
            PRDAType.ACTION: "#A0A0A0",          # 灰色
            PRDAType.TOOL_USE_ERROR: "#E74C3C",  # 红色
            PRDAType.KEY_INSIGHTS: "#F39C12"     # 橙色
        }
        self.color = color_map.get(self.type, "#000000")


@dataclass
class PRDACycle:
    """一个完整的 PRDA 循环"""
    cycle_id: int
    perception: List[PRDASegment] = field(default_factory=list)
    reasoning: List[PRDASegment] = field(default_factory=list)
    decision: List[PRDASegment] = field(default_factory=list)
    action: List[PRDASegment] = field(default_factory=list)
    errors: List[PRDASegment] = field(default_factory=list)
    key_insights: List[PRDASegment] = field(default_factory=list)
    
    def get_all_segments(self) -> List[PRDASegment]:
        """获取所有片段"""
        return (self.perception + self.reasoning + self.decision + 
                self.action + self.errors + self.key_insights)


class PRDAExtractor:
    """PRDA 提取器 - 第一轮分段"""
    
    # 工具名称分类
    PERCEPTION_TOOLS = {
        'read', 'view', 'glob', 'grep', 'search', 
        'codebase_search', 'codebase-retrieval',
        'list', 'cat', 'find', 'mcp_scouts_scouts_search'
    }
    
    ACTION_TOOLS = {
        'write', 'save-file', 'str-replace-editor', 
        'str_replace', 'search_replace',
        'run_terminal_cmd', 'launch-process', 'cmd_line'
    }
    
    REASONING_TOOLS = {
        'thinking', 'think-tool'
    }
    
    def __init__(self):
        self.cycles: List[PRDACycle] = []
    
    def extract_from_trace(self, trace_file: str) -> List[PRDACycle]:
        """从 trace 文件提取 PRDA 循环"""
        with open(trace_file, 'r', encoding='utf-8') as f:
            trace_data = json.load(f)
        
        conversation = trace_data.get('conversation', [])
        
        # 第一轮：基础分段
        segments = self._first_pass_segmentation(conversation)
        
        # 组织成循环
        cycles = self._organize_into_cycles(segments)
        
        self.cycles = cycles
        return cycles
    
    def _first_pass_segmentation(self, conversation: List[Dict]) -> List[PRDASegment]:
        """第一轮分段：基于工具名和消息类型"""
        segments = []
        
        for msg in conversation:
            msg_type = msg.get('type')
            msg_index = msg.get('index', 0)
            
            # 跳过用户消息（用户消息作为上下文，不单独分段）
            if msg_type == 'USER':
                continue
            
            # 检查是否有 thinking
            thinking = msg.get('thinking', '') or msg.get('thought', '')
            
            # 检查是否有 tool_call
            tool_call = msg.get('tool_call')
            
            # 1. 如果有 tool_call，根据工具名分类
            if tool_call:
                tool_name = tool_call.get('name', '')
                tool_status = tool_call.get('status', '')
                
                # 检查是否是工具错误
                if tool_status in ['failed', 'error']:
                    segment = PRDASegment(
                        type=PRDAType.TOOL_USE_ERROR,
                        priority=Priority.MOST_IMPORTANT,
                        message_index=msg_index,
                        content=f"Tool '{tool_name}' failed",
                        tool_call=tool_call,
                        thinking=thinking,
                        metadata={'tool_name': tool_name, 'status': tool_status}
                    )
                    segments.append(segment)
                    continue
                
                # 根据工具名分类
                if self._is_perception_tool(tool_name):
                    segment = PRDASegment(
                        type=PRDAType.PERCEPTION,
                        priority=Priority.SECOND,
                        message_index=msg_index,
                        content=f"Perception: {tool_name}",
                        tool_call=tool_call,
                        thinking=thinking,
                        metadata={'tool_name': tool_name}
                    )
                elif self._is_action_tool(tool_name):
                    segment = PRDASegment(
                        type=PRDAType.ACTION,
                        priority=Priority.NOT_IMPORTANT,
                        message_index=msg_index,
                        content=f"Action: {tool_name}",
                        tool_call=tool_call,
                        thinking=thinking,
                        metadata={'tool_name': tool_name}
                    )
                else:
                    # 未知工具，默认为 action
                    segment = PRDASegment(
                        type=PRDAType.ACTION,
                        priority=Priority.NOT_IMPORTANT,
                        message_index=msg_index,
                        content=f"Action: {tool_name}",
                        tool_call=tool_call,
                        thinking=thinking,
                        metadata={'tool_name': tool_name}
                    )

                segments.append(segment)

            # 2. 如果只有 thinking，分类为 reasoning
            elif thinking:
                segment = PRDASegment(
                    type=PRDAType.REASONING,
                    priority=Priority.THIRD,
                    message_index=msg_index,
                    content=thinking[:200] + "..." if len(thinking) > 200 else thinking,
                    thinking=thinking,
                    metadata={'has_thinking': True}
                )
                segments.append(segment)

        return segments

    def _is_perception_tool(self, tool_name: str) -> bool:
        """判断是否是 perception 工具"""
        tool_name_lower = tool_name.lower()
        return any(pt in tool_name_lower for pt in self.PERCEPTION_TOOLS)

    def _is_action_tool(self, tool_name: str) -> bool:
        """判断是否是 action 工具"""
        tool_name_lower = tool_name.lower()
        return any(at in tool_name_lower for at in self.ACTION_TOOLS)

    def _organize_into_cycles(self, segments: List[PRDASegment]) -> List[PRDACycle]:
        """
        将片段组织成 PRDA 循环

        关键逻辑：
        - 当遇到新的 REASONING 时，如果当前循环已有 reasoning 或 action，
          说明上一个 PRDA 循环已完成，应该开始新循环
        - 当遇到 PERCEPTION 时，如果当前循环已有 action，说明这是下一个循环的上下文
        - 这确保每个 thinking 块都开始一个新的 PRDA 循环
        """
        cycles = []
        current_cycle = PRDACycle(cycle_id=1)

        for segment in segments:
            # 关键修复：当遇到新的 REASONING 时，检查是否需要开始新循环
            if segment.type == PRDAType.REASONING:
                # 如果当前循环已经有 reasoning 或 action，说明这是新的循环
                if current_cycle.reasoning or current_cycle.action:
                    # 保存当前循环
                    if current_cycle.get_all_segments():
                        cycles.append(current_cycle)
                        current_cycle = PRDACycle(cycle_id=len(cycles) + 1)
                # 将 reasoning 添加到当前循环
                current_cycle.reasoning.append(segment)

            # Perception 的归属：如果当前循环已有 action，说明这是下一个循环的上下文
            elif segment.type == PRDAType.PERCEPTION:
                # 如果当前循环已经完成（有 action），这个 perception 属于下一个循环
                if current_cycle.action:
                    # 保存当前循环
                    if current_cycle.get_all_segments():
                        cycles.append(current_cycle)
                        current_cycle = PRDACycle(cycle_id=len(cycles) + 1)
                # 添加到当前循环
                current_cycle.perception.append(segment)

            # 其他类型正常添加到当前循环
            elif segment.type == PRDAType.DECISION:
                current_cycle.decision.append(segment)
            elif segment.type == PRDAType.ACTION:
                current_cycle.action.append(segment)
            elif segment.type == PRDAType.TOOL_USE_ERROR:
                current_cycle.errors.append(segment)
                # Error 也可以结束一个循环
                if current_cycle.get_all_segments():
                    cycles.append(current_cycle)
                    current_cycle = PRDACycle(cycle_id=len(cycles) + 1)
            elif segment.type == PRDAType.KEY_INSIGHTS:
                current_cycle.key_insights.append(segment)

        # 添加最后一个循环
        if current_cycle.get_all_segments():
            cycles.append(current_cycle)

        return cycles

    def extract_decisions_from_reasoning(self, cycles: List[PRDACycle]) -> List[PRDACycle]:
        """从 reasoning 中提取 decision（需要使用 decision_extractor）"""
        from decision_extractor import HybridDecisionExtractor

        extractor = HybridDecisionExtractor()

        for cycle in cycles:
            for reasoning_segment in cycle.reasoning:
                if reasoning_segment.thinking:
                    # 使用 decision_extractor 提取决策
                    decision_result = extractor.extract(
                        reasoning_segment.thinking,
                        use_llm_validation=False
                    )

                    if decision_result:
                        # 创建 decision segment
                        decision_segment = PRDASegment(
                            type=PRDAType.DECISION,
                            priority=Priority.MOST_IMPORTANT,
                            message_index=reasoning_segment.message_index,
                            content=decision_result.decision_text,
                            thinking=reasoning_segment.thinking,
                            metadata={
                                'confidence': decision_result.confidence,
                                'matched_patterns': decision_result.matched_patterns,
                                'extracted_from_reasoning': True
                            }
                        )
                        cycle.decision.append(decision_segment)

        return cycles

    def print_summary(self, cycles: List[PRDACycle]):
        """打印 PRDA 循环摘要"""
        print(f"\n{'='*80}")
        print(f"PRDA Extraction Summary")
        print(f"{'='*80}\n")
        print(f"Total Cycles: {len(cycles)}\n")

        for cycle in cycles:
            print(f"Cycle {cycle.cycle_id}:")
            print(f"  Perception: {len(cycle.perception)} segments")
            print(f"  Reasoning: {len(cycle.reasoning)} segments")
            print(f"  Decision: {len(cycle.decision)} segments")
            print(f"  Action: {len(cycle.action)} segments")
            print(f"  Errors: {len(cycle.errors)} segments")
            print(f"  Key Insights: {len(cycle.key_insights)} segments")
            print()

    def export_to_json(self, cycles: List[PRDACycle], output_file: str):
        """导出为 JSON 格式"""
        data = {
            'total_cycles': len(cycles),
            'cycles': []
        }

        for cycle in cycles:
            cycle_data = {
                'cycle_id': cycle.cycle_id,
                'perception': [self._segment_to_dict(s) for s in cycle.perception],
                'reasoning': [self._segment_to_dict(s) for s in cycle.reasoning],
                'decision': [self._segment_to_dict(s) for s in cycle.decision],
                'action': [self._segment_to_dict(s) for s in cycle.action],
                'errors': [self._segment_to_dict(s) for s in cycle.errors],
                'key_insights': [self._segment_to_dict(s) for s in cycle.key_insights]
            }
            data['cycles'].append(cycle_data)

        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

        print(f"✅ Exported to {output_file}")

    def _segment_to_dict(self, segment: PRDASegment) -> Dict:
        """将 segment 转换为字典"""
        return {
            'type': segment.type.value,
            'priority': segment.priority.value,
            'message_index': segment.message_index,
            'content': segment.content,
            'color': segment.color,
            'metadata': segment.metadata,
            'has_tool_call': segment.tool_call is not None,
            'has_thinking': segment.thinking is not None
        }


# ================ 使用示例 ================

def demo_prda_extraction():
    """演示 PRDA 提取功能"""
    extractor = PRDAExtractor()

    # 提取 PRDA 循环
    trace_file = 'examples/cursor_trace_Adjust_visibility_rules_for_PersonaEffectActor_20251103_193744.json'

    print("=" * 80)
    print("PRDA Extraction Demo")
    print("=" * 80)
    print(f"\n📁 Processing: {trace_file}\n")

    # 第一轮：基础分段
    cycles = extractor.extract_from_trace(trace_file)

    # 第二轮：从 reasoning 中提取 decision
    cycles = extractor.extract_decisions_from_reasoning(cycles)

    # 打印摘要
    extractor.print_summary(cycles)

    # 导出为 JSON
    output_file = 'prda_extraction_result.json'
    extractor.export_to_json(cycles, output_file)

    # 详细展示第一个循环
    if cycles:
        print(f"\n{'='*80}")
        print(f"Detailed View of Cycle 1")
        print(f"{'='*80}\n")

        cycle = cycles[0]

        if cycle.perception:
            print(f"📥 Perception ({len(cycle.perception)} segments):")
            for seg in cycle.perception:
                print(f"  - [{seg.message_index}] {seg.content[:80]}")

        if cycle.reasoning:
            print(f"\n🧠 Reasoning ({len(cycle.reasoning)} segments):")
            for seg in cycle.reasoning:
                print(f"  - [{seg.message_index}] {seg.content[:80]}")

        if cycle.decision:
            print(f"\n⭐ Decision ({len(cycle.decision)} segments):")
            for seg in cycle.decision:
                print(f"  - [{seg.message_index}] {seg.content[:80]}")
                if 'confidence' in seg.metadata:
                    print(f"    Confidence: {seg.metadata['confidence']:.2f}")

        if cycle.action:
            print(f"\n⚡ Action ({len(cycle.action)} segments):")
            for seg in cycle.action:
                print(f"  - [{seg.message_index}] {seg.content[:80]}")

        if cycle.errors:
            print(f"\n❌ Errors ({len(cycle.errors)} segments):")
            for seg in cycle.errors:
                print(f"  - [{seg.message_index}] {seg.content[:80]}")


if __name__ == '__main__':
    demo_prda_extraction()


