# Rate Your Agent - Documentation Index

> Centralized documentation for the AI Agent Rating System

**Last Updated**: 2025-11-04
**Version**: 4.1
**Maintained by**: AI Assistant

---

## 📚 Documentation Structure

### 📖 Core Documentation (`docs/core/`)

User-facing guides and references for the decision extraction system.

1. **[DECISION_EXTRACTION_GUIDE.md](core/DECISION_EXTRACTION_GUIDE.md)**
   - Complete user guide and system overview
   - Quick start examples and usage patterns
   - Performance metrics and best practices
   - **Start here** for comprehensive understanding

2. **[DECISION_EXTRACTION_RULES.md](core/DECISION_EXTRACTION_RULES.md)**
   - Detailed extraction rules and patterns
   - Pattern weights and confidence scoring
   - Penalty system explanation
   - Case studies and examples

3. **[QUICK_REFERENCE.md](core/QUICK_REFERENCE.md)**
   - One-page quick reference card
   - Essential patterns and commands
   - Code snippets for common tasks
   - **Use this** for quick lookups

---

### 🎨 Design Documentation (`docs/design/`)

System design, architecture, and technical specifications.

1. **[AGENT_SCORING_DESIGN.md](design/AGENT_SCORING_DESIGN.md)** 🔥
   - Agent scoring system design document
   - 6 evaluation dimensions with detailed rules
   - Hybrid scoring approach (programmatic + LLM)
   - Implementation plan and examples
   - **Read this** to understand agent rating system

2. **[PRDA_IMPLEMENTATION_SUMMARY.md](design/PRDA_IMPLEMENTATION_SUMMARY.md)** 🆕
   - PRDA (Perception-Reasoning-Decision-Action) framework implementation
   - Complete module overview (extractor, analyzer, visualizer)
   - Usage examples and workflows
   - **Essential** for understanding PRDA analysis

3. **[PRDA_CYCLE_MERGE_BUG_FIX.md](design/PRDA_CYCLE_MERGE_BUG_FIX.md)** 🆕
   - Bug fix report for PRDA cycle separation issue
   - Root cause analysis and solution
   - Verification results and test coverage
   - **Reference** for understanding cycle boundary detection

---

### 📊 Current Reports (`docs/reports/`)

Latest version metrics, test results, and performance data.

1. **[FINAL_V4.1_OPTIMIZATION_REPORT.md](reports/FINAL_V4.1_OPTIMIZATION_REPORT.md)** 🔥🔥 **[LATEST]**
   - **V4.1 Final** - False negatives: 49.3% → 8% (-84%)
   - Dual field support: thinking + thought (+89 decisions)
   - Config file refactoring for maintainability
   - User case fix: colon splitting + "让我再..." pattern
   - **Most important** optimization report

2. **[V4.1_OPTIMIZATION_SUMMARY.md](reports/V4.1_OPTIMIZATION_SUMMARY.md)**
   - V4.1 optimization summary
   - Key improvements and metrics
   - Quick reference for V4.1 changes

3. **[MISSED_DECISIONS_FINAL_ANALYSIS.md](reports/MISSED_DECISIONS_FINAL_ANALYSIS.md)**
   - Final analysis of missed decision cases
   - Classification of true/false negatives
   - Recommendations for future improvements

4. **[TEST_RESULTS.md](reports/TEST_RESULTS.md)**
   - Comprehensive test results across 69 trace files
   - Performance analysis and metrics
   - Penalty system implementation summary
   - Identified limitations and recommendations

5. **[PERFORMANCE_COMPARISON.md](reports/PERFORMANCE_COMPARISON.md)**
   - Version 3.0 detailed performance analysis
   - Before/after metrics comparison
   - Pattern coverage improvements
   - Extraction source distribution analysis

6. **[IMPROVEMENTS_LOG.md](reports/IMPROVEMENTS_LOG.md)**
   - Change history and improvements
   - Pattern enhancements over time
   - Performance comparisons (before/after)
   - Future recommendations

7. **[UPGRADE_SUMMARY.md](reports/UPGRADE_SUMMARY.md)**
   - Version 3.0 upgrade summary
   - Complete list of 39 new patterns added
   - Performance improvement highlights
   - Quality assurance and validation

---

### 📦 Archived Documentation (`docs/archive/`)

Historical documents for reference. Not actively maintained.

#### Optimization Reports (`docs/archive/optimization/`)
- `FINAL_OPTIMIZATION_REPORT.md` - Pre-V4.1 final report
- `OPTIMIZATION_RESULTS.md` - Early optimization results
- `OPTIMIZATION_V3_REPORT.md` - V3 optimization report
- `OPTIMIZATION_V4_REPORT.md` - V4 optimization report
- `OPTIMIZATION_V4_PLAN.md` - V4 optimization plan
- `OPTIMIZATION_COMPARISON_V2.md` - V2 comparison
- `EXTRACTOR_OPTIMIZATION_PLAN.md` - Original optimization plan

#### Analysis Reports (`docs/archive/analysis/`)
- `MISSED_DECISIONS_ANALYSIS.md` - Early missed decisions analysis
- `PENALTY_SYSTEM_IMPROVEMENTS.md` - Penalty system improvements

