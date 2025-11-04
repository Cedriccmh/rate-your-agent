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

All documentation is organized in the `docs/` folder with clear categorization:

### 📖 Start Here
- **[docs/INDEX.md](docs/INDEX.md)** - Master documentation index and navigation
- **[docs/DOCUMENTATION_POLICY.md](docs/DOCUMENTATION_POLICY.md)** - Documentation standards and guidelines

### 📘 Core Documentation (`docs/core/`)
- **[DECISION_EXTRACTION_GUIDE.md](docs/core/DECISION_EXTRACTION_GUIDE.md)** - Complete user guide
- **[QUICK_REFERENCE.md](docs/core/QUICK_REFERENCE.md)** - One-page quick reference
- **[DECISION_EXTRACTION_RULES.md](docs/core/DECISION_EXTRACTION_RULES.md)** - Detailed extraction rules

### 🎨 Design Documentation (`docs/design/`)
- **[AGENT_SCORING_DESIGN.md](docs/design/AGENT_SCORING_DESIGN.md)** - Agent scoring system design
- **[PRDA_IMPLEMENTATION_SUMMARY.md](docs/design/PRDA_IMPLEMENTATION_SUMMARY.md)** - PRDA framework implementation

### 📊 Current Reports (`docs/reports/`)
- **[FINAL_V4.1_OPTIMIZATION_REPORT.md](docs/reports/FINAL_V4.1_OPTIMIZATION_REPORT.md)** - Latest optimization report
- **[TEST_RESULTS.md](docs/reports/TEST_RESULTS.md)** - Test results and performance analysis
- **[IMPROVEMENTS_LOG.md](docs/reports/IMPROVEMENTS_LOG.md)** - Change history and improvements

### 🛠️ Scripts & Tools
- **[docs/SCRIPTS_INDEX.md](docs/SCRIPTS_INDEX.md)** - Complete scripts reference and usage guide

---

## 🏗️ Project Structure

```
rate-your-agent/
├── decision_extractor.py          # Core extraction engine
├── decision_extractor_config.py   # Extraction patterns and config
├── prda_extractor.py              # PRDA segmentation engine
├── prda_analyzer.py               # PRDA analysis and insights
├── prda_visualizer.py             # PRDA HTML report generator
├── agent_scorer.py                # Agent scoring system
├── agent_scorer_config.py         # Scoring configuration
├── scripts/                       # Reusable utility scripts
│   ├── export_cursor_history.py   # Export Cursor traces
│   ├── analyze_patterns.py        # Pattern analysis tool
│   ├── analyze_missed_decisions.py # False negative analysis
│   └── archive/                   # Deprecated scripts
├── tests/                         # Test scripts
│   ├── test_decision_extraction.py # Unit tests
│   ├── test_all_traces.py         # Comprehensive tests
│   ├── test_prda_cycle_separation.py # PRDA cycle tests
│   └── test_agent_scoring.py      # Scoring tests
├── docs/                          # Centralized documentation
│   ├── INDEX.md                   # Master documentation index
│   ├── SCRIPTS_INDEX.md           # Scripts reference
│   ├── DOCUMENTATION_POLICY.md    # Documentation standards
│   ├── core/                      # Core user guides
│   │   ├── DECISION_EXTRACTION_GUIDE.md
│   │   ├── DECISION_EXTRACTION_RULES.md
│   │   └── QUICK_REFERENCE.md
│   ├── design/                    # Design documents
│   │   ├── AGENT_SCORING_DESIGN.md
│   │   ├── PRDA_IMPLEMENTATION_SUMMARY.md
│   │   └── PRDA_CYCLE_MERGE_BUG_FIX.md
│   ├── reports/                   # Current version reports
│   │   ├── FINAL_V4.1_OPTIMIZATION_REPORT.md
│   │   ├── TEST_RESULTS.md
│   │   └── IMPROVEMENTS_LOG.md
│   └── archive/                   # Historical documents
│       ├── optimization/          # Old optimization reports
│       └── analysis/              # Old analysis reports
└── examples/                      # Sample trace files (69 files)
```

