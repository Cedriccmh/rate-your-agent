"""
直接从examples目录分析当前未识别案例并分类
"""
import sys
import os
sys.path.insert(0, '.')

from decision_extractor import HybridDecisionExtractor
import json
import re

def classify_case_text(text: str) -> dict:
    """分类单个案例"""
    # ===== 真阴性模式（正确未提取） =====
    
    # 1. 纯状态确认/完成陈述（无后续行动）
    if re.search(r'^(完美|太好了|很好|好了)[！。，,].*(?:成功了|完成了|没有错误)[。！]$', text):
        if not re.search(r'(现在|接下来|然后|让我|需要|应该)', text):
            return {'classification': 'TRUE_NEGATIVE', 'reason': '纯状态确认，无后续行动', 'confidence': 'HIGH'}
    
    # 2. 纯完成陈述（已经...了）
    if re.search(r'^(已经|已|好的，.*已经).*[。了]$', text):
        if not re.search(r'(现在|接下来|然后|让我|需要|应该)', text):
            return {'classification': 'TRUE_NEGATIVE', 'reason': '纯完成陈述，无新行动', 'confidence': 'HIGH'}
    
    # 3. 纯反思/等待（无具体对象）
    if re.search(r'^(继续思考|让我继续思考|等待)[。\s]*$', text):
        return {'classification': 'TRUE_NEGATIVE', 'reason': '纯反思，无具体行动', 'confidence': 'HIGH'}
    
    # 4. 纯描述性陈述
    if re.search(r'^(找到了|发现了|看来|看起来)[！。].*[。]$', text):
        if not re.search(r'(需要|应该|让我)', text):
            return {'classification': 'TRUE_NEGATIVE', 'reason': '纯描述陈述，无行动', 'confidence': 'HIGH'}
    
    # ===== 假阴性模式（应该提取但漏了） =====
    
    # 1. 确认词 + 明确行动
    if re.search(r'^(好的|OK|好了)[，。\s]+', text):
        if re.search(r'(现在|接下来|然后)(推送|提交|创建|修改|添加|检查|运行)', text):
            return {'classification': 'FALSE_NEGATIVE', 'reason': '确认词+明确行动（应该提取）', 'confidence': 'HIGH'}
    
    # 2. 简短但完整的决策（现在...）
    if re.search(r'^(现在|然后|接下来)(推送|提交|创建|修改|检查|运行)', text):
        return {'classification': 'FALSE_NEGATIVE', 'reason': '简短完整决策（应该提取）', 'confidence': 'HIGH'}
    
    # 3. 让我 + 具体对象/行动
    if '让我' in text:
        if re.search(r'让我(创建|总结|检查|继续|看|查看|分析|整理|尝试|运行)', text):
            return {'classification': 'FALSE_NEGATIVE', 'reason': '让我+具体行动（应该提取）', 'confidence': 'HIGH'}
    
    # 4. 完成陈述 + 新行动
    if re.search(r'(已经|完成了|添加了|创建了).*[。，].*?(现在|接下来|然后|需要)', text):
        return {'classification': 'FALSE_NEGATIVE', 'reason': '完成陈述+新行动（应该提取后半部分）', 'confidence': 'HIGH'}
    
    # 5. 隐式需要 + 行动
    if re.search(r'^(需要|应该|必须)', text):
        if re.search(r'(重启|修改|添加|配置|检查|更新)', text):
            return {'classification': 'FALSE_NEGATIVE', 'reason': '隐式需要+行动（应该提取）', 'confidence': 'HIGH'}
    
    # ===== 模糊案例 =====
    
    # 非常短的句子（< 20字符）
    if len(text) < 20:
        if re.search(r'(现在|然后|接下来|提交|推送|检查)', text):
            return {'classification': 'FALSE_NEGATIVE', 'reason': '虽短但有明确行动', 'confidence': 'MEDIUM'}
        else:
            return {'classification': 'TRUE_NEGATIVE', 'reason': '过短且无明确行动', 'confidence': 'LOW'}
    
    # 默认：不确定
    return {'classification': 'UNCERTAIN', 'reason': '需要人工判断', 'confidence': 'LOW'}


def main():
    """主函数"""
    extractor = HybridDecisionExtractor()
    
    # 收集所有未识别的案例
    missed = []
    examples_dir = 'examples'
    
    trace_files = [f for f in os.listdir(examples_dir) if f.endswith('.json')]
    
    print(f"正在处理 {len(trace_files)} 个 trace 文件...")
    
    for filename in trace_files:
        filepath = os.path.join(examples_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            for item in data.get('conversation', []):
                if item.get('type') != 'ASSISTANT':
                    continue
                
                thinking = item.get('thinking')
                if not thinking or len(thinking.strip()) < 10:
                    continue
                
                extraction = extractor.extract(thinking.strip(), use_llm_validation=False)
                
                if not extraction:
                    missed.append({
                        'file': filename,
                        'thinking': thinking.strip()
                    })
        except Exception as e:
            continue
    
    print(f"完成！共找到 {len(missed)} 个未识别案例\n")
    
    # 分类
    true_negatives = []
    false_negatives = []
    uncertain = []
    
    print("=" * 100)
    print("逐案例分析")
    print("=" * 100)
    
    for i, item in enumerate(missed, 1):
        text = item['thinking']
        result = classify_case_text(text)
        
        # 清理特殊字符避免编码错误
        display_text = text[:70].replace('✓', '[OK]').replace('✗', '[X]').replace('⚠', '[!]')
        
        print(f"\n[案例 {i}]")
        print(f"文本: {display_text}...")
        print(f"分类: {result['classification']} ({result['confidence']})")
        print(f"原因: {result['reason']}")
        print("-" * 100)
        
        item['classification'] = result
        
        if result['classification'] == 'TRUE_NEGATIVE':
            true_negatives.append(item)
        elif result['classification'] == 'FALSE_NEGATIVE':
            false_negatives.append(item)
        else:
            uncertain.append(item)
    
    # 总结
    print("\n" + "=" * 100)
    print("分类统计")
    print("=" * 100)
    print(f"\n真阴性（正确未提取）: {len(true_negatives)} ({len(true_negatives)/len(missed)*100:.1f}%)")
    print(f"假阴性（应该提取但漏了）: {len(false_negatives)} ({len(false_negatives)/len(missed)*100:.1f}%)")
    print(f"不确定（需要人工判断）: {len(uncertain)} ({len(uncertain)/len(missed)*100:.1f}%)")
    
    # 假阴性详细列表
    if false_negatives:
        print("\n" + "=" * 100)
        print(f"假阴性案例详情 ({len(false_negatives)}个需要优化)")
        print("=" * 100)
        for i, item in enumerate(false_negatives, 1):
            print(f"\n[{i}] {item['classification']['reason']}")
            print(f"    文本: {item['thinking']}")
    
    # 导出结果
    output = {
        'true_negatives': [{'text': item['thinking'], 'reason': item['classification']['reason']} for item in true_negatives],
        'false_negatives': [{'text': item['thinking'], 'reason': item['classification']['reason']} for item in false_negatives],
        'uncertain': [{'text': item['thinking'], 'reason': item['classification']['reason']} for item in uncertain]
    }
    
    with open('missed_classification_v3.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 100)
    print("[DONE] 分类结果已保存到: missed_classification_v3.json")
    print("=" * 100)


if __name__ == '__main__':
    main()

