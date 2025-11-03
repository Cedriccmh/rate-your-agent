"""
分析 missed_decisions_full_analysis.txt
分类：真阴性（正确未提取）vs 假阴性（应该提取但漏了）
"""
import re
from typing import List, Dict

def parse_missed_decisions(filepath: str) -> List[Dict]:
    """解析 missed_decisions_full_analysis.txt"""
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    cases = []
    # 匹配每个案例
    pattern = r'【案例 (\d+)】\n文件: (.+?)\n长度: (\d+) 字符.*?\n内容:\n(.*?)\n-{100}\n特征: (.+?)(?:\n\n|\n$)'
    
    matches = re.finditer(pattern, content, re.DOTALL)
    for match in matches:
        case_id = int(match.group(1))
        filename = match.group(2)
        length = int(match.group(3))
        text = match.group(4).strip()
        features = match.group(5).strip()
        
        cases.append({
            'id': case_id,
            'filename': filename,
            'length': length,
            'text': text,
            'features': features
        })
    
    return cases


def classify_case(case: Dict) -> Dict:
    """
    分类单个案例
    
    返回:
        {
            'classification': 'TRUE_NEGATIVE' | 'FALSE_NEGATIVE',
            'reason': '分类原因',
            'confidence': 'HIGH' | 'MEDIUM' | 'LOW'
        }
    """
    text = case['text']
    features = case['features']
    
    # ===== 真阴性模式（正确未提取） =====
    
    # 1. 纯状态确认/完成陈述（无后续行动）
    if re.search(r'^(完美|太好了|很好|好了)[！。，,].*(?:成功了|完成了|没有错误)[。！]$', text):
        if not re.search(r'(现在|接下来|然后|让我|需要|应该)', text):
            return {
                'classification': 'TRUE_NEGATIVE',
                'reason': '纯状态确认，无后续行动',
                'confidence': 'HIGH'
            }
    
    # 2. 纯完成陈述（已经...了）
    if re.search(r'^(已经|已|好的，.*已经).*[。了]$', text):
        if not re.search(r'(现在|接下来|然后|让我|需要|应该)', text):
            return {
                'classification': 'TRUE_NEGATIVE',
                'reason': '纯完成陈述，无新行动',
                'confidence': 'HIGH'
            }
    
    # 3. 纯反思/等待（无具体对象）
    if re.search(r'^(继续思考|让我继续思考|等待)[。\s]*$', text):
        return {
            'classification': 'TRUE_NEGATIVE',
            'reason': '纯反思，无具体行动',
            'confidence': 'HIGH'
        }
    
    # 4. 纯总结引导（无具体内容）
    if re.search(r'^(完美|完成了|好了).*让我总结[。一]', text) and case['length'] < 30:
        return {
            'classification': 'TRUE_NEGATIVE',
            'reason': '纯总结引导，具体内容在后续',
            'confidence': 'MEDIUM'
        }
    
    # 5. 描述性陈述（这是什么）
    if re.search(r'^(找到了|发现了)[！。].*[。]$', text):
        if not re.search(r'(需要|应该|让我)', text):
            return {
                'classification': 'TRUE_NEGATIVE',
                'reason': '纯发现陈述，无行动',
                'confidence': 'HIGH'
            }
    
    # ===== 假阴性模式（应该提取但漏了） =====
    
    # 1. 确认词 + 明确行动
    if re.search(r'^(好的|OK|好了)[，。\s]+', text):
        if re.search(r'(现在|接下来|然后)(推送|提交|创建|修改|添加|检查|运行)', text):
            return {
                'classification': 'FALSE_NEGATIVE',
                'reason': '确认词+明确行动（应该提取）',
                'confidence': 'HIGH'
            }
    
    # 2. 隐式需要 + 行动
    if re.search(r'^(需要|应该|必须)', text):
        if re.search(r'(重启|修改|添加|配置|检查|更新)', text):
            return {
                'classification': 'FALSE_NEGATIVE',
                'reason': '隐式需要+行动（应该提取）',
                'confidence': 'HIGH'
            }
    
    # 3. 让我 + 具体对象/行动
    if '让我' in text:
        if re.search(r'让我(创建|总结|检查|继续|看|查看|分析)', text):
            return {
                'classification': 'FALSE_NEGATIVE',
                'reason': '让我+具体行动（应该提取）',
                'confidence': 'HIGH'
            }
    
    # 4. 简短但完整的决策（现在...）
    if re.search(r'^(现在|然后|接下来)(推送|提交|创建|修改|检查|运行)', text):
        return {
            'classification': 'FALSE_NEGATIVE',
            'reason': '简短完整决策（应该提取）',
            'confidence': 'HIGH'
        }
    
    # 5. 完成陈述 + 新行动
    if re.search(r'(已经|完成了|添加了).*[。，].*?(现在|接下来|然后|需要)', text):
        return {
            'classification': 'FALSE_NEGATIVE',
            'reason': '完成陈述+新行动（应该提取后半部分）',
            'confidence': 'MEDIUM'
        }
    
    # 6. 创建/修改完成 + 下一步行动
    if re.search(r'(创建了|添加了|修改了).*?[。，]\s*(现在|接下来)', text):
        return {
            'classification': 'FALSE_NEGATIVE',
            'reason': '操作完成+下一步（应该提取后半部分）',
            'confidence': 'MEDIUM'
        }
    
    # ===== 模糊案例（需要上下文判断） =====
    
    # 非常短的句子（< 20字符）
    if case['length'] < 20:
        if re.search(r'(现在|然后|接下来|提交|推送|检查)', text):
            return {
                'classification': 'FALSE_NEGATIVE',
                'reason': '虽短但有明确行动',
                'confidence': 'MEDIUM'
            }
        else:
            return {
                'classification': 'TRUE_NEGATIVE',
                'reason': '过短且无明确行动',
                'confidence': 'LOW'
            }
    
    # 默认：不确定，标记为假阴性（保守）
    return {
        'classification': 'UNCERTAIN',
        'reason': '需要人工判断',
        'confidence': 'LOW'
    }


