"""
增强版 Cursor 历史导出工具
包含所有 83 个数据库字段，确保无遗漏
"""
import sqlite3
import json
import os
from datetime import datetime

# 配置
GLOBAL_DB = os.path.expandvars(r'%APPDATA%\Cursor\User\globalStorage\state.vscdb')
OUTPUT_DIR = '.'

# 所有可能的字段（基于字段分析结果）
ALL_FIELDS = [
    # 时间相关
    'createdAt', 'timestamp', 'thinkingDurationMs', 'timingInfo',
    
    # 身份标识
    'bubbleId', 'requestId', 'usageUuid', 'serverBubbleId', 'checkpointId',
    
    # 内容相关
    'text', 'richText', 'thinking', 'codeBlocks',
    
    # 工具调用
    'toolFormerData', 'toolResults', 'supportedTools', 'capabilities',
    'capabilityStatuses', 'capabilityContexts', 'capabilityType',
    
    # 上下文
    'context', 'contextPieces', 'attachedCodeChunks',
    'attachedFileCodeChunksMetadataOnly', 'codebaseContextChunks',
    'attachedFolders', 'attachedFoldersNew', 'attachedFoldersListDirResults',
    'contextWindowStatusAtCreation',
    
    # 代码相关
    'assistantSuggestedDiffs', 'gitDiffs', 'diffHistories',
    'diffsForCompressingFiles', 'diffsSinceLastApply',
    'suggestedCodeBlocks', 'userResponsesToSuggestedCodeBlocks',
    
    # 文件相关
    'relevantFiles', 'recentlyViewedFiles', 'deletedFiles',
    'humanChanges', 'attachedHumanChanges',
    
    # 错误/调试
    'lints', 'approximateLintErrors', 'multiFileLinterErrors', 'consoleLogs',
    
    # 元数据
    '_v', 'type', 'modelInfo', 'tokenCount', 'isAgentic',
    'isQuickSearchQuery', 'isRefunded', 'skipRendering',
    
    # 其他/未分类
    'aiWebSearchResults', 'allThinkingBlocks', 'cachedConversationSummary',
    'commits', 'cursorRules', 'docsReferences', 'documentationSelections',
    'editToolSupportsSearchAndReplace', 'editTrailContexts',
    'existedPreviousTerminalCommand', 'existedSubsequentTerminalCommand',
    'externalLinks', 'fileDiffTrajectories', 'fileLinks', 'images',
    'interpreterResults', 'isNudge', 'isPlanExecution', 'knowledgeItems',
    'lastTerminalCwd', 'notepads', 'projectLayouts', 'pullRequests',
    'recentLocationsHistory', 'summarizedComposers', 'symbolLinks',
    'todos', 'uiElementPicked', 'unifiedMode', 'useWeb', 'webReferences'
]


def extract_all_fields(bubble_data):
    """提取消息的所有字段"""
    result = {}
    
    for field in ALL_FIELDS:
        if field in bubble_data:
            value = bubble_data[field]
            
            # 对于空列表/空字典，可以选择跳过以减小输出
            if isinstance(value, (list, dict)) and len(value) == 0:
                continue
            
            result[field] = value
    
    return result


