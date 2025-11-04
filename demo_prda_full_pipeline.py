"""
PRDA 完整流程演示
展示从 trace 文件到可视化报告的完整流程
"""
import os
import sys
from prda_analyzer import PRDAAnalyzer
from prda_visualizer import PRDAVisualizer


def demo_full_pipeline(trace_file: str, output_prefix: str = "demo"):
    """
    完整的 PRDA 分析流程演示
    
    Args:
        trace_file: trace 文件路径
        output_prefix: 输出文件前缀
    """
    
    print("=" * 80)
    print("🔄 PRDA 完整流程演示")
    print("=" * 80)
    print()
    
    # 检查文件是否存在
    if not os.path.exists(trace_file):
        print(f"❌ 错误: 文件不存在 - {trace_file}")
        return
    
    print(f"📁 输入文件: {trace_file}")
    print(f"📝 输出前缀: {output_prefix}")
    print()
    
    # ========== 步骤 1: PRDA 分析 ==========
    print("=" * 80)
    print("步骤 1: PRDA 分析")
    print("=" * 80)
    print()
    
    analyzer = PRDAAnalyzer()
    
    print("🔄 正在分析 trace 文件...")
    cycles = analyzer.analyze_trace(trace_file, use_llm=False)
    
    print(f"✅ 分析完成！")
    print()
    
    # 打印摘要
    analyzer.extractor.print_summary(cycles)
    
    # ========== 步骤 2: 生成分析报告 ==========
    print("=" * 80)
    print("步骤 2: 生成分析报告")
    print("=" * 80)
    print()
    
    report_file = f"{output_prefix}_analysis_report.json"
    report = analyzer.generate_report(cycles, report_file)
    
    print(f"📊 报告统计:")
    print(f"  - 总循环数: {report['summary']['total_cycles']}")
    print(f"  - Perception: {report['summary']['total_perception']} segments")
    print(f"  - Reasoning: {report['summary']['total_reasoning']} segments")
    print(f"  - Decision: {report['summary']['total_decision']} segments")
    print(f"  - Action: {report['summary']['total_action']} segments")
    print(f"  - Errors: {report['summary']['total_errors']} segments")
    print(f"  - Key Insights: {report['summary']['total_key_insights']} segments")
    print()
    
    # ========== 步骤 3: 生成可视化报告 ==========
    print("=" * 80)
    print("步骤 3: 生成可视化报告")
    print("=" * 80)
    print()
    
    visualizer = PRDAVisualizer()
    html_file = f"{output_prefix}_report.html"
    
    print("🎨 正在生成 HTML 报告...")
    visualizer.generate_html_report(cycles, html_file)
    print()
    
    # ========== 步骤 4: 展示关键洞察 ==========
    print("=" * 80)
    print("步骤 4: 关键洞察")
    print("=" * 80)
    print()
    
    total_key_insights = 0
    for cycle_data in report['cycles']:
        if cycle_data['key_insights']:
            total_key_insights += len(cycle_data['key_insights'])
            print(f"📍 Cycle {cycle_data['cycle_id']}:")
            for insight in cycle_data['key_insights']:
                print(f"  ⭐ {insight['content'][:100]}...")
                print(f"     Confidence: {insight['confidence']:.2f} | Method: {insight['method']}")
            print()
    
    if total_key_insights == 0:
        print("  ℹ️  未识别到关键洞察")
        print()
    
    # ========== 总结 ==========
    print("=" * 80)
    print("✅ 完成！")
    print("=" * 80)
    print()
    print("📂 生成的文件:")
    print(f"  1. {report_file} - JSON 格式的分析报告")
    print(f"  2. {html_file} - HTML 格式的可视化报告")
    print()
    print(f"💡 提示: 在浏览器中打开 {html_file} 查看可视化报告")
    print()


def demo_batch_analysis(examples_dir: str = "examples", limit: int = 5):
    """
    批量分析多个 trace 文件
    
    Args:
        examples_dir: trace 文件目录
        limit: 最多分析的文件数量
    """
    
    print("=" * 80)
    print("🔄 批量 PRDA 分析")
    print("=" * 80)
    print()
    
    # 获取所有 trace 文件
    trace_files = [
        os.path.join(examples_dir, f)
        for f in os.listdir(examples_dir)
        if f.endswith('.json')
    ]
    
    if not trace_files:
        print(f"❌ 错误: 在 {examples_dir} 中未找到 trace 文件")
        return
    
    print(f"📁 找到 {len(trace_files)} 个 trace 文件")
    print(f"📊 将分析前 {limit} 个文件")
    print()
    
    # 批量分析
    results = []
    
    for i, trace_file in enumerate(trace_files[:limit], 1):
        print(f"[{i}/{min(limit, len(trace_files))}] 分析: {os.path.basename(trace_file)}")
        
        try:
            analyzer = PRDAAnalyzer()
            cycles = analyzer.analyze_trace(trace_file, use_llm=False)
            
            result = {
                'file': os.path.basename(trace_file),
                'total_cycles': len(cycles),
                'total_perception': sum(len(c.perception) for c in cycles),
                'total_reasoning': sum(len(c.reasoning) for c in cycles),
                'total_decision': sum(len(c.decision) for c in cycles),
                'total_action': sum(len(c.action) for c in cycles),
                'total_errors': sum(len(c.errors) for c in cycles),
                'total_key_insights': sum(len(c.key_insights) for c in cycles)
            }
            
            results.append(result)
            print(f"  ✅ 完成: {result['total_cycles']} cycles, {result['total_key_insights']} key insights")
            
        except Exception as e:
            print(f"  ❌ 失败: {e}")
        
        print()
    
    # 打印汇总
    print("=" * 80)
    print("📊 批量分析汇总")
    print("=" * 80)
    print()
    
    for result in results:
        print(f"📄 {result['file']}")
        print(f"  Cycles: {result['total_cycles']}")
        print(f"  P: {result['total_perception']} | R: {result['total_reasoning']} | D: {result['total_decision']} | A: {result['total_action']}")
        print(f"  Errors: {result['total_errors']} | Key Insights: {result['total_key_insights']}")
        print()


if __name__ == '__main__':
    # 默认使用示例文件
    default_trace = 'examples/cursor_trace_Adjust_visibility_rules_for_PersonaEffectActor_20251103_193744.json'
    
    if len(sys.argv) > 1:
        if sys.argv[1] == '--batch':
            # 批量分析模式
            limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
            demo_batch_analysis(limit=limit)
        else:
            # 单文件分析模式
            trace_file = sys.argv[1]
            output_prefix = sys.argv[2] if len(sys.argv) > 2 else "demo"
            demo_full_pipeline(trace_file, output_prefix)
    else:
        # 默认模式
        print("💡 使用方法:")
        print("  python demo_prda_full_pipeline.py <trace_file> [output_prefix]")
        print("  python demo_prda_full_pipeline.py --batch [limit]")
        print()
        print("📝 使用默认示例文件...")
        print()
        demo_full_pipeline(default_trace, "demo")

