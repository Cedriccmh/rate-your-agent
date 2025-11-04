# Archived Documentation

> Historical documents preserved for reference

**Last Updated**: 2025-11-04

---

## 📦 Purpose

This directory contains archived documentation that is no longer actively maintained but preserved for:
- Historical reference
- Understanding evolution of the system
- Tracking optimization progress over time
- Compliance and audit purposes

---

## 📁 Directory Structure

### `optimization/`
Historical optimization reports from earlier versions (V2, V3, V4).

**Contents**:
- `FINAL_OPTIMIZATION_REPORT.md` - Pre-V4.1 final optimization report
- `OPTIMIZATION_RESULTS.md` - Early optimization results and metrics
- `OPTIMIZATION_V3_REPORT.md` - Version 3.0 optimization report
- `OPTIMIZATION_V4_REPORT.md` - Version 4.0 optimization report
- `OPTIMIZATION_V4_PLAN.md` - Version 4.0 optimization planning document
- `OPTIMIZATION_COMPARISON_V2.md` - Version 2.0 comparison analysis
- `EXTRACTOR_OPTIMIZATION_PLAN.md` - Original extractor optimization plan

**Why Archived**: Superseded by `FINAL_V4.1_OPTIMIZATION_REPORT.md` in `docs/reports/`

### `analysis/`
Historical analysis reports from earlier development phases.

**Contents**:
- `MISSED_DECISIONS_ANALYSIS.md` - Early analysis of missed decision cases
- `PENALTY_SYSTEM_IMPROVEMENTS.md` - Penalty system improvement proposals

**Why Archived**: Superseded by `MISSED_DECISIONS_FINAL_ANALYSIS.md` in `docs/reports/`

---

## 🔍 When to Reference Archived Docs

### Use archived optimization reports when:
- ✅ Investigating why certain design decisions were made
- ✅ Understanding the evolution of pattern matching
- ✅ Comparing current performance with historical baselines
- ✅ Writing retrospective analysis or documentation
- ✅ Onboarding new team members who need historical context

### Use archived analysis reports when:
- ✅ Understanding the development of the penalty system
- ✅ Reviewing early false negative/positive patterns
- ✅ Comparing current edge cases with historical ones
- ✅ Researching similar issues that were previously addressed

---

## ⚠️ Important Notes

1. **Not Actively Maintained**: These documents reflect the state of the system at the time they were written. They may contain outdated information.

2. **For Reference Only**: Do not use these as primary documentation. Always refer to current docs in `docs/core/`, `docs/design/`, or `docs/reports/`.

3. **Preserved As-Is**: These documents are preserved in their original form and are not updated to reflect current system state.

4. **Version Context**: Each document is from a specific version. Check the document header or filename for version information.

---

## 📊 Optimization Progress Timeline

| Version | Date | Key Improvement | Report |
|---------|------|-----------------|--------|
| V2.0 | Early 2025 | Initial pattern optimization | `OPTIMIZATION_COMPARISON_V2.md` |
| V3.0 | 2025-10 | Chinese sentence splitting, penalty refinements | `OPTIMIZATION_V3_REPORT.md` |
| V4.0 | 2025-11 | Priority extraction, weak reflection patterns | `OPTIMIZATION_V4_REPORT.md` |
| **V4.1** | **2025-11** | **Dual field support, 84% FN reduction** | **`FINAL_V4.1_OPTIMIZATION_REPORT.md`** (current) |

---

## 🔄 Archive Policy

Documents are archived when:
- ✅ A new version supersedes the old report
- ✅ The document is no longer relevant to current development
- ✅ The document has been consolidated into a newer document
- ✅ The document is historical reference only

Documents are **NOT** archived when:
- ❌ They are still referenced in active development
- ❌ They are the latest version of a report
- ❌ They contain unique information not available elsewhere

For full policy details, see [DOCUMENTATION_POLICY.md](../DOCUMENTATION_POLICY.md)

---

## 📝 Maintenance

**Maintained by**: AI Assistant  
**Review Cycle**: Annually or as needed  
**Retention Policy**: Indefinite (unless explicitly obsolete)

If you believe a document should be:
- **Unarchived**: It contains critical current information → Move to appropriate `docs/` subdirectory
- **Deleted**: It is completely obsolete with no historical value → Document in removal log first
- **Updated**: It needs corrections → Create a new current version instead

---

**For questions about archived documents, refer to the main [INDEX.md](../INDEX.md)**