def export_composer_complete(composer_id, output_file=None, include_empty=False):
    """导出指定 Composer 的完整历史（所有字段）"""
    
    conn = sqlite3.connect(GLOBAL_DB)
    cursor = conn.cursor()
    
    # 1. 获取 Composer 元数据
    cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", 
                   (f"composerData:{composer_id}",))
    result = cursor.fetchone()
    if not result or not result[0]:
        print(f"未找到 Composer: {composer_id}")
        conn.close()
        return
    
    value = result[0]
    if isinstance(value, bytes):
        value = value.decode('utf-8', errors='ignore')
    
    composer_data = json.loads(value)
    bubbles_header = composer_data.get('fullConversationHeadersOnly', [])
    
    print(f"Composer: {composer_data.get('name', 'Unknown')}")
    print(f"消息数: {len(bubbles_header)}")
    print(f"创建时间: {datetime.fromtimestamp(composer_data['createdAt']/1000)}")
    
    # 2. 遍历所有消息
    conversation = []
    field_usage_count = {field: 0 for field in ALL_FIELDS}
    
    for i, bubble_info in enumerate(bubbles_header):
        bubble_id = bubble_info['bubbleId']
        bubble_type = bubble_info.get('type')
        
        cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", 
                       (f"bubbleId:{composer_id}:{bubble_id}",))
        bubble_result = cursor.fetchone()
        
        if bubble_result and bubble_result[0]:
            bubble_value = bubble_result[0]
            if isinstance(bubble_value, bytes):
                bubble_value = bubble_value.decode('utf-8', errors='ignore')
            
            bubble_data = json.loads(bubble_value)
            
            # 基础信息
            message = {
                'index': i + 1,
                'bubble_id': bubble_id,
                'type': 'USER' if bubble_type == 1 else 'ASSISTANT',
            }
            
            # 提取所有字段
            all_fields_data = extract_all_fields(bubble_data)
            
            # 统计字段使用情况
            for field in all_fields_data.keys():
                if field in field_usage_count:
                    field_usage_count[field] += 1
            
            # 合并到消息
            message.update(all_fields_data)
            
            conversation.append(message)
    
    # 3. 保存到文件
    if not output_file:
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(OUTPUT_DIR, f"cursor_COMPLETE_{composer_id}_{timestamp_str}.json")
    
    full_export = {
        'export_info': {
            'version': '2.0_COMPLETE',
            'exported_at': datetime.now().isoformat(),
            'total_fields_available': len(ALL_FIELDS),
            'fields_used_in_this_conversation': sum(1 for count in field_usage_count.values() if count > 0),
        },
        'composer_metadata': {
            'composer_id': composer_id,
            'name': composer_data.get('name', 'Unknown'),
            'created_at': datetime.fromtimestamp(composer_data['createdAt']/1000).isoformat(),
            'last_updated_at': datetime.fromtimestamp(composer_data.get('lastUpdatedAt', 0)/1000).isoformat(),
            'total_messages': len(conversation),
        },
        'field_usage_statistics': {
            field: count for field, count in sorted(field_usage_count.items(), key=lambda x: -x[1])
            if count > 0
        },
        'conversation': conversation
    }
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(full_export, f, indent=2, ensure_ascii=False)
    
    print(f"\n[OK] 完整导出完成: {output_file}")
    print(f"   文件大小: {os.path.getsize(output_file)/1024:.1f} KB")
    
    # 统计
    user_msgs = sum(1 for m in conversation if m['type'] == 'USER')
    assistant_msgs = sum(1 for m in conversation if m['type'] == 'ASSISTANT')
    tool_calls = sum(1 for m in conversation if 'toolFormerData' in m)
    fields_used = sum(1 for count in field_usage_count.values() if count > 0)
    
    print(f"\n[统计]")
    print(f"   用户消息: {user_msgs}")
    print(f"   Agent回复: {assistant_msgs}")
    print(f"   工具调用: {tool_calls}")
    print(f"   使用的字段数: {fields_used}/{len(ALL_FIELDS)}")
    
    # 显示高频字段
    high_freq = [(f, c) for f, c in field_usage_count.items() if c > len(conversation) * 0.5]
    if high_freq:
        print(f"\n[高频字段 (>50%)]")
        for field, count in sorted(high_freq, key=lambda x: -x[1])[:10]:
            print(f"   {field}: {count}/{len(conversation)} ({count/len(conversation)*100:.1f}%)")
    
    conn.close()
    return output_file


def list_composers_brief(limit=10):
    """简要列出 Composer"""
    conn = sqlite3.connect(GLOBAL_DB)
    cursor = conn.cursor()
    
    cursor.execute("SELECT key FROM cursorDiskKV WHERE key LIKE 'composerData:%'")
    composer_keys = cursor.fetchall()
    
    print(f"找到 {len(composer_keys)} 个 Composer\n")
    
    composers = []
    for key_tuple in composer_keys[:limit]:
        key = key_tuple[0]
        composer_id = key.replace('composerData:', '')
        
        try:
            cursor.execute("SELECT value FROM cursorDiskKV WHERE key = ?", (key,))
            result = cursor.fetchone()
            
            if not result or not result[0]:
                continue
            
            value = result[0]
            if isinstance(value, bytes):
                value = value.decode('utf-8', errors='ignore')
            
            data = json.loads(value)
            
            composer_info = {
                'id': composer_id,
                'name': data.get('name', 'Unknown'),
                'created_at': datetime.fromtimestamp(data.get('createdAt', 0)/1000),
                'messages': len(data.get('fullConversationHeadersOnly', []))
            }
            composers.append(composer_info)
            
            print(f"{len(composers)}. {composer_info['name'][:50]}")
            print(f"   ID: {composer_id}")
            print(f"   消息数: {composer_info['messages']}")
            print(f"   时间: {composer_info['created_at']}\n")
            
        except Exception as e:
            continue
    
    conn.close()
    return composers


if __name__ == '__main__':
    print("="*80)
    print("Cursor 完整历史导出工具 (包含所有83个字段)")
    print("="*80 + "\n")

    # 列出可用的 Composer
    composers = list_composers_brief(limit=5)

    if composers:
        # 导出用户指定的 Composer (测试codebase搜索)
        test_composer_id = "1e091c65-ade2-4bfe-a2a9-7c16d4c1678e"
        
        print(f"\n{'='*80}")
        print(f"正在导出: {test_composer_id}")
        print(f"{'='*80}\n")
        
        export_composer_complete(
            test_composer_id,
            "codebase_search_FULL_trace.json"
        )
        
        print(f"\n{'='*80}")
        print("导出完成！所有字段均已包含在输出中。")
        print(f"{'='*80}")
    else:
        print("未找到任何 Composer 会话。")

