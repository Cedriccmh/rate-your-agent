"""
Cursor 工作历史完整导出脚本
导出包含用户消息、Agent回复、工具调用的完整trace
"""
import sqlite3
import json
import os
import sys
from datetime import datetime

# 配置
GLOBAL_DB = os.path.expandvars(r'%APPDATA%\Cursor\User\globalStorage\state.vscdb')
OUTPUT_DIR = '.'  # 当前目录

def try_parse_json(value, max_parse_depth=3, current_parse_depth=0):
    """递归解析 JSON 字符串，处理多层嵌套
    
    Args:
        value: 要解析的值
        max_parse_depth: 最大JSON解析深度（只计算字符串解析次数，不包括dict/list遍历）
        current_parse_depth: 当前JSON解析深度
    """
    if not isinstance(value, str):
        # 如果是 dict，递归处理其值（不增加解析深度计数）
        if isinstance(value, dict):
            return {k: try_parse_json(v, max_parse_depth, current_parse_depth) for k, v in value.items()}
        # 如果是 list，递归处理其元素（不增加解析深度计数）
        elif isinstance(value, list):
            return [try_parse_json(item, max_parse_depth, current_parse_depth) for item in value]
        return value
    
    # 如果已达到最大解析深度，不再解析
    if current_parse_depth >= max_parse_depth:
        return value
    
    # 如果是空字符串或很短的字符串，不尝试解析
    if len(value) < 2:
        return value
    
    # 检查是否看起来像 JSON（以 { 或 [ 开头）
    stripped = value.strip()
    if not (stripped.startswith('{') or stripped.startswith('[')):
        return value
    
    try:
        # 尝试解析 JSON（这里增加解析深度计数）
        parsed = json.loads(value)
        # 递归解析结果中可能的嵌套 JSON
        return try_parse_json(parsed, max_parse_depth, current_parse_depth + 1)
    except (json.JSONDecodeError, ValueError):
        # 如果解析失败，返回原字符串
        return value

def sanitize_filename(name, max_length=50):
    """清理文件名，移除非法字符并限制长度"""
    # 移除或替换非法字符
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        name = name.replace(char, '_')
    
    # 替换空格和其他特殊字符
    name = name.replace(' ', '_')
    name = name.replace('\n', '_')
    name = name.replace('\r', '_')
    
    # 移除连续的下划线
    while '__' in name:
        name = name.replace('__', '_')
    
    # 移除首尾下划线
    name = name.strip('_')
    
    # 如果为空，使用默认名称
    if not name:
        name = 'Unknown'
    
    # 限制长度
    if len(name) > max_length:
        name = name[:max_length].rstrip('_')
    
    return name


