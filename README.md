# Rate Your Agent

> AI Decision Extraction & Analysis System for Cursor Traces

---

## 🎯 Project Overview

This project provides tools to extract and analyze AI decision-making patterns from Cursor IDE trace files. It uses a hybrid approach combining rule-based pattern matching with optional LLM validation to identify key decision points in AI reasoning.

**Key Features**:
- 🔥 **V4.1 Optimized**: >99% extraction rate, -84% false negatives
- ✅ **Dual Field Support**: Extracts from both `thinking` and `thought` fields (+89 additional decisions)
- ✅ **Config-Driven**: All patterns externalized to `decision_extractor_config.py`
- ✅ **Bilingual Support**: Chinese and English pattern recognition (40+ intent + 30+ action patterns)
- ✅ **Smart Splitting**: Handles Chinese punctuation (。！？：) correctly
- ✅ **Extensible**: Easy to add domain-specific patterns via config

---

## 🚀 Quick Start

```python
from decision_extractor import HybridDecisionExtractor

# Create extractor
extractor = HybridDecisionExtractor()

# Extract decision from AI thinking
thinking = """分析完成。

让我读取 config.py 文件。"""

result = extractor.extract(thinking, use_llm_validation=False)
print(f"Decision: {result.decision_text}")
print(f"Confidence: {result.confidence:.2f}")
```

---

## 📚 Documentation

All documentation is organized in the `docs/` folder:

### Start Here
- **[docs/INDEX.md](docs/INDEX.md)** - Documentation navigation and overview

### Core Documentation
- **[docs/DECISION_EXTRACTION_GUIDE.md](docs/DECISION_EXTRACTION_GUIDE.md)** - Complete user guide
- **[docs/QUICK_REFERENCE.md](docs/QUICK_REFERENCE.md)** - One-page quick reference
- **[docs/DECISION_EXTRACTION_RULES.md](docs/DECISION_EXTRACTION_RULES.md)** - Detailed extraction rules

### Development & Testing
- **[docs/TEST_RESULTS.md](docs/TEST_RESULTS.md)** - Test results and performance analysis
- **[docs/IMPROVEMENTS_LOG.md](docs/IMPROVEMENTS_LOG.md)** - Change history and improvements

---

## 🏗️ Project Structure

```
rate-your-agent/
├── decision_extractor.py          # Core extraction engine
├── scripts/                       # Reusable utility scripts
│   ├── export_cursor_history.py   # Export Cursor traces
│   └── analyze_patterns.py        # Pattern analysis tool
├── tests/                         # Test scripts
│   ├── test_decision_extraction.py # Unit tests
│   └── test_all_traces.py         # Comprehensive tests
├── docs/                          # Centralized documentation
│   ├── INDEX.md                   # Documentation index
│   ├── SCRIPTS_INDEX.md           # Scripts reference
│   ├── DECISION_EXTRACTION_GUIDE.md
│   ├── DECISION_EXTRACTION_RULES.md
│   ├── QUICK_REFERENCE.md
│   ├── TEST_RESULTS.md
│   └── IMPROVEMENTS_LOG.md
└── examples/                      # Sample trace files
```

---

## 🛠️ Core Components

### Decision Extractor (`decision_extractor.py`)
The main extraction engine that identifies decision points using:
- 7 pattern-based features (intent, action, objects, structure)
- Confidence penalty system for low-quality candidates
- Optional LLM validation for uncertain cases

### Utility Scripts (`scripts/`)
- `export_cursor_history.py` - Export Cursor conversation history to JSON
- `analyze_patterns.py` - Pattern frequency analysis tool

### Test Suite (`tests/`)
- `test_decision_extraction.py` - Unit tests for core functionality
- `test_all_traces.py` - Batch testing across multiple trace files

**See [docs/SCRIPTS_INDEX.md](docs/SCRIPTS_INDEX.md) for detailed script documentation**

---

## 📊 Performance Metrics

**Version 3.0 (2025-11-03)** - Enhanced with 39 new patterns:

- **Test Accuracy**: 100% (9/9 unit tests)
- **Production Extraction Rate**: 95.0% (1,299/1,368 blocks) - **+8.7%** ⬆️
- **High Confidence Rate**: 76.3% (≥0.7 confidence) - **+4.2%** ⬆️
- **Pattern Coverage**: 97.8% intent, 98.7% action verbs - **+6-7%** ⬆️
- **False Negatives**: 2.9% - **-5.1%** ⬇️
- **LLM Validation Need**: Only 5.5% low-confidence extractions

**See [docs/PERFORMANCE_COMPARISON.md](docs/PERFORMANCE_COMPARISON.md) for detailed analysis**

---

## 🔧 Usage Examples

### Basic Extraction
```python
extractor = HybridDecisionExtractor()
result = extractor.extract(thinking_text)
```

### With LLM Validation
```python
from anthropic import Anthropic

client = Anthropic(api_key="your-key")
extractor = HybridDecisionExtractor(llm_client=client)
result = extractor.extract(thinking_text, use_llm_validation=True)
```

### Batch Processing
```python
results = extractor.process_trace_file(
    'cursor_trace.json',
    use_llm=True,
    output_file='decisions.json'
)
```

---

## 📖 Learn More

For detailed usage instructions, pattern documentation, and tuning guides, see:

👉 **[docs/INDEX.md](docs/INDEX.md)** - Start here for complete documentation

---

## 🤝 Contributing

This is a research and analysis project. To contribute:
1. Review the documentation in `docs/`
2. Run the test suite: `python test_decision_extraction.py`
3. Add new patterns or improve existing ones in `decision_extractor.py`
4. Document changes in `docs/IMPROVEMENTS_LOG.md`

---

## 📝 License

See [LICENSE](LICENSE) file for details.

---

## 🔗 Related Projects

- [Cursor IDE](https://cursor.sh/) - AI-powered code editor
- [Anthropic Claude](https://anthropic.com/) - LLM for validation (optional)

---

**Version**: 2.0 (Penalty System)  
**Last Updated**: 2025-11-03  
**Status**: Production Ready ✅