def main():
    """主函数"""
    import sys
    filepath = sys.argv[1] if len(sys.argv) > 1 else 'missed_decisions_full_analysis.txt'
    cases = parse_missed_decisions(filepath)
    
    print(f"解析到 {len(cases)} 个案例\n")
    
    # 分类统计
    true_negatives = []
    false_negatives = []
    uncertain = []
    
    print("=" * 100)
    print("逐案例分析")
    print("=" * 100)
    
    for case in cases:
        result = classify_case(case)
        
        print(f"\n【案例 {case['id']}】")
        print(f"文本: {case['text'][:60]}...")
        print(f"分类: {result['classification']} ({result['confidence']})")
        print(f"原因: {result['reason']}")
        print("-" * 100)
        
        if result['classification'] == 'TRUE_NEGATIVE':
            true_negatives.append((case, result))
        elif result['classification'] == 'FALSE_NEGATIVE':
            false_negatives.append((case, result))
        else:
            uncertain.append((case, result))
    
    # 总结
    print("\n" + "=" * 100)
    print("分类统计")
    print("=" * 100)
    print(f"\n真阴性（正确未提取）: {len(true_negatives)} ({len(true_negatives)/len(cases)*100:.1f}%)")
    print(f"假阴性（应该提取但漏了）: {len(false_negatives)} ({len(false_negatives)/len(cases)*100:.1f}%)")
    print(f"不确定（需要人工判断）: {len(uncertain)} ({len(uncertain)/len(cases)*100:.1f}%)")
    
    # 详细列表
    if false_negatives:
        print("\n" + "=" * 100)
        print("假阴性案例（需要优化提取器）")
        print("=" * 100)
        for case, result in false_negatives:
            print(f"\n案例 {case['id']}: {result['reason']}")
            print(f"  文本: {case['text']}")
            print(f"  特征: {case['features']}")
    
    if true_negatives:
        print("\n" + "=" * 100)
        print("真阴性案例（当前过滤正确）")
        print("=" * 100)
        for case, result in true_negatives[:5]:  # 只显示前5个
            print(f"\n案例 {case['id']}: {result['reason']}")
            print(f"  文本: {case['text']}")
    
    if uncertain:
        print("\n" + "=" * 100)
        print("不确定案例（需要人工review）")
        print("=" * 100)
        for case, result in uncertain[:10]:  # 只显示前10个
            print(f"\n案例 {case['id']}: {result['reason']}")
            print(f"  文本: {case['text']}")
    
    # 导出结果
    output = {
        'true_negatives': [
            {'id': c['id'], 'text': c['text'], 'reason': r['reason']} 
            for c, r in true_negatives
        ],
        'false_negatives': [
            {'id': c['id'], 'text': c['text'], 'reason': r['reason']} 
            for c, r in false_negatives
        ],
        'uncertain': [
            {'id': c['id'], 'text': c['text'], 'reason': r['reason']} 
            for c, r in uncertain
        ]
    }
    
    import json
    with open('missed_decisions_classification.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print("\n✅ 分类结果已保存到: missed_decisions_classification.json")


if __name__ == '__main__':
    main()

