"""测试thought字段提取"""
import sys
import json
sys.path.insert(0, '.')

from decision_extractor import HybridDecisionExtractor

# 测试包含thought的文件
test_file = 'examples/cursor_trace_Configure_code_argument_in_mcp.json_20251103_193744.json'

extractor = HybridDecisionExtractor()

print("="*80)
print("测试thought字段提取")
print("="*80)
print(f"文件: {test_file}")
print()

# 处理文件
result = extractor.process_trace_file(test_file, use_llm=False)

print(f"\n统计:")
print(f"  总thinking/thought blocks: {result['stats']['total_thinking_blocks']}")
print(f"  提取的decisions: {result['stats']['decisions_extracted']}")
print(f"  提取率: {result['stats']['decisions_extracted']/result['stats']['total_thinking_blocks']*100:.1f}%")

# 显示提取的thought来源决策
print("\n" + "="*80)
print("从thought字段提取的decisions:")
print("="*80)

thought_decisions = [d for d in result['decisions'] if d.get('source_field') == 'thought']
thinking_decisions = [d for d in result['decisions'] if d.get('source_field') == 'thinking']

print(f"\n从thought提取: {len(thought_decisions)}个")
print(f"从thinking提取: {len(thinking_decisions)}个")

if thought_decisions:
    print("\nthought决策示例:")
    for i, dec in enumerate(thought_decisions[:3], 1):
        print(f"\n{i}. Decision: {dec['decision_text'][:80]}...")
        print(f"   置信度: {dec['confidence']:.2f}")
        print(f"   工具: {dec.get('tool_name', 'N/A')}")