---

### 🛠️ Scripts & Tools

**[SCRIPTS_INDEX.md](SCRIPTS_INDEX.md)**
- Utility scripts reference (`scripts/`)
- Test scripts reference (`tests/`)
- Usage examples and workflows
- Script maintenance guidelines
- **Essential** for understanding available tools

**[DOCUMENTATION_POLICY.md](DOCUMENTATION_POLICY.md)** 🆕
- Documentation and script management standards
- Naming conventions and organization rules
- Maintenance guidelines and best practices
- **Read this** before adding new documentation

---

## 🚀 Quick Navigation

### 🆕 For New Users
1. Read [QUICK_REFERENCE.md](core/QUICK_REFERENCE.md) for a 1-minute overview
2. Review [DECISION_EXTRACTION_GUIDE.md](core/DECISION_EXTRACTION_GUIDE.md) for complete setup
3. Check [SCRIPTS_INDEX.md](SCRIPTS_INDEX.md) for available tools

### 👨‍💻 For Developers
1. Study [DECISION_EXTRACTION_RULES.md](core/DECISION_EXTRACTION_RULES.md) for implementation details
2. Read [AGENT_SCORING_DESIGN.md](design/AGENT_SCORING_DESIGN.md) for scoring system design
3. Review [PRDA_IMPLEMENTATION_SUMMARY.md](design/PRDA_IMPLEMENTATION_SUMMARY.md) for PRDA framework
4. Check [TEST_RESULTS.md](reports/TEST_RESULTS.md) for performance baselines
5. Review [IMPROVEMENTS_LOG.md](reports/IMPROVEMENTS_LOG.md) for change history
6. See [SCRIPTS_INDEX.md](SCRIPTS_INDEX.md) for utility and test scripts
7. Read [DOCUMENTATION_POLICY.md](DOCUMENTATION_POLICY.md) before adding docs

### 🔧 For Troubleshooting
1. Check [QUICK_REFERENCE.md](core/QUICK_REFERENCE.md) for common issues
2. Review examples in [DECISION_EXTRACTION_RULES.md](core/DECISION_EXTRACTION_RULES.md)
3. Compare with test cases in [TEST_RESULTS.md](reports/TEST_RESULTS.md)
4. Check [PRDA_CYCLE_MERGE_BUG_FIX.md](design/PRDA_CYCLE_MERGE_BUG_FIX.md) for known issues

### 📈 For Performance Analysis
1. Start with [FINAL_V4.1_OPTIMIZATION_REPORT.md](reports/FINAL_V4.1_OPTIMIZATION_REPORT.md) (latest)
2. Review [PERFORMANCE_COMPARISON.md](reports/PERFORMANCE_COMPARISON.md) for metrics
3. Check [MISSED_DECISIONS_FINAL_ANALYSIS.md](reports/MISSED_DECISIONS_FINAL_ANALYSIS.md) for edge cases
4. See archived reports in `docs/archive/optimization/` for historical context

---

## 📊 Project Modules

### Decision Extraction System
**Core Files**:
- `decision_extractor.py` - Main extraction engine
- `decision_extractor_config.py` - Configuration and patterns

**Key Scripts**:
- `scripts/export_cursor_history.py` - Export Cursor conversation traces
- `scripts/analyze_patterns.py` - Pattern analysis and discovery
- `scripts/analyze_missed_decisions.py` - False negative analysis

**Tests**:
- `tests/test_decision_extraction.py` - Unit tests
- `tests/test_all_traces.py` - Comprehensive integration tests

### PRDA Analysis System 🆕
**Core Files**:
- `prda_extractor.py` - PRDA segmentation and cycle extraction
- `prda_analyzer.py` - Key insights and error analysis
- `prda_visualizer.py` - HTML report generation

**Demo**:
- `demo_prda_full_pipeline.py` - Complete PRDA analysis workflow

**Tests**:
- `tests/test_prda_cycle_separation.py` - Cycle boundary tests

### Agent Scoring System 🚧
**Core Files**:
- `agent_scorer.py` - Main scoring engine (in development)
- `agent_scorer_config.py` - Scoring configuration

**Tests**:
- `tests/test_agent_scoring.py` - Scoring tests (in development)

---

## 🔄 Documentation Maintenance

**Last Updated**: 2025-11-04
**Version**: 4.1
**Maintained by**: AI Assistant

### Update Guidelines
- Follow [DOCUMENTATION_POLICY.md](DOCUMENTATION_POLICY.md) for all changes
- Keep all docs in appropriate `docs/` subdirectories
- Update this INDEX immediately when adding/moving documentation
- Archive old versions rather than deleting them
- Consolidate overlapping content rather than creating new files
- Focus on practical, actionable content
- Use consistent naming conventions (see policy)

### Quick Compliance Check
Before committing documentation changes:
- [ ] All docs are in appropriate subdirectories
- [ ] INDEX.md is updated
- [ ] SCRIPTS_INDEX.md is updated (if scripts changed)
- [ ] Naming conventions are followed
- [ ] Links are updated and working
- [ ] Archived files are properly documented

