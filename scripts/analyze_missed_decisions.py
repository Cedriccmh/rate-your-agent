#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析所有 missed decisions 的脚本
输出详细信息供人工分析
"""
import json
import sys
import io
import os
import re
from pathlib import Path

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from decision_extractor import HybridDecisionExtractor

def analyze_missed_decisions(examples_dir='examples'):
    """分析所有 missed decisions - 直接处理所有trace文件"""
    
    # 初始化提取器
    extractor = HybridDecisionExtractor()
    
    # 收集所有未识别的样例
    missed = []
    
    # 获取所有trace文件
    trace_files = [f for f in os.listdir(examples_dir) if f.endswith('.json')]
    
    print(f"正在处理 {len(trace_files)} 个 trace 文件...")
    print()
    
    # 处理每个文件
    for filename in trace_files:
        filepath = os.path.join(examples_dir, filename)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 检查每个thinking block
            for item in data.get('conversation', []):
                if item.get('type') != 'ASSISTANT':
                    continue
                
                thinking = item.get('thinking')
                if not thinking or len(thinking.strip()) < 10:
                    continue
                
                # 尝试提取决策
                extraction = extractor.extract(thinking.strip(), use_llm_validation=False)
                
                # 如果未识别，加入列表
                if not extraction:
                    missed.append({
                        'file': filename,
                        'thinking': thinking
                    })
                    
        except Exception as e:
            print(f"处理文件 {filename} 时出错: {e}")
            continue
    
    print(f"完成！共找到 {len(missed)} 个未识别的 thinking blocks")
    print()
    
    print("=" * 100)
    print(f"所有 Missed Decisions 详细分析 (总计: {len(missed)} 个)")
    print("=" * 100)
    print()
    
    for i, item in enumerate(missed, 1):
        filename = item.get('file', 'Unknown')
        thinking = item.get('thinking', '')
        
        # 截取文件名（只保留关键部分）
        short_name = filename.replace('cursor_trace_', '')
        # 移除日期时间戳 (格式: _YYYYMMDD_HHMMSS.json)
        short_name = re.sub(r'_\d{8}_\d{6}\.json$', '', short_name)
        
        print(f"【案例 {i}】")
        print(f"文件: {short_name}")
        print(f"长度: {len(thinking)} 字符")
        print("-" * 100)
        print(f"内容:")
        print(thinking)
        print("-" * 100)
        
        # 分析特征
        features = []
        if '我需要' in thinking or 'I need' in thinking:
            features.append('[V] 有明确意图')
        if '让我' in thinking or 'Let me' in thinking:
            features.append('[V] 有让我')
        if '好的' in thinking or 'Okay' in thinking:
            features.append('[!] 有确认词')
        if '需要' in thinking and '我需要' not in thinking:
            features.append('[V] 有隐式意图')
        if '用户需要' in thinking:
            features.append('[V] 有第三人称')
        if '\n' in thinking and '1.' in thinking:
            features.append('[!] 有列表格式')
        if '已经' in thinking or 'already' in thinking:
            features.append('[!] 有完成状态')
        if '。' in thinking and thinking.count('。') > 1:
            features.append('[!] 多句子')
        
        print(f"特征: {', '.join(features) if features else '无明显特征'}")
        print()
        print()

    # 统计
    print("=" * 100)
    print("统计分析")
    print("=" * 100)
    
    # 按长度分布
    lengths = [len(item['thinking']) for item in missed]
    print(f"\n长度分布:")
    print(f"  最短: {min(lengths)} 字符")
    print(f"  最长: {max(lengths)} 字符")
    print(f"  平均: {sum(lengths) / len(lengths):.1f} 字符")
    
    # 按特征分类
    has_intent = sum(1 for item in missed if '我需要' in item['thinking'] or 'I need' in item['thinking'])
    has_let_me = sum(1 for item in missed if '让我' in item['thinking'] or 'Let me' in item['thinking'])
    has_confirmation = sum(1 for item in missed if '好的' in item['thinking'] or 'Okay' in item['thinking'])
    has_implicit = sum(1 for item in missed if '需要' in item['thinking'] and '我需要' not in item['thinking'])
    has_list = sum(1 for item in missed if '\n' in item['thinking'] and '1.' in item['thinking'])
    has_completion = sum(1 for item in missed if '已经' in item['thinking'] or 'already' in item['thinking'])
    
    print(f"\n特征统计:")
    print(f"  有明确意图 (我需要/I need): {has_intent} ({has_intent/len(missed)*100:.1f}%)")
    print(f"  有让我 (让我/Let me): {has_let_me} ({has_let_me/len(missed)*100:.1f}%)")
    print(f"  有确认词 (好的/Okay): {has_confirmation} ({has_confirmation/len(missed)*100:.1f}%)")
    print(f"  有隐式意图 (需要): {has_implicit} ({has_implicit/len(missed)*100:.1f}%)")
    print(f"  有列表格式: {has_list} ({has_list/len(missed)*100:.1f}%)")
    print(f"  有完成状态 (已经): {has_completion} ({has_completion/len(missed)*100:.1f}%)")
    
    print()


if __name__ == '__main__':
    analyze_missed_decisions()

