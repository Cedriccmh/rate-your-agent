# Archived Scripts

> Deprecated or superseded scripts preserved for reference

**Last Updated**: 2025-11-04

---

## 📦 Purpose

This directory contains scripts that are no longer actively used but preserved for:
- Historical reference
- Understanding previous approaches
- Potential future reuse or adaptation
- Audit and compliance purposes

---

## 📋 Archived Scripts

### `classify_missed_decisions.py`

**Original Purpose**: Classify missed decision cases from analysis file

**Why Archived**: 
- Superseded by `classify_current_misses.py` which works directly with trace files
- Depends on intermediate file (`missed_decisions_full_analysis.txt`) that is no longer generated
- Less flexible than the current approach

**Archived Date**: 2025-11-04

**Replacement**: Use `scripts/classify_current_misses.py` instead

**Historical Context**:
This script was part of the V3/V4 optimization workflow where:
1. `analyze_missed_decisions.py` generated `missed_decisions_full_analysis.txt`
2. `classify_missed_decisions.py` parsed that file and classified cases
3. Results were used to guide optimization

The new workflow is more direct:
1. `classify_current_misses.py` analyzes trace files directly
2. No intermediate file needed
3. More maintainable and flexible

---

## 🔍 When to Reference Archived Scripts

### Use archived scripts when:
- ✅ Understanding the evolution of the analysis workflow
- ✅ Investigating why certain approaches were abandoned
- ✅ Adapting old logic for new use cases
- ✅ Comparing old vs new implementation approaches
- ✅ Debugging issues that may have existed in older versions

### Do NOT use archived scripts for:
- ❌ Production workflows
- ❌ Active development
- ❌ New features or analysis
- ❌ Documentation examples (use current scripts instead)

---

## ⚠️ Important Notes

1. **Not Maintained**: These scripts are not updated and may not work with current codebase

2. **Dependencies May Be Missing**: Required files or modules may no longer exist

3. **For Reference Only**: Do not integrate into active workflows without thorough review and testing

4. **May Contain Bugs**: These scripts may have known issues that led to their replacement

---

## 🔄 Archive Policy

Scripts are archived when:
- ✅ Superseded by a better implementation
- ✅ Dependent on deprecated workflows or files
- ✅ No longer compatible with current system
- ✅ Functionality is now built into core modules

Scripts are **NOT** archived when:
- ❌ Still used in active workflows
- ❌ Required by other active scripts
- ❌ Part of test suites
- ❌ Documented in current workflows

Scripts are **DELETED** (not archived) when:
- One-time test or debug scripts
- No historical or reference value
- Completely obsolete with no reusable logic

For full policy details, see [docs/DOCUMENTATION_POLICY.md](../../docs/DOCUMENTATION_POLICY.md)

---

## 📝 Restoration Process

If you need to restore an archived script:

1. **Review the script** to understand its functionality
2. **Check dependencies** - ensure required files/modules exist
3. **Test thoroughly** - may need updates for current codebase
4. **Update documentation** - add to SCRIPTS_INDEX.md if restored
5. **Consider refactoring** - may be better to rewrite than restore

---

## 📊 Archive History

| Script | Archived Date | Reason | Replacement |
|--------|---------------|--------|-------------|
| `classify_missed_decisions.py` | 2025-11-04 | Superseded by direct analysis | `classify_current_misses.py` |

---

**For active scripts, see [docs/SCRIPTS_INDEX.md](../../docs/SCRIPTS_INDEX.md)**

**Maintained by**: AI Assistant  
**Review Cycle**: Annually or as needed