def export_composer_history(composer_id, output_file=None):
    """导出指定 Composer 的完整历史"""
    
    conn = sqlite3.connect(GLOBAL_DB)
    cursor = conn.cursor()
    
    # 收集模型信息
    model_info_collected = None
    
    # 1. 获取 Composer 元数据
    cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", 
                   (f"composerData:{composer_id}",))
    result = cursor.fetchone()
    if not result or not result[0]:
        print(f"未找到 Composer: {composer_id}")
        return
    
    # 处理可能是 bytes 或 str 的值
    value = result[0]
    if isinstance(value, bytes):
        value = value.decode('utf-8', errors='ignore')
    
    composer_data = json.loads(value)
    bubbles_header = composer_data.get('fullConversationHeadersOnly', [])
    
    print(f"Composer: {composer_data.get('name', 'Unknown')}")
    print(f"消息数: {len(bubbles_header)}")
    print(f"创建时间: {datetime.fromtimestamp(composer_data['createdAt']/1000)}")
    
    # 2. 提取所有消息
    conversation = []
    for i, bubble_info in enumerate(bubbles_header):
        bubble_id = bubble_info['bubbleId']
        bubble_type = bubble_info.get('type')
        
        cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", 
                       (f"bubbleId:{composer_id}:{bubble_id}",))
        bubble_result = cursor.fetchone()
        
        if bubble_result and bubble_result[0]:
            # 处理可能是 bytes 或 str 的值
            bubble_value = bubble_result[0]
            if isinstance(bubble_value, bytes):
                bubble_value = bubble_value.decode('utf-8', errors='ignore')
            
            bubble_data = json.loads(bubble_value)
            
            message = {
                'index': i + 1,
                'type': 'USER' if bubble_type == 1 else 'ASSISTANT',
                'text': bubble_data.get('text', ''),
                'created_at': bubble_data.get('createdAt'),
            }
            
            # 添加思考过程（如果有）- 只提取文本内容
            if 'thinking' in bubble_data and bubble_data['thinking']:
                thinking_data = bubble_data['thinking']
                # 如果thinking是dict，只提取text字段，排除signature
                if isinstance(thinking_data, dict):
                    if 'text' in thinking_data:
                        message['thinking'] = thinking_data['text']
                else:
                    message['thinking'] = thinking_data
                
            if 'thinkingDurationMs' in bubble_data:
                message['thinking_duration_ms'] = bubble_data['thinkingDurationMs']
            
            # 收集模型信息用于元数据（不添加到每条消息）
            if 'modelInfo' in bubble_data and bubble_data['modelInfo'] and not model_info_collected:
                model_info_collected = bubble_data['modelInfo']
            
            # 提取工具调用 - 只保留关键信息，并解析 JSON 字符串
            tool_data = bubble_data.get('toolFormerData', {})
            if tool_data and len(tool_data) > 1:
                tool_call = {
                    'name': tool_data.get('name'),
                    'status': tool_data.get('status'),
                }
                
                # 提取并解析原始参数（减少转义符）
                if 'rawArgs' in tool_data:
                    tool_call['raw_args'] = try_parse_json(tool_data['rawArgs'])
                
                # 提取并解析结果（减少转义符）
                if 'result' in tool_data:
                    tool_call['result'] = try_parse_json(tool_data['result'])
                
                # 提取错误信息（如果有）
                if 'error' in tool_data:
                    tool_call['error'] = try_parse_json(tool_data['error'])
                
                message['tool_call'] = tool_call
            
            conversation.append(message)
    
    # 3. 保存到文件
    if not output_file:
        # 使用清理后的名称作为文件名
        safe_name = sanitize_filename(composer_data.get('name', 'Unknown'))
        output_file = f"cursor_trace_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    full_export = {
        'composer_metadata': {
            'id': composer_id,
            'name': composer_data.get('name'),
            'created_at': composer_data.get('createdAt'),
            'last_updated': composer_data.get('lastUpdatedAt'),
            'mode': composer_data.get('unifiedMode'),
        },
        'conversation': conversation
    }
    
    # 添加模型信息到元数据（如果有）
    if model_info_collected:
        full_export['composer_metadata']['model_info'] = model_info_collected
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(full_export, f, indent=2, ensure_ascii=False)
    
    print(f"\n[OK] 导出完成: {output_file}")
    print(f"   文件大小: {os.path.getsize(output_file)/1024:.1f} KB")
    
    # 统计
    user_msgs = sum(1 for m in conversation if m['type'] == 'USER')
    assistant_msgs = sum(1 for m in conversation if m['type'] == 'ASSISTANT')
    tool_calls = sum(1 for m in conversation if 'tool_call' in m)
    
    print(f"\n[统计]")
    print(f"   用户消息: {user_msgs}")
    print(f"   Agent回复: {assistant_msgs}")
    print(f"   工具调用: {tool_calls}")
    
    conn.close()
    return output_file


def list_all_composers(save_to_file=False, max_display=None, filter_empty=True, print_to_console=True):
    """列出所有可用的 Composer
    
    Args:
        save_to_file: 是否保存清单到txt文件
        max_display: 最多显示的Composer数量，None表示显示全部
        filter_empty: 是否过滤掉消息数为0的Composer
        print_to_console: 是否打印到控制台
    """
    conn = sqlite3.connect(GLOBAL_DB)
    cursor = conn.cursor()
    
    # 查找所有 composerData 键
    cursor.execute("SELECT key FROM cursorDiskKV WHERE key LIKE 'composerData:%'")
    composer_keys = cursor.fetchall()
    
    total_count = len(composer_keys)
    display_keys = composer_keys if max_display is None else composer_keys[:max_display]
    
    output_lines = []
    header = ""
    if max_display and total_count > max_display:
        header = f"找到 {total_count} 个 Composer (显示前 {max_display} 个)"
    else:
        header = f"找到 {total_count} 个 Composer"
    
    if filter_empty:
        header += " (已过滤消息数为0的)"
    
    output_lines.append(header + ":\n")
    if print_to_console:
        print(output_lines[-1])
    
    composers = []
    skipped_empty = 0
    for key_tuple in display_keys:
        key = key_tuple[0]
        composer_id = key.replace('composerData:', '')
        
        try:
            cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", (key,))
            result = cursor.fetchone()
            
            if not result or not result[0]:
                continue  # 跳过空值
            
            # 处理可能是 bytes 或 str 的值
            value = result[0]
            if isinstance(value, bytes):
                value = value.decode('utf-8', errors='ignore')
            
            data = json.loads(value)
            
            messages_count = len(data.get('fullConversationHeadersOnly', []))
            
            # 过滤消息数为0的
            if filter_empty and messages_count == 0:
                skipped_empty += 1
                continue
            
            composer_info = {
                'id': composer_id,
                'name': data.get('name', 'Unknown'),
                'created_at': datetime.fromtimestamp(data.get('createdAt', 0)/1000),
                'created_at_timestamp': data.get('createdAt', 0),  # 用于排序
                'messages': messages_count
            }
            composers.append(composer_info)
            
        except Exception as e:
            error_text = f"   跳过 {composer_id}: {e}\n"
            if print_to_console:
                print(error_text)
            continue
    
    # 按时间倒序排序（最新的在前）
    composers.sort(key=lambda x: x['created_at_timestamp'], reverse=True)
    
    # 生成输出内容（排序后）
    for idx, composer_info in enumerate(composers, 1):
        info_text = f"{idx}. {composer_info['name']}\n"
        info_text += f"   ID: {composer_info['id']}\n"
        info_text += f"   消息数: {composer_info['messages']}\n"
        info_text += f"   时间: {composer_info['created_at']}\n\n"
        
        output_lines.append(info_text)
        if print_to_console:
            print(info_text, end='')
    
    # 添加统计信息
    stats_line = f"\n{'='*60}\n"
    stats_line += f"统计: 总共 {total_count} 个 Composer, 成功解析 {len(composers)} 个"
    if filter_empty and skipped_empty > 0:
        stats_line += f", 过滤掉 {skipped_empty} 个空会话"
    stats_line += f"\n{'='*60}\n"
    output_lines.append(stats_line)
    if print_to_console:
        print(stats_line)
    
    # 保存到文件
    if save_to_file:
        list_file = f"cursor_composers_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(list_file, 'w', encoding='utf-8') as f:
            f.writelines(output_lines)
        if print_to_console:
            print(f"清单已保存到: {list_file}")
        else:
            print(f"[OK] 清单已保存到: {list_file}")
    
    conn.close()
    return composers


