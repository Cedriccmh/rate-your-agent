# Scripts Index

> Centralized index of all reusable scripts and test utilities

---

## 📁 Directory Structure

```
rate-your-agent/
├── scripts/              # Reusable utility scripts
│   ├── export_cursor_history.py
│   └── analyze_patterns.py
└── tests/               # Test scripts
    ├── test_decision_extraction.py
    └── test_all_traces.py
```

---

## 🛠️ Utility Scripts (`scripts/`)

### 1. Export Cursor History (`export_cursor_history.py`) 🔥

**Purpose**: Export Cursor conversation history from SQLite database to JSON format

**Features**:
- ✅ Lists all available Cursor composer sessions
- ✅ Exports complete conversation trace (user messages, AI replies, tool calls)
- ✅ Extracts thinking blocks for decision analysis
- ✅ Filters empty conversations
- ✅ Batch export support
- ✅ Sorted by timestamp (newest first)

**Usage**:
```bash
# List all conversations and save to file
python scripts/export_cursor_history.py

# Export all conversations
python scripts/export_cursor_history.py all

# Export specific conversation by index
python scripts/export_cursor_history.py 1

# Export multiple conversations
python scripts/export_cursor_history.py 1,3,5
```

**Output**:
- `cursor_trace_<name>_<timestamp>.json` - Individual conversation traces
- `cursor_composers_list_<timestamp>.txt` - List of all conversations (when no args)

**Reusability**: ⭐⭐⭐⭐⭐ (High - essential for data extraction)

---

### 2. Pattern Analyzer (`analyze_patterns.py`)

**Purpose**: Analyze thinking blocks from trace files to discover decision patterns

**Features**:
- ✅ Batch analysis of multiple trace files
- ✅ Pattern frequency detection (intent verbs, action verbs, objects)
- ✅ Identifies missed patterns (false negatives)
- ✅ Detects false positive extractions
- ✅ Statistical analysis of extraction quality
- ✅ Generates detailed JSON report

**Usage**:
```bash
python scripts/analyze_patterns.py
```

**Output**:
- `pattern_analysis_results.json` - Detailed analysis report with:
  - Pattern frequency statistics
  - Missed pattern examples
  - False positive cases
  - Recommendations for improvement

**Reusability**: ⭐⭐⭐⭐ (High - useful for tuning and validation)

**When to Use**:
- After adding new decision patterns
- When accuracy seems low on specific domains
- To discover domain-specific patterns
- For performance optimization

---

### 3. Missed Decisions Analyzer (`analyze_missed_decisions.py`) 🆕

**Purpose**: Analyze未识别的thinking blocks，发现假阴性案例

**Features**:
- ✅ 扫描所有trace文件
- ✅ 识别未被提取的thinking blocks
- ✅ 输出详细分析报告
- ✅ 特征统计（意图词、行动词、完成状态等）

**Usage**:
```bash
python scripts/analyze_missed_decisions.py
```

**Output**:
- Console: 详细的未识别案例列表
- 每个案例包含：文件名、长度、内容、特征标签

**Reusability**: ⭐⭐⭐⭐⭐ (High - 用于持续优化)

---

### 4. Case Classifier (`classify_current_misses.py`) 🆕

**Purpose**: 将未识别案例分类为真阴性/假阴性

**Features**:
- ✅ 自动分类未识别案例
- ✅ 区分真阴性（正确未提取）和假阴性（应该提取但漏了）
- ✅ 生成JSON格式分类结果
- ✅ 提供优化建议

**Usage**:
```bash
python scripts/classify_current_misses.py
```

**Output**:
- Console: 分类统计和详情
- `missed_classification_v3.json` - 分类结果JSON

**Reusability**: ⭐⭐⭐⭐ (High - 优化必备)

---

### 5. Optimization Tester (`test_optimization.py`) 🆕

**Purpose**: 测试提取器优化效果

**Features**:
- ✅ 针对假阴性案例验证优化效果
- ✅ 对比优化前后的提取率
- ✅ 详细显示成功/失败案例
- ✅ 生成优化效果报告

**Usage**:
```bash
python scripts/test_optimization.py
```

**Output**:
- Console: 优化前后对比
- `optimization_test_results.json` - 详细测试结果

