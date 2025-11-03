"""
Pattern Analysis Script
分析所有 example trace 文件，找出新的 decision 模式
"""
import json
import os
import re
from collections import Counter, defaultdict
from decision_extractor import HybridDecisionExtractor

def analyze_all_examples(examples_dir='examples'):
    """分析所有 example 文件"""
    
    extractor = HybridDecisionExtractor()
    
    # 收集所有分析数据
    all_thinking_blocks = []
    extracted_decisions = []
    missed_patterns = []
    false_positives = []
    
    # 遍历所有 trace 文件
    trace_files = [f for f in os.listdir(examples_dir) if f.endswith('.json')]
    
    print(f"找到 {len(trace_files)} 个 trace 文件")
    print("=" * 100)
    
    for i, filename in enumerate(trace_files[:10], 1):  # 先分析前10个
        filepath = os.path.join(examples_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            print(f"\n[{i}] {filename[:60]}")
            
            for item in data.get('conversation', []):
                if item.get('type') != 'ASSISTANT':
                    continue
                
                thinking = item.get('thinking')
                if not thinking or len(thinking.strip()) < 10:
                    continue
                
                thinking = thinking.strip()
                all_thinking_blocks.append({
                    'file': filename,
                    'index': item['index'],
                    'thinking': thinking,
                    'length': len(thinking)
                })
                
                # 提取 decision
                result = extractor.extract(thinking, use_llm_validation=False)
                
                if result:
                    extracted_decisions.append({
                        'file': filename,
                        'thinking': thinking,
                        'decision': result.decision_text,
                        'confidence': result.confidence,
                        'patterns': result.matched_patterns,
                        'source': result.extraction_source
                    })
        
        except Exception as e:
            print(f"   ❌ 错误: {e}")
            continue
    
    print("\n" + "=" * 100)
    print("分析完成")
    print("=" * 100)
    print(f"总 thinking blocks: {len(all_thinking_blocks)}")
    print(f"提取的 decisions: {len(extracted_decisions)}")
    print(f"提取率: {len(extracted_decisions)/len(all_thinking_blocks)*100:.1f}%")
    
    return {
        'all_thinking_blocks': all_thinking_blocks,
        'extracted_decisions': extracted_decisions
    }


def find_new_intent_patterns(data):
    """查找新的意图词模式"""
    
    print("\n" + "=" * 100)
    print("查找新的意图词模式")
    print("=" * 100)
    
    # 已有的意图词
    existing_intents = [
        '我需要', '我应该', '让我', '现在让我', '首先', '接下来', '然后',
        'I need to', 'I should', "Let me", "Let's", 'Now', 'First', 'Next', 'Then'
    ]
    
    # 查找新的意图词
    intent_candidates = []
    
    for block in data['all_thinking_blocks']:
        thinking = block['thinking']
        
        # 查找中文意图词候选
        chinese_patterns = [
            r'(我想|我打算|我将|我会|我先|我要|试试|尝试|开始|准备)',
            r'(应该|必须|需要|得|要先)',
        ]
        
        # 查找英文意图词候选
        english_patterns = [
            r'\b(I will|I\'ll|I can|I must|Let\'s|We should|We need to|We can)\b',
            r'\b(Start by|Begin by|Try to|Attempt to|Going to|Want to)\b',
        ]
        
        for pattern in chinese_patterns + english_patterns:
            matches = re.findall(pattern, thinking, re.IGNORECASE)
            intent_candidates.extend(matches)
    
    # 统计频率
    intent_counts = Counter(intent_candidates)
    
    print("\n[新意图词候选]（频率 > 3）:")
    for intent, count in intent_counts.most_common(30):
        if count > 3:
            print(f"   '{intent}': {count} 次")
    
    return intent_counts


def find_new_action_patterns(data):
    """查找新的行动词模式"""
    
    print("\n" + "=" * 100)
    print("查找新的行动词模式")
    print("=" * 100)
    
    # 已有的行动词
    existing_actions = [
        '读取', '查看', '检查', '搜索', '查找', '修改', '更新', '改',
        '分析', '理解', '创建', '新建', '总结', '归纳', '继续查找',
        'read', 'check', 'view', 'examine', 'search', 'find', 'look for', 'grep',
        'modify', 'update', 'change', 'edit', 'analyze', 'understand', 'figure out',
        'create', 'make', 'build', 'summarize'
    ]
    
    # 查找新的行动词候选
    action_candidates = []
    
    for block in data['all_thinking_blocks']:
        thinking = block['thinking']
        
        # 查找中文行动词候选
        chinese_patterns = [
            r'(运行|执行|调用|调试|测试|验证|确认|比较)',
            r'(提取|获取|筛选|过滤|排除)',
            r'(添加|插入|删除|移除|替换)',
            r'(打印|输出|显示|展示)',
            r'(探索|研究|观察|监听)',
        ]
        
        # 查找英文行动词候选  
        english_patterns = [
            r'\b(run|execute|call|invoke|debug|test|verify|validate|confirm|compare)\b',
            r'\b(extract|fetch|filter|exclude|get|obtain|retrieve)\b',
            r'\b(add|insert|delete|remove|replace|append)\b',
            r'\b(print|output|display|show|render)\b',
            r'\b(explore|investigate|observe|monitor|trace|track)\b',
            r'\b(list|enumerate|iterate|scan)\b',
        ]
        
        for pattern in chinese_patterns + english_patterns:
            matches = re.findall(pattern, thinking, re.IGNORECASE)
            action_candidates.extend(matches)
    
    # 统计频率
    action_counts = Counter(action_candidates)
    
    print("\n[新行动词候选]（频率 > 3）:")
    for action, count in action_counts.most_common(30):
        if count > 3:
            print(f"   '{action}': {count} 次")
    
    return action_counts


def find_new_exclusion_patterns(data):
    """查找新的排除模式"""
    
    print("\n" + "=" * 100)
    print("查找应该排除的模式")
    print("=" * 100)
    
    # 查找短句和纯描述性文本
    exclusion_candidates = []
    
    for block in data['all_thinking_blocks']:
        thinking = block['thinking']
        
        # 非常短的句子（可能是纯反思）
        if len(thinking) < 20:
            exclusion_candidates.append(('SHORT', thinking))
        
        # 纯描述性开头
        description_patterns = [
            r'^(这个|这是|该|此)',
            r'^(The |This |That |It |These |Those )',
            r'^(可以看到|从中可以看出|说明)',
            r'^(Here|There|According to)',
        ]
        
        for pattern in description_patterns:
            if re.match(pattern, thinking):
                exclusion_candidates.append(('DESCRIPTION', thinking[:100]))
                break
    
    print(f"\n找到 {len(exclusion_candidates)} 个可能需要排除的候选")
    print("\n[示例]:")
    for i, (reason, text) in enumerate(exclusion_candidates[:10], 1):
        print(f"   {i}. [{reason}] {text[:80]}")
    
    return exclusion_candidates


def analyze_false_positives(data):
    """分析可能的误报（低置信度的提取）"""
    
    print("\n" + "=" * 100)
    print("分析可能的误报（置信度 < 0.5）")
    print("=" * 100)
    
    low_confidence = [d for d in data['extracted_decisions'] if d['confidence'] < 0.5]
    
    print(f"\n找到 {len(low_confidence)} 个低置信度提取")
    
    for i, decision in enumerate(low_confidence[:10], 1):
        print(f"\n{i}. 置信度: {decision['confidence']:.2f}")
        print(f"   决策: {decision['decision'][:100]}")
        print(f"   模式: {', '.join(decision['patterns'])}")
        print(f"   来源: {decision['source']}")
    
    return low_confidence


def find_complex_patterns(data):
    """查找复杂模式"""
    
    print("\n" + "=" * 100)
    print("查找复杂决策模式")
    print("=" * 100)
    
    complex_patterns = {
        'conditional': [],  # 条件判断 "如果...那么..."
        'sequential': [],   # 顺序执行 "先...再..."
        'alternative': [],  # 备选方案 "或者...也可以..."
        'tool_specific': [] # 工具特定 "使用grep/codebase_search..."
    }
    
    for block in data['all_thinking_blocks']:
        thinking = block['thinking']
        
        # 条件模式
        if re.search(r'(如果|若|假如|If|When|Unless)', thinking):
            complex_patterns['conditional'].append(thinking[:100])
        
        # 顺序模式
        if re.search(r'(先|再|然后|接着|之后|首先|其次|最后|First|Then|After|Next|Finally)', thinking):
            complex_patterns['sequential'].append(thinking[:100])
        
        # 备选方案
        if re.search(r'(或者|或|也可以|alternatively|or we could|instead)', thinking):
            complex_patterns['alternative'].append(thinking[:100])
        
        # 工具特定
        if re.search(r'(grep|codebase_search|read_file|list_dir|run_terminal)', thinking):
            complex_patterns['tool_specific'].append(thinking[:100])
    
    for pattern_type, examples in complex_patterns.items():
        print(f"\n[{pattern_type}] 找到 {len(examples)} 个")
        for i, example in enumerate(examples[:3], 1):
            print(f"   {i}. {example}...")
    
    return complex_patterns


if __name__ == '__main__':
    # 分析所有 examples
    data = analyze_all_examples('examples')
    
    # 查找新模式
    intent_patterns = find_new_intent_patterns(data)
    action_patterns = find_new_action_patterns(data)
    exclusion_patterns = find_new_exclusion_patterns(data)
    false_positives = analyze_false_positives(data)
    complex_patterns = find_complex_patterns(data)
    
    # 保存分析结果
    analysis_result = {
        'stats': {
            'total_thinking_blocks': len(data['all_thinking_blocks']),
            'extracted_decisions': len(data['extracted_decisions']),
            'extraction_rate': len(data['extracted_decisions'])/len(data['all_thinking_blocks'])*100
        },
        'new_intent_patterns': dict(intent_patterns.most_common(20)),
        'new_action_patterns': dict(action_patterns.most_common(20)),
        'complex_patterns_counts': {k: len(v) for k, v in complex_patterns.items()},
        'low_confidence_count': len([d for d in data['extracted_decisions'] if d['confidence'] < 0.5])
    }
    
    with open('pattern_analysis_results.json', 'w', encoding='utf-8') as f:
        json.dump(analysis_result, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 100)
    print("✅ 分析结果已保存到: pattern_analysis_results.json")
    print("=" * 100)