def parse_arguments():
    """解析命令行参数"""
    if len(sys.argv) == 1:
        return None  # 无参数，仅列出清单
    
    arg = sys.argv[1]
    
    if arg.lower() == 'all':
        return 'all'
    
    # 检查是否是逗号分隔的数字
    if ',' in arg:
        try:
            indices = [int(x.strip()) for x in arg.split(',')]
            return indices
        except ValueError:
            print(f"错误: 无效的参数格式 '{arg}'")
            print("使用方式: python export_cursor_history.py [all|1|1,2,3]")
            exit(1)
    
    # 单个数字
    try:
        return [int(arg)]
    except ValueError:
        print(f"错误: 无效的参数 '{arg}'")
        print("使用方式: python export_cursor_history.py [all|1|1,2,3]")
        exit(1)


if __name__ == '__main__':
    print("="*80)
    print("Cursor 工作历史导出工具")
    print("="*80 + "\n")
    
    # 解析命令行参数
    action = parse_arguments()
    
    # 列出所有 Composer（无参数时保存清单）
    # 无参数：不在命令行显示，直接保存到txt，全部显示，过滤掉消息数为0的
    composers = list_all_composers(
        save_to_file=(action is None),
        max_display=None,  # 显示全部
        filter_empty=True,  # 过滤掉消息数为0的
        print_to_console=(action is not None)  # 无参数时不打印
    )
    
    if not composers:
        print("未找到任何有效的 Composer（可能都已被过滤）")
        exit(1)
    
    if action is None:
        # 无参数，只显示清单
        print("\n" + "="*80)
        print("使用方式:")
        print("="*80)
        print("  python export_cursor_history.py           # 生成会话清单")
        print("  python export_cursor_history.py all       # 导出全部")
        print("  python export_cursor_history.py 1         # 导出第1条")
        print("  python export_cursor_history.py 1,3,5     # 导出第1,3,5条")
        print("="*80)
        exit(0)
    
    # 确定要导出的 composers
    to_export = []
    
    if action == 'all':
        to_export = composers
        print(f"\n准备导出全部 {len(composers)} 个 Composer...\n")
    else:
        # 按索引导出
        for idx in action:
            if 1 <= idx <= len(composers):
                to_export.append(composers[idx - 1])
            else:
                print(f"警告: 索引 {idx} 超出范围 (1-{len(composers)})，已跳过")
        
        if not to_export:
            print("错误: 没有有效的索引")
            exit(1)
        
        print(f"\n准备导出 {len(to_export)} 个 Composer...\n")
    
    # 执行导出
    exported_files = []
    for i, composer in enumerate(to_export, 1):
        print(f"[{i}/{len(to_export)}] 导出: {composer['name']}")
        print(f"   ID: {composer['id']}")
        output_file = export_composer_history(composer['id'])
        if output_file:
            exported_files.append(output_file)
        print()
    
    # 总结
    print("="*80)
    print(f"导出完成! 共导出 {len(exported_files)} 个文件:")
    print("="*80)
    for f in exported_files:
        print(f"  - {f}")
    print()