**Reusability**: ⭐⭐⭐⭐ (High - 验证改进)

---

### 6. Thought Field Tester (`test_thought_extraction.py`) 🆕

**Purpose**: 测试从tool_call.raw_args.thought提取决策

**Features**:
- ✅ 测试thought字段支持
- ✅ 统计thought vs thinking贡献
- ✅ 显示thought决策示例

**Usage**:
```bash
python scripts/test_thought_extraction.py
```

**Output**:
- Console: thought提取统计和示例

**Reusability**: ⭐⭐⭐ (Medium - 特定功能测试)

---

### 7. Complete Extractor Tester (`test_all_with_thought.py`) 🆕

**Purpose**: 完整测试thinking+thought双字段提取

**Features**:
- ✅ 批量测试所有trace文件
- ✅ 统计thought字段贡献
- ✅ 验证双字段支持正常

**Usage**:
```bash
python scripts/test_all_with_thought.py
```

**Output**:
- Console: 完整统计（thinking + thought）

**Reusability**: ⭐⭐⭐⭐ (High - 回归测试)

---

### 8. Trace Structure Inspector (`inspect_trace_structure.py`) 🆕

**Purpose**: 检查trace文件结构和字段

**Features**:
- ✅ 显示trace文件schema
- ✅ 查找特定字段
- ✅ 验证数据完整性

**Usage**:
```bash
python scripts/inspect_trace_structure.py
```

**Reusability**: ⭐⭐⭐ (Medium - 调试工具)

---

## 🧪 Test Scripts (`tests/`)

### 1. Unit Tests (`test_decision_extraction.py`)

**Purpose**: Core functionality testing with handcrafted test cases

**Features**:
- ✅ 9 comprehensive test cases covering:
  - Intent + action + object combinations
  - Chinese and English patterns
  - Penalty system validation
  - Edge cases and boundary conditions
- ✅ Validates extraction accuracy
- ✅ Tests confidence scoring
- ✅ Validates penalty application

**Usage**:
```bash
python tests/test_decision_extraction.py
```

**Output**:
- Console: Test pass/fail summary
- `test_output_decisions.json` - Detailed extraction results

**Expected Results**: 9/9 tests passing (100%)

---

### 2. Comprehensive Tests (`test_all_traces.py`)

**Purpose**: Production-level testing across all example trace files

**Features**:
- ✅ Tests on 69 real trace files (1,368 thinking blocks)
- ✅ Comprehensive statistics:
  - Extraction rate
  - Confidence distribution
  - Pattern coverage analysis
  - False positive/negative detection
- ✅ Performance benchmarking
- ✅ Detailed JSON report generation

**Usage**:
```bash
python tests/test_all_traces.py
```

**Output**:
- Console: Summary statistics
- `test_all_traces_report.json` - Comprehensive analysis report with:
  - Overall performance metrics
  - Per-file extraction statistics
  - Confidence distribution
  - Pattern effectiveness analysis
  - Sample extractions (high/low confidence)

**Expected Results**:
- Extraction rate: ~70%
- High confidence (≥0.7): ~85%
- Pattern coverage: >90% for intent/action

---

## 📊 Script Comparison

| Script | Type | Reusability | Frequency | Output |
|--------|------|-------------|-----------|--------|
| `export_cursor_history.py` | Utility | ⭐⭐⭐⭐⭐ | As needed | JSON traces |
| `analyze_patterns.py` | Utility | ⭐⭐⭐⭐ | After changes | JSON report |
| `analyze_missed_decisions.py` | Utility | ⭐⭐⭐⭐⭐ | Optimization | Console report |
| `classify_current_misses.py` | Utility | ⭐⭐⭐⭐ | Optimization | JSON classification |
| `test_optimization.py` | Test | ⭐⭐⭐⭐ | After changes | JSON results |
| `test_thought_extraction.py` | Test | ⭐⭐⭐ | Validation | Console stats |
| `test_all_with_thought.py` | Test | ⭐⭐⭐⭐ | Regression | Console stats |
| `inspect_trace_structure.py` | Utility | ⭐⭐⭐ | Debugging | Console output |
| `test_decision_extraction.py` | Test | ⭐⭐⭐⭐⭐ | Always | Test results |
| `test_all_traces.py` | Test | ⭐⭐⭐⭐ | Before release | Performance report |

