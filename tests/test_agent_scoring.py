"""
Agent Scoring 测试脚本
演示评分系统的功能
"""
import sys
import os
import json
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from agent_scorer import HybridScorer, ProgrammaticScorer
from decision_extractor import HybridDecisionExtractor


def test_single_trace():
    """测试单个 trace 文件的评分"""
    print("=" * 80)
    print(" " * 25 + "单个 Trace 评分测试")
    print("=" * 80)
    
    scorer = HybridScorer()
    
    # 选择一个示例文件
    trace_file = 'examples/cursor_trace_Adjust_visibility_rules_for_PersonaEffectActor_20251103_193744.json'
    
    if not os.path.exists(trace_file):
        print(f"❌ 文件不存在: {trace_file}")
        return
    
    print(f"\n📁 评估文件: {trace_file}")
    print(f"{'─' * 80}\n")
    
    # 评分
    score = scorer.score_trace_file(trace_file, use_llm_calibration=False)
    
    # 显示结果
    print(f"📊 总体评分")
    print(f"  总分: {score.total_score:.1f}/100")
    print(f"  等级: {score.grade}")
    print(f"  评价: {_get_grade_description(score.grade)}")
    
    print(f"\n📈 维度评分")
    print(f"{'─' * 80}")
    
    for dim_name, dim_score in score.dimensions.items():
        print(f"\n  {_format_dimension_name(dim_name)}")
        print(f"    得分: {dim_score.score:.1f}/100")
        print(f"    权重: {dim_score.weight * 100:.0f}%")
        print(f"    加权得分: {dim_score.weighted_score:.1f}")
        
        if dim_score.details:
            print(f"    细节:")
            for key, value in dim_score.details.items():
                print(f"      - {key}: {value:.1f}")
    
    print(f"\n📊 统计信息")
    print(f"{'─' * 80}")
    for key, value in score.statistics.items():
        print(f"  {key}: {value}")
    
    print(f"\n{'=' * 80}\n")


def test_batch_scoring():
    """测试批量评分"""
    print("=" * 80)
    print(" " * 25 + "批量 Trace 评分测试")
    print("=" * 80)
    
    scorer = HybridScorer()
    
    # 获取所有示例文件
    examples_dir = 'examples'
    if not os.path.exists(examples_dir):
        print(f"❌ 目录不存在: {examples_dir}")
        return
    
    trace_files = [
        os.path.join(examples_dir, f) 
        for f in os.listdir(examples_dir) 
        if f.endswith('.json')
    ][:5]  # 只测试前5个文件
    
    print(f"\n📁 评估 {len(trace_files)} 个文件")
    print(f"{'─' * 80}\n")
    
    # 批量评分
    report = scorer.batch_score(trace_files, use_llm=False)
    
    # 显示汇总结果
    summary = report.get('summary', {})
    
    print(f"📊 汇总统计")
    print(f"  平均分: {summary.get('average_score', 0):.1f}/100")
    print(f"  中位数: {summary.get('median_score', 0):.1f}/100")
    
    print(f"\n🏆 等级分布")
    grade_dist = summary.get('grade_distribution', {})
    for grade in ['S', 'A', 'B', 'C', 'D']:
        count = grade_dist.get(grade, 0)
        bar = '█' * count
        print(f"  {grade}: {bar} ({count})")
    
    print(f"\n📋 详细结果")
    print(f"{'─' * 80}")
    
    for result in report.get('detailed_results', [])[:5]:
        trace_id = os.path.basename(result['trace_id'])
        print(f"\n  {trace_id}")
        print(f"    总分: {result['total_score']:.1f}/100")
        print(f"    等级: {result['grade']}")
        print(f"    决策数: {result['statistics']['total_decisions']}")
    
    print(f"\n{'=' * 80}\n")


def test_dimension_scoring():
    """测试各维度评分的详细逻辑"""
    print("=" * 80)
    print(" " * 25 + "维度评分详细测试")
    print("=" * 80)
    
    scorer = ProgrammaticScorer()
    extractor = HybridDecisionExtractor()
    
    # 创建测试数据
    test_thinking = """用户想要修改 PersonaEffectActor 的可见性规则。

让我先搜索相关的代码文件。"""
    
    decision = extractor.extract(test_thinking, use_llm_validation=False)
    
    if not decision:
        print("❌ 无法提取决策")
        return
    
    print(f"\n📝 测试决策")
    print(f"  文本: {decision.decision_text}")
    print(f"  置信度: {decision.confidence:.2f}")
    print(f"  匹配模式: {', '.join(decision.matched_patterns)}")
    
    # 测试决策质量评分
    print(f"\n📊 决策质量评分测试")
    print(f"{'─' * 80}")
    
    dim_score = scorer._score_decision_quality([decision])
    
    print(f"  总分: {dim_score.score:.1f}/100")
    print(f"  细节:")
    for key, value in dim_score.details.items():
        print(f"    - {key}: {value:.1f}")
    
    print(f"\n{'=' * 80}\n")


def _format_dimension_name(name: str) -> str:
    """格式化维度名称"""
    name_map = {
        'decision_quality': '决策质量',
        'execution_efficiency': '执行效率',
        'problem_understanding': '问题理解',
        'code_quality': '代码质量',
        'task_completion': '任务完成度'
    }
    return name_map.get(name, name)


def _get_grade_description(grade: str) -> str:
    """获取等级描述"""
    descriptions = {
        'S': '优秀 - Agent 表现卓越',
        'A': '良好 - Agent 表现良好',
        'B': '中等 - Agent 基本完成任务',
        'C': '及格 - Agent 勉强完成任务',
        'D': '不及格 - Agent 未能有效完成任务'
    }
    return descriptions.get(grade, '未知')


def main():
    """主测试函数"""
    print("\n")
    print("🎯 Agent Scoring System - 测试套件")
    print("=" * 80)
    print()
    
    # 测试1: 单个文件评分
    test_single_trace()
    
    # 测试2: 批量评分
    test_batch_scoring()
    
    # 测试3: 维度评分详细测试
    test_dimension_scoring()
    
    print("✅ 所有测试完成！")


if __name__ == '__main__':
    main()

