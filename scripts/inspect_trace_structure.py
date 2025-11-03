"""查看trace文件结构，查找thought字段"""
import json
import os

examples_dir = 'examples'
trace_files = [f for f in os.listdir(examples_dir) if f.endswith('.json')]

print(f"检查 {len(trace_files)} 个trace文件...")
print()

# 查看第一个文件的结构
first_file = os.path.join(examples_dir, trace_files[0])

with open(first_file, 'r', encoding='utf-8') as f:
    data = json.load(f)

print("="*80)
print(f"文件: {trace_files[0]}")
print("="*80)
print("\n顶层字段:")
for key in data.keys():
    print(f"  - {key}")

if 'conversation' in data and data['conversation']:
    print("\nconversation[0]字段:")
    for key in data['conversation'][0].keys():
        value = data['conversation'][0][key]
        if isinstance(value, str):
            preview = value[:50] + "..." if len(value) > 50 else value
        else:
            preview = str(value)[:50]
        print(f"  - {key}: {preview}")

# 查找是否有thought字段
print("\n" + "="*80)
print("查找thought字段...")
print("="*80)

thought_count = 0
thinking_count = 0

for filename in trace_files[:5]:  # 检查前5个文件
    filepath = os.path.join(examples_dir, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    for item in data.get('conversation', []):
        if 'thought' in item:
            thought_count += 1
        if 'thinking' in item:
            thinking_count += 1

print(f"\n前5个文件中:")
print(f"  - 有'thought'字段: {thought_count}个")
print(f"  - 有'thinking'字段: {thinking_count}个")

# 查看完整的item示例
print("\n" + "="*80)
print("ASSISTANT类型item示例:")
print("="*80)
for item in data.get('conversation', []):
    if item.get('type') == 'ASSISTANT':
        print(json.dumps(item, indent=2, ensure_ascii=False)[:500])
        break

