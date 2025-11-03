"""
测试优化后的提取器效果
针对36个假阴性案例进行验证
"""
import sys
sys.path.insert(0, '.')

from decision_extractor import HybridDecisionExtractor

# 36个假阴性案例（应该提取但之前漏了）
FALSE_NEGATIVE_CASES = [
    {
        'id': 3,
        'text': '好的，文件已经添加。现在我需要提交。我应该使用一个合适的提交信息。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 6,
        'text': '好了，所有任务都完成了。现在给用户一个总结。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 7,
        'text': '让我继续思考这个问题。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 10,
        'text': '看起来这个部分没有具体的路径，只是说"保留 Object/、MainFiles/、Data/、Utils/ 四个目录"，这样也是可以的。让我检查一下是否所有需要修改的地方都已经修改完成了。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 13,
        'text': '好的，远程仓库已经配置好了。现在我可以推送代码到 GitHub。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 15,
        'text': '好的，我已经更新了 .clangd 配置文件。现在让用户知道具体做了什么改动以及如何验证。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 16,
        'text': '我添加了 WITH_PLUGIN_SUPPORT=1，以及其他可能需要的宏。现在需要再次检查是否还有新的错误。我应该继续自动检查，而不是等用户手动重启。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 17,
        'text': '已经添加了 Windows 平台头文件路径和 Intermediate/Build 路径。现在需要用户重启 clangd。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 18,
        'text': '已添加了 TraceLog/Public 路径。现在需要检查错误。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 19,
        'text': '我添加了 UE 委托宏和项目特定的 DEFINE_PROTOCOL_BIND_HELPER 宏。现在用户需要重启 clangd。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 22,
        'text': '我创建了一个最终的平衡配置。现在需要重启 clangd 并总结现实情况。',
        'reason': '操作完成+下一步（应该提取后半部分）'
    },
    {
        'id': 23,
        'text': '''好的，已经更新了 settings.json。现在我需要：
1. 删除或重命名 .clangd 文件以避免冲突
2. 重新加载 VSCode 窗口让配置生效''',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 28,
        'text': '很好！我已经成功在配置文件开头添加了DNS配置。现在我来解释一下配置的作用。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 30,
        'text': '现在推送到 GitHub。',
        'reason': '简短完整决策（应该提取）'
    },
    {
        'id': 31,
        'text': '现在推送到远程仓库。',
        'reason': '简短完整决策（应该提取）'
    },
    {
        'id': 33,
        'text': 'Good, 现在提交',
        'reason': '简短但明确行动'
    },
    {
        'id': 34,
        'text': '好的，提交成功了。现在推送到 GitHub。',
        'reason': '确认词+明确行动（应该提取）'
    },
    {
        'id': 36,
        'text': '我已经完成了详细的分析报告，列出了所有冗余代码和优化方案。现在等待用户确认采用哪个方案。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 39,
        'text': '好的，文档已经创建完成。现在让我创建一个对比表，展示这个脚本与网页原生 tag 过滤的区别。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 40,
        'text': '完成了所有修改，现在更新 todo 状态，并更新 README 文档。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 41,
        'text': '完成了所有修改。现在检查一下文件，确保没有错误。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 42,
        'text': '好的，我已经添加了详细的调试指南。现在让我更新 README，添加调试链接。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 43,
        'text': '完成了所有修改，现在检查lint。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 46,
        'text': '检查一下最终文件列表',
        'reason': '简短但明确行动'
    },
    {
        'id': 47,
        'text': '第一步完成，添加了autoLoad配置项。现在需要添加自动加载的实现代码。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 48,
        'text': '好的，添加了自动加载功能的实现代码。现在需要在菜单中添加开关选项。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 49,
        'text': '好的，菜单项也添加了。现在需要更新版本号和描述。',
        'reason': '完成陈述+新行动（应该提取后半部分）'
    },
    {
        'id': 52,
        'text': '让我继续深入思考问题所在。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 55,
        'text': '创建了脚本文件，现在运行它。',
        'reason': '操作完成+下一步（应该提取后半部分）'
    },
    {
        'id': 56,
        'text': '好的，创建了检查脚本，现在运行它。',
        'reason': '确认词+明确行动（应该提取）'
    },
    {
        'id': 61,
        'text': '完成了！现在让我给用户一个总结。',
        'reason': '简短但明确行动'
    },
    {
        'id': 63,
        'text': '完美！我已经成功提取了完整的对话内容，包括 190 条消息（5 条用户消息，185 条 assistant 消息）。现在让我创建最终的总结文档，然后清理临时文件。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 66,
        'text': '完美！已经成功导出了用户指定的 Composer。现在让我检查一下导出的文件，确认它包含了工具调用的详细信息。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 67,
        'text': '很好！现在我可以看到所有生成的文件了。让我创建一个最终的总结文档，说明完成了什么工作。',
        'reason': '让我+具体行动（应该提取）'
    },
    {
        'id': 69,
        'text': '完成了！现在测试一下修改后的脚本。',
        'reason': '简短但明确行动'
    },
    {
        'id': 73,
        'text': '创建了一个分析脚本来检查转义符问题。现在运行它。',
        'reason': '操作完成+下一步（应该提取后半部分）'
    },
]


