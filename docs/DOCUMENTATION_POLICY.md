# Documentation & Script Management Policy

> Organizational standards for maintaining documentation and scripts in the rate-your-agent project

**Version**: 1.0  
**Last Updated**: 2025-11-04  
**Status**: Active

---

## 📋 Purpose

This policy establishes standards for organizing, maintaining, and archiving documentation and scripts to ensure:
- **Clarity**: Easy to find relevant information
- **Maintainability**: Clear structure for updates
- **Historical Tracking**: Preserved history without clutter
- **Consistency**: Uniform naming and organization

---

## 📁 Documentation Structure

### Directory Organization

```
docs/
├── INDEX.md                    # Master documentation index
├── SCRIPTS_INDEX.md            # Scripts catalog and usage guide
├── DOCUMENTATION_POLICY.md     # This file
├── core/                       # Core user-facing documentation
│   ├── DECISION_EXTRACTION_GUIDE.md
│   ├── DECISION_EXTRACTION_RULES.md
│   └── QUICK_REFERENCE.md
├── design/                     # Design documents and specifications
│   ├── AGENT_SCORING_DESIGN.md
│   ├── PRDA_IMPLEMENTATION_SUMMARY.md
│   └── PRDA_CYCLE_MERGE_BUG_FIX.md
├── reports/                    # Current version reports and metrics
│   ├── FINAL_V4.1_OPTIMIZATION_REPORT.md
│   ├── V4.1_OPTIMIZATION_SUMMARY.md
│   ├── MISSED_DECISIONS_FINAL_ANALYSIS.md
│   ├── TEST_RESULTS.md
│   ├── PERFORMANCE_COMPARISON.md
│   ├── IMPROVEMENTS_LOG.md
│   └── UPGRADE_SUMMARY.md
└── archive/                    # Historical documents
    ├── optimization/           # Old optimization reports
    └── analysis/               # Old analysis reports
```

### Document Categories

| Category | Location | Purpose | Examples |
|----------|----------|---------|----------|
| **Core Guides** | `docs/core/` | User-facing documentation | GUIDE, RULES, QUICK_REFERENCE |
| **Design Docs** | `docs/design/` | System design and architecture | Design specs, bug fix reports |
| **Current Reports** | `docs/reports/` | Latest version metrics | Test results, performance data |
| **Archives** | `docs/archive/` | Historical records | Old optimization reports |

---

## 📝 Naming Conventions

### Documentation Files

**Format**: `[TYPE]_[DESCRIPTION]_[VERSION].md`

**Examples**:
- `DECISION_EXTRACTION_GUIDE.md` - Core guide (no version needed)
- `FINAL_V4.1_OPTIMIZATION_REPORT.md` - Versioned report
- `PRDA_IMPLEMENTATION_SUMMARY.md` - Implementation summary

**Rules**:
- Use `UPPERCASE_WITH_UNDERSCORES` for documentation
- Include version suffix for versioned reports (e.g., `V4.1`, `V3`)
- Use descriptive names that indicate content
- Prefix with category when helpful (e.g., `OPTIMIZATION_`, `TEST_`)

### Script Files

**Format**: `[action]_[object]_[modifier].py`

**Examples**:
- `export_cursor_history.py` - Action + object
- `analyze_missed_decisions.py` - Action + object + modifier
- `test_all_with_thought.py` - Action + scope + modifier

**Rules**:
- Use `lowercase_with_underscores` (snake_case)
- Start with action verb (export, analyze, test, classify)
- Be specific about what the script does
- Avoid generic names like `script.py` or `util.py`

---

## 🔄 Maintenance Guidelines

### When to Archive

Archive documents when:
- ✅ A new version supersedes the old one
- ✅ The document is no longer relevant to current work
- ✅ The document is historical reference only
- ✅ The document has been consolidated into another

**Do NOT archive**:
- ❌ Documents still referenced in current work
- ❌ The latest version of any report
- ❌ Core guides and references

### When to Remove

Remove files when:
- ✅ Temporary/one-time test scripts after completion
- ✅ Duplicate files with no unique content
- ✅ Obsolete scripts replaced by better versions
- ✅ Debug scripts after issue resolution

**Always**:
- Document removal in `SCRIPTS_INDEX.md` (Removed Scripts section)
- Keep removal history for 6 months
- Verify no dependencies before removal

### Update Frequency

| Document Type | Update Frequency | Trigger |
|---------------|------------------|---------|
| Core Guides | As needed | Feature changes, user feedback |
| Design Docs | Per feature | New features, major changes |
| Test Reports | Per release | After test runs, optimizations |
| INDEX files | Immediately | Any doc/script addition/removal |

---

## 🛠️ Script Management

### Script Categories

1. **Utility Scripts** (`scripts/`)
   - Reusable tools for data processing
   - High reusability (⭐⭐⭐⭐+)
   - Well-documented with usage examples

2. **Test Scripts** (`tests/`)
   - Unit tests and integration tests
   - Regression test suites
   - Performance benchmarks

3. **Archived Scripts** (`scripts/archive/`)
   - Deprecated or replaced scripts
   - One-time analysis/debug scripts
   - Historical reference

### Script Documentation Requirements

Every reusable script MUST include:
- ✅ Docstring explaining purpose
- ✅ Usage examples in docstring or README
- ✅ Entry in `SCRIPTS_INDEX.md`
- ✅ Clear parameter documentation
- ✅ Example output description

---

## 📊 Index File Management

### docs/INDEX.md

**Purpose**: Master navigation for all documentation

**Must Include**:
- Quick navigation by user type (new users, developers, troubleshooting)
- Document categories with descriptions
- Links to all current documents
- Last updated date and version

**Update When**:
- Adding new documentation
- Moving documents to archive
- Changing document structure

### docs/SCRIPTS_INDEX.md

**Purpose**: Catalog of all scripts with usage guide

**Must Include**:
- Script descriptions and purpose
- Usage examples with commands
- Reusability ratings (⭐ system)
- Typical workflows
- Removed scripts history

**Update When**:
- Adding new scripts
- Deprecating scripts
- Changing script functionality

---

## ✅ Compliance Checklist

Before committing changes:

- [ ] All docs are in appropriate `docs/` subdirectories
- [ ] No documentation files in project root (except README.md)
- [ ] `INDEX.md` reflects current structure
- [ ] `SCRIPTS_INDEX.md` includes all active scripts
- [ ] Archived files are in `archive/` subdirectories
- [ ] Removed scripts are documented in SCRIPTS_INDEX.md
- [ ] All new scripts have proper documentation
- [ ] Naming conventions are followed

---

**Maintained by**: AI Assistant  
**Review Cycle**: Quarterly or as needed