---

## 🔄 Typical Workflow

### 1. **Data Collection** (Export traces)
```bash
python scripts/export_cursor_history.py all
```

### 2. **Testing** (Validate functionality)
```bash
python tests/test_decision_extraction.py
```

### 3. **Pattern Analysis** (Find improvements)
```bash
python scripts/analyze_patterns.py
```

### 4. **Comprehensive Validation** (Production readiness)
```bash
python tests/test_all_traces.py
```

---

## 🔧 Configuration

### Database Path
Both export and test scripts use:
```python
GLOBAL_DB = os.path.expandvars(r'%APPDATA%\Cursor\User\globalStorage\state.vscdb')
```

### Example Files Directory
```python
EXAMPLES_DIR = 'examples/'  # For analysis and testing
```

---

## 📝 Maintenance Guidelines

### When to Update Scripts

**Export Script** (`export_cursor_history.py`):
- When Cursor database schema changes
- When new fields need to be extracted
- When export format needs enhancement

**Pattern Analyzer** (`analyze_patterns.py`):
- When new pattern types are added to extractor
- When analysis metrics need expansion
- When output format needs changes

**Test Scripts**:
- When core functionality changes
- When new test cases are discovered
- When regression issues are found

### Script Index Updates

Update this index when:
- ✅ New reusable script is created
- ✅ Script functionality significantly changes
- ✅ Script is deprecated or removed
- ✅ Usage examples need clarification

---

## 🗑️ Removed/Archived Scripts

### Archived Scripts (`scripts/archive/`)

| Script | Reason | Date | Replacement | Location |
|--------|--------|------|-------------|----------|
| `classify_missed_decisions.py` | Superseded by better version | 2025-11-04 | `classify_current_misses.py` | `scripts/archive/` |

### Removed Scripts (Deleted)

| Script | Reason | Date | Replacement |
|--------|--------|------|-------------|
| `export_cursor_history_COMPLETE.py` | Duplicate/outdated | 2025-11-03 | `export_cursor_history.py` |
| `test_specific_case.py` | One-time test | 2025-11-03 | N/A |
| `test_colon_fix.py` | One-time test | 2025-11-03 | N/A |
| `test_final_case.py` | One-time test | 2025-11-03 | N/A |
| `diagnose_case.py` | One-time debug | 2025-11-03 | N/A |
| `debug_extraction.py` | One-time debug | 2025-11-03 | N/A |
| `test_sentence_split.py` | One-time test | 2025-11-03 | N/A |
| `analyze_remaining_misses.py` | One-time analysis | 2025-11-03 | `classify_current_misses.py` |

**Rationale**:
- **Archived**: Scripts that may have historical value but are superseded by better versions
- **Removed**: Temporary test and debug scripts that are no longer needed after optimization completion
- All retained scripts have high reusability and are suitable for continuous integration and regression testing

---

## 💡 Quick Reference

### Export Latest Conversations
```bash
python scripts/export_cursor_history.py 1,2,3
```

### Run All Tests
```bash
python tests/test_decision_extraction.py && python tests/test_all_traces.py
```

### Analyze Patterns After Changes
```bash
python scripts/analyze_patterns.py
```

### Check Extraction Quality
```bash
python tests/test_all_traces.py | grep -A 5 "Overall Performance"
```

---

## 📋 Script Management Policy

For detailed guidelines on script organization, naming conventions, and maintenance:
- See [DOCUMENTATION_POLICY.md](DOCUMENTATION_POLICY.md)

**Key Principles**:
- ✅ All reusable scripts must be documented in this index
- ✅ One-time scripts should be removed after use
- ✅ Deprecated scripts should be archived, not deleted
- ✅ Update this index immediately when adding/removing scripts
- ✅ Follow snake_case naming: `[action]_[object]_[modifier].py`

---

**Last Updated**: 2025-11-04
**Active Scripts**: 8 utilities + 4 tests = 12 total
**Archived Scripts**: 1
**Version**: V4.1
**Maintained by**: AI Assistant