def test_optimization():
    """测试优化后的提取器"""
    extractor = HybridDecisionExtractor()
    
    print("=" * 100)
    print("优化后提取器测试 - 36个假阴性案例")
    print("=" * 100)
    
    results = {
        'now_extracted': [],
        'still_missed': [],
    }
    
    for case in FALSE_NEGATIVE_CASES:
        result = extractor.extract(case['text'], use_llm_validation=False)
        
        if result:
            results['now_extracted'].append({
                'id': case['id'],
                'text': case['text'],
                'decision': result.decision_text,
                'confidence': result.confidence,
                'source': result.extraction_source,
                'patterns': result.matched_patterns
            })
        else:
            results['still_missed'].append({
                'id': case['id'],
                'text': case['text'],
                'reason': case['reason']
            })
    
    # 输出结果
    print(f"\n[OK] 现在成功提取: {len(results['now_extracted'])}/{len(FALSE_NEGATIVE_CASES)} ({len(results['now_extracted'])/len(FALSE_NEGATIVE_CASES)*100:.1f}%)")
    print(f"[MISS] 仍然漏检: {len(results['still_missed'])}/{len(FALSE_NEGATIVE_CASES)} ({len(results['still_missed'])/len(FALSE_NEGATIVE_CASES)*100:.1f}%)")
    
    # 详细列表：现在成功提取的
    if results['now_extracted']:
        print("\n" + "=" * 100)
        print("[OK] 现在成功提取的案例")
        print("=" * 100)
        for item in results['now_extracted'][:15]:  # 显示前15个
            print(f"\n【案例 {item['id']}】")
            print(f"原文: {item['text'][:60]}...")
            print(f"提取: {item['decision'][:60]}...")
            print(f"置信度: {item['confidence']:.2f} | 来源: {item['source']}")
            print(f"模式: {', '.join(item['patterns'][:3])}")
    
    # 详细列表：仍然漏检的
    if results['still_missed']:
        print("\n" + "=" * 100)
        print("[MISS] 仍然漏检的案例（需要进一步优化）")
        print("=" * 100)
        for item in results['still_missed']:
            print(f"\n【案例 {item['id']}】")
            print(f"文本: {item['text'][:80]}...")
            print(f"原因: {item['reason']}")
    
    # 保存结果
    import json
    with open('optimization_test_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("\n" + "=" * 100)
    print("[DONE] 测试完成！结果已保存到: optimization_test_results.json")
    print("=" * 100)
    
    return results


if __name__ == '__main__':
    test_optimization()

