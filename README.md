# Cursor Trace Exporter

从 Cursor IDE 的本地数据库导出完整的对话历史，包括 Agent 回复和工具调用详情。

## 📁 项目结构

```
cursor-trace-exporter/
├── export_cursor_history.py              # 简化版导出脚本（推荐）
├── export_cursor_history_COMPLETE.py     # 完整版导出脚本（所有84个字段）
├── README.md                              # 本文件
├── docs/                                  # 文档目录
│   ├── cursor_history_storage_location.md          # 技术文档
│   ├── CURSOR_HISTORY_ANALYSIS_SUMMARY.md          # 项目总结
│   ├── README_CURSOR_ANALYSIS.md                   # 使用指南
│   └── PARSING_RECOMMENDATIONS.md                  # JSON解析建议
└── examples/                              # 示例导出
    └── example_clangd_config_session.json          # 示例会话
```

## 🚀 快速开始

### 1. 查看所有可用会话（不导出）
```bash
python export_cursor_history.py
```

**特性：**
- 静默模式，不在命令行显示详细内容
- 自动保存为 `cursor_composers_list_YYYYMMDD_HHMMSS.txt` 文件
- 显示全部会话（不限制数量）
- 自动过滤掉消息数为 0 的空会话
- **按时间倒序排列**（最新的会话在最前面）
- **索引直接对应**（清单中的编号可直接用于导出命令）
- 只在命令行显示 `[OK]` 提示和使用说明

### 2. 导出会话

**导出全部会话：**
```bash
python export_cursor_history.py all
```

**导出指定索引的会话：**
```bash
python export_cursor_history.py 1        # 导出第1个会话
python export_cursor_history.py 1,3,5    # 导出第1、3、5个会话
```

### 3. 使用完整版（包含所有84个字段）
```bash
python export_cursor_history_COMPLETE.py
```

## 📊 导出内容

### 导出文件类型

- **会话清单**: `cursor_composers_list_YYYYMMDD_HHMMSS.txt` - 可用会话列表
- **会话详情**: `cursor_trace_<name>_YYYYMMDD_HHMMSS.json` - 完整对话记录（使用会话名称，更易识别）

### 导出字段

**简化版（推荐）：**
- **基础字段**: index, type, text, created_at
- **思考过程**: thinking, thinking_duration_ms
- **工具调用**: tool_call.name, status, raw_args, result, error

**完整版：**
包含所有 84 个数据库字段（详见文档）。

## 💻 使用示例

```bash
# 步骤1: 查看所有会话（静默模式）
python export_cursor_history.py

# 输出示例（简洁）:
# ================================================================================
# Cursor 工作历史导出工具
# ================================================================================
#
# [OK] 清单已保存到: cursor_composers_list_20251029_201149.txt
#
# ================================================================================
# 使用方式:
# ================================================================================
#   python export_cursor_history.py           # 生成会话清单
#   python export_cursor_history.py all       # 导出全部
#   python export_cursor_history.py 1         # 导出第1条
#   python export_cursor_history.py 1,3,5     # 导出第1,3,5条
# ================================================================================

# 查看生成的清单文件（按时间倒序，最新的在前）:
# 找到 124 个 Composer (已过滤消息数为0的):
# 1. 修改脚本输出和创建.gitignore
#    ID: 87d66095-9b45-4f31-acc0-c17235fdea5b
#    消息数: 96
#    时间: 2025-10-29 19:54:34.952000
#
# 2. 确定cursor历史记录存放位置
#    ID: 39f7b1c4-6bfb-4d3b-af7c-f22f69b3e073
#    消息数: 561
#    时间: 2025-10-29 15:19:48.392000
# ...
# 统计: 总共 124 个 Composer, 成功解析 58 个, 过滤掉 47 个空会话

# 步骤2: 导出感兴趣的会话
python export_cursor_history.py 1        # 导出第1个
python export_cursor_history.py 1,5,8    # 导出多个
python export_cursor_history.py all      # 导出全部

# 输出示例（详细模式）:
# [1/3] 导出: Cursor Trace Exporter Enhancement
#    ID: abc123...
#
# [OK] 导出完成: cursor_trace_Cursor_Trace_Exporter_Enhancement_20251029_103020.json
#    文件大小: 245.3 KB
#
# [统计]
#    用户消息: 15
#    Agent回复: 27
#    工具调用: 58
```

## 🔑 核心特性

✅ 完整的对话历史（用户消息 + Agent 回复）  
✅ 工具调用详情（参数、结果、错误）  
✅ 思考过程（如果开启了 thinking 模式）  
✅ 递归解析嵌套 JSON（自动展开所有层级）  
✅ 无多重转义符  
✅ 静默模式导出清单（不打印冗余信息）  
✅ 自动过滤空会话（消息数为 0）  
✅ **时间倒序排列**（最新会话在最前，方便查看最近的trace）  
✅ **索引直接对应**（清单编号与导出参数完全一致）  
✅ **可读文件名**（使用会话名称而非ID，一目了然）  
✅ 命令行参数支持（all/单个/多个）  

## 📚 文档

- [技术文档](docs/cursor_history_storage_location.md) - 数据库结构、字段说明
- [项目总结](docs/CURSOR_HISTORY_ANALYSIS_SUMMARY.md) - 完整分析过程
- [使用指南](docs/README_CURSOR_ANALYSIS.md) - 详细使用说明
- [解析建议](docs/PARSING_RECOMMENDATIONS.md) - JSON 解析优化

## 💡 使用场景

- 📖 学习 AI 对话历史
- 📊 分析工具使用模式
- 💾 备份重要对话
- 🔍 研究 Agent 行为

## ⚠️ 注意事项

1. 导出的数据可能包含敏感信息，请妥善保管
2. 导出时请确保 Cursor 未在运行
3. 数据库路径：`%APPDATA%\Cursor\User\globalStorage\state.vscdb`

## 📄 许可

MIT License - 详见 [LICENSE](LICENSE) 文件

---

**创建时间**: 2025-10-29  
**数据库版本**: Cursor state.vscdb  
**字段数**: 84 个（完整版）/ 11 个（简化版）

