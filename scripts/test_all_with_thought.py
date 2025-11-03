"""测试包含thought字段的完整提取"""
import sys
import os
import json
sys.path.insert(0, '.')

from decision_extractor import HybridDecisionExtractor

extractor = HybridDecisionExtractor()

examples_dir = 'examples'
trace_files = [f for f in os.listdir(examples_dir) if f.endswith('.json')]

print(f"测试所有{len(trace_files)}个trace文件（包括thought字段）")
print("="*80)

total_thinking = 0
total_thought = 0
total_decisions = 0

# 只详细显示前3个文件
for i, filename in enumerate(trace_files[:3], 1):
    filepath = os.path.join(examples_dir, filename)
    
    result = extractor.process_trace_file(filepath, use_llm=False)
    
    # 统计
    decisions = result['decisions']
    thought_count = sum(1 for d in decisions if d.get('source_field') == 'thought')
    thinking_count = sum(1 for d in decisions if d.get('source_field') == 'thinking')
    
    total_thinking += thinking_count
    total_thought += thought_count
    total_decisions += len(decisions)
    
    print(f"\n[{i}] {filename[:50]}...")
    print(f"    Blocks: {result['stats']['total_thinking_blocks']} | Decisions: {len(decisions)} ({len(decisions)/result['stats']['total_thinking_blocks']*100:.0f}%)")
    print(f"    - from thinking: {thinking_count}")
    print(f"    - from thought: {thought_count}")

# 快速统计剩余文件
for filename in trace_files[3:]:
    filepath = os.path.join(examples_dir, filename)
    result = extractor.process_trace_file(filepath, use_llm=False)
    decisions = result['decisions']
    thought_count = sum(1 for d in decisions if d.get('source_field') == 'thought')
    thinking_count = sum(1 for d in decisions if d.get('source_field') == 'thinking')
    
    total_thinking += thinking_count
    total_thought += thought_count
    total_decisions += len(decisions)

print("\n" + "="*80)
print("总计统计")
print("="*80)
print(f"总decisions: {total_decisions}")
print(f"  - from thinking: {total_thinking}")
print(f"  - from thought: {total_thought}")
print(f"\nthought贡献: {total_thought}/{total_decisions} ({total_thought/total_decisions*100:.1f}%)")

