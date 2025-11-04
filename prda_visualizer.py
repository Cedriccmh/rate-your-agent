"""
PRDA Visualizer - 可视化 PRDA 结构
生成 HTML 报告展示 PRDA 循环
"""
import json
from typing import List
from prda_extractor import PRDACycle, PRDASegment, PRDAType


class PRDAVisualizer:
    """PRDA 可视化器"""
    
    def __init__(self):
        self.html_template = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PRDA Analysis Report</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4A90E2;
            padding-bottom: 10px;
        }}
        .summary {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .summary-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
        }}
        .summary-card h3 {{
            margin: 0 0 10px 0;
            font-size: 14px;
            opacity: 0.9;
        }}
        .summary-card .number {{
            font-size: 32px;
            font-weight: bold;
        }}
        .cycle {{
            margin: 30px 0;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            overflow: hidden;
        }}
        .cycle-header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px 20px;
            font-size: 18px;
            font-weight: bold;
        }}
        .cycle-body {{
            padding: 20px;
        }}
        .prda-section {{
            margin: 15px 0;
        }}
        .prda-section-title {{
            font-weight: bold;
            font-size: 16px;
            margin-bottom: 10px;
            padding: 8px 12px;
            border-radius: 5px;
            display: inline-block;
        }}
        .perception-title {{ background-color: #E8E8E8; color: #333; }}
        .reasoning-title {{ background-color: #E3F2FD; color: #1976D2; }}
        .decision-title {{ background-color: #FFF3E0; color: #F57C00; }}
        .action-title {{ background-color: #F5F5F5; color: #666; }}
        .error-title {{ background-color: #FFEBEE; color: #C62828; }}
        .insight-title {{ background-color: #FFF8E1; color: #F57F17; }}
        .segment {{
            margin: 8px 0;
            padding: 12px 15px;
            border-left: 4px solid;
            border-radius: 4px;
            background-color: #fafafa;
        }}
        .segment-perception {{ border-left-color: #808080; }}
        .segment-reasoning {{ border-left-color: #4A90E2; }}
        .segment-decision {{ border-left-color: #FFB84D; }}
        .segment-action {{ border-left-color: #A0A0A0; }}
        .segment-error {{ border-left-color: #E74C3C; }}
        .segment-insight {{ border-left-color: #F39C12; }}
        .segment-header {{
            font-size: 12px;
            color: #666;
            margin-bottom: 5px;
        }}
        .segment-content {{
            font-size: 14px;
            line-height: 1.6;
        }}
        .metadata {{
            font-size: 12px;
            color: #999;
            margin-top: 8px;
        }}
        .confidence {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 3px;
            background-color: #4CAF50;
            color: white;
            font-weight: bold;
        }}
        .confidence-high {{ background-color: #4CAF50; }}
        .confidence-medium {{ background-color: #FF9800; }}
        .confidence-low {{ background-color: #F44336; }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔄 PRDA Analysis Report</h1>
        
        <div class="summary">
            <div class="summary-card">
                <h3>Total Cycles</h3>
                <div class="number">{total_cycles}</div>
            </div>
            <div class="summary-card">
                <h3>Perception</h3>
                <div class="number">{total_perception}</div>
            </div>
            <div class="summary-card">
                <h3>Reasoning</h3>
                <div class="number">{total_reasoning}</div>
            </div>
            <div class="summary-card">
                <h3>Decision</h3>
                <div class="number">{total_decision}</div>
            </div>
            <div class="summary-card">
                <h3>Action</h3>
                <div class="number">{total_action}</div>
            </div>
            <div class="summary-card">
                <h3>Errors</h3>
                <div class="number">{total_errors}</div>
            </div>
            <div class="summary-card">
                <h3>Key Insights</h3>
                <div class="number">{total_key_insights}</div>
            </div>
        </div>
        
        {cycles_html}
    </div>
</body>
</html>
"""
    
    def generate_html_report(self, cycles: List[PRDACycle], output_file: str = 'prda_report.html'):
        """生成 HTML 报告"""
        
        # 计算统计信息
        total_cycles = len(cycles)
        total_perception = sum(len(c.perception) for c in cycles)
        total_reasoning = sum(len(c.reasoning) for c in cycles)
        total_decision = sum(len(c.decision) for c in cycles)
        total_action = sum(len(c.action) for c in cycles)
        total_errors = sum(len(c.errors) for c in cycles)
        total_key_insights = sum(len(c.key_insights) for c in cycles)
        
        # 生成每个 cycle 的 HTML
        cycles_html = ""
        for cycle in cycles:
            cycles_html += self._generate_cycle_html(cycle)
        
        # 填充模板
        html = self.html_template.format(
            total_cycles=total_cycles,
            total_perception=total_perception,
            total_reasoning=total_reasoning,
            total_decision=total_decision,
            total_action=total_action,
            total_errors=total_errors,
            total_key_insights=total_key_insights,
            cycles_html=cycles_html
        )
        
        # 写入文件
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html)

        print(f"✅ HTML report generated: {output_file}")
        return output_file

    def _generate_cycle_html(self, cycle: PRDACycle) -> str:
        """生成单个 cycle 的 HTML"""

        sections_html = ""

        # Perception
        if cycle.perception:
            sections_html += self._generate_section_html(
                "📥 Perception", "perception", cycle.perception
            )

        # Reasoning
        if cycle.reasoning:
            sections_html += self._generate_section_html(
                "🧠 Reasoning", "reasoning", cycle.reasoning
            )

        # Decision
        if cycle.decision:
            sections_html += self._generate_section_html(
                "⭐ Decision", "decision", cycle.decision
            )

        # Action
        if cycle.action:
            sections_html += self._generate_section_html(
                "⚡ Action", "action", cycle.action
            )

        # Errors
        if cycle.errors:
            sections_html += self._generate_section_html(
                "❌ Errors", "error", cycle.errors
            )

        # Key Insights
        if cycle.key_insights:
            sections_html += self._generate_section_html(
                "💡 Key Insights", "insight", cycle.key_insights
            )

        return f"""
        <div class="cycle">
            <div class="cycle-header">Cycle {cycle.cycle_id}</div>
            <div class="cycle-body">
                {sections_html}
            </div>
        </div>
        """

    def _generate_section_html(self, title: str, section_type: str, segments: List[PRDASegment]) -> str:
        """生成单个 section 的 HTML"""

        segments_html = ""
        for segment in segments:
            segments_html += self._generate_segment_html(segment, section_type)

        return f"""
        <div class="prda-section">
            <div class="prda-section-title {section_type}-title">{title} ({len(segments)})</div>
            {segments_html}
        </div>
        """

    def _generate_segment_html(self, segment: PRDASegment, section_type: str) -> str:
        """生成单个 segment 的 HTML"""

        # 元数据
        metadata_html = ""

        if 'confidence' in segment.metadata:
            confidence = segment.metadata['confidence']
            confidence_class = "confidence-high" if confidence >= 0.8 else "confidence-medium" if confidence >= 0.5 else "confidence-low"
            metadata_html += f'<span class="confidence {confidence_class}">Confidence: {confidence:.2f}</span> '

        if 'tool_name' in segment.metadata:
            metadata_html += f'<span>Tool: {segment.metadata["tool_name"]}</span> '

        if 'matched_patterns' in segment.metadata:
            patterns = segment.metadata['matched_patterns']
            metadata_html += f'<span>Patterns: {len(patterns)}</span> '

        return f"""
        <div class="segment segment-{section_type}">
            <div class="segment-header">[Message #{segment.message_index}]</div>
            <div class="segment-content">{self._escape_html(segment.content)}</div>
            {f'<div class="metadata">{metadata_html}</div>' if metadata_html else ''}
        </div>
        """

    def _escape_html(self, text: str) -> str:
        """转义 HTML 特殊字符"""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;')
                .replace("'", '&#39;')
                .replace('\n', '<br>'))


# ================ 使用示例 ================

def demo_prda_visualization():
    """演示 PRDA 可视化功能"""
    from prda_analyzer import PRDAAnalyzer

    analyzer = PRDAAnalyzer()
    visualizer = PRDAVisualizer()

    trace_file = 'examples/cursor_trace_Adjust_visibility_rules_for_PersonaEffectActor_20251103_193744.json'

    print("=" * 80)
    print("PRDA Visualization Demo")
    print("=" * 80)
    print(f"\n📁 Processing: {trace_file}\n")

    # 分析
    cycles = analyzer.analyze_trace(trace_file, use_llm=False)

    # 生成 HTML 报告
    output_file = visualizer.generate_html_report(cycles, 'prda_report.html')

    print(f"\n✅ Done! Open {output_file} in your browser to view the report.")


if __name__ == '__main__':
    demo_prda_visualization()