---

## 🛠️ Core Components

### Decision Extractor (`decision_extractor.py`)
The main extraction engine that identifies decision points using:
- 7 pattern-based features (intent, action, objects, structure)
- Confidence penalty system for low-quality candidates
- Optional LLM validation for uncertain cases

### Agent Scorer (`agent_scorer.py`) 🆕
Quantitative scoring system for AI agent performance:
- **5 evaluation dimensions**: Decision Quality (30%), Execution Efficiency (25%), Problem Understanding (20%), Code Quality (15%), Task Completion (10%)
- **Hybrid approach**: Fast programmatic rules + optional LLM calibration
- **Grade system**: S/A/B/C/D grades (90+/80+/70+/60+/0+)
- **Batch processing**: Score multiple traces and generate comparative reports

### Utility Scripts (`scripts/`)
- `export_cursor_history.py` - Export Cursor conversation history to JSON
- `analyze_patterns.py` - Pattern frequency analysis tool

### Test Suite (`tests/`)
- `test_decision_extraction.py` - Unit tests for core functionality
- `test_all_traces.py` - Batch testing across multiple trace files
- `test_agent_scoring.py` - Agent scoring system tests 🆕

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

**See [docs/reports/PERFORMANCE_COMPARISON.md](docs/reports/PERFORMANCE_COMPARISON.md) for detailed analysis**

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

### Agent Scoring 🆕
```python
from agent_scorer import HybridScorer

# Score a single trace
scorer = HybridScorer()
score = scorer.score_trace_file('cursor_trace.json')

print(f"Total Score: {score.total_score:.1f}/100")
print(f"Grade: {score.grade}")

# Batch scoring
trace_files = ['trace1.json', 'trace2.json', 'trace3.json']
report = scorer.batch_score(trace_files)
print(f"Average Score: {report['summary']['average_score']:.1f}")
```

---

## 📖 Learn More

For detailed usage instructions, pattern documentation, and tuning guides, see:

👉 **[docs/INDEX.md](docs/INDEX.md)** - Start here for complete documentation

---

## 🤝 Contributing

This is a research and analysis project. To contribute:
1. Review [docs/DOCUMENTATION_POLICY.md](docs/DOCUMENTATION_POLICY.md) for standards
2. Review the documentation in `docs/` (start with [docs/INDEX.md](docs/INDEX.md))
3. Run the test suite: `python tests/test_decision_extraction.py`
4. Add new patterns or improve existing ones in `decision_extractor_config.py`
5. Document changes in [docs/reports/IMPROVEMENTS_LOG.md](docs/reports/IMPROVEMENTS_LOG.md)
6. Update relevant documentation and index files

---

## 📝 License

See [LICENSE](LICENSE) file for details.

---

## 🔗 Related Projects

- [Cursor IDE](https://cursor.sh/) - AI-powered code editor
- [Anthropic Claude](https://anthropic.com/) - LLM for validation (optional)

---

**Version**: 4.1 (PRDA + Scoring System)
**Last Updated**: 2025-11-04
**Status**: Production Ready ✅

---

## 📋 Recent Updates

**2025-11-04**:
- ✅ Reorganized documentation structure (see [DOCUMENTATION_CLEANUP_REPORT.md](DOCUMENTATION_CLEANUP_REPORT.md))
- ✅ Created formal [Documentation Policy](docs/DOCUMENTATION_POLICY.md)
- ✅ Implemented PRDA (Perception-Reasoning-Decision-Action) analysis framework
- ✅ Fixed PRDA cycle merge bug (+171% cycle accuracy)
- ✅ Added comprehensive test coverage for PRDA cycle separation

**2025-11-03**:
- ✅ V4.1 optimization: -84% false negatives (49.3% → 8%)
- ✅ Dual field support: thinking + thought (+89 decisions)
- ✅ Config file refactoring for better maintainability

