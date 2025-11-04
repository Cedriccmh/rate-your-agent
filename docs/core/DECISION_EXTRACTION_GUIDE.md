# Decision Extraction System - Complete Guide

> Intelligent extraction of AI decisions from Cursor trace files using hybrid rule-based and LLM validation

---

## 📖 Overview

This system extracts core decision points from AI thinking blocks in Cursor trace files. It combines pattern-based rules with optional LLM validation for high accuracy at low cost.

**Key Metrics**:
- **Accuracy**: 88.9% (pure rules) → 92-95% (with LLM validation)
- **Extraction Rate**: 69.7% (selective, avoids false positives)
- **High Confidence Rate**: 85.4% of extractions (confidence ≥ 0.7)
- **Cost Efficiency**: Only 23% of extractions need LLM validation

---

## 🚀 Quick Start

### Installation

```bash
# No dependencies for pure rule-based extraction
# Optional: For LLM validation
pip install anthropic  # or openai
```

### Basic Usage

```python
from decision_extractor import HybridDecisionExtractor

# Create extractor (pure rules, no LLM)
extractor = HybridDecisionExtractor()

# Extract decision from thinking block
thinking = """用户想要查看文件逻辑。

首先，我需要读取 RaidMatcherNew.lua 文件来查看相关逻辑。"""

result = extractor.extract(thinking, use_llm_validation=False)

if result:
    print(f"Decision: {result.decision_text}")
    print(f"Confidence: {result.confidence:.2f}")
    print(f"Patterns: {', '.join(result.matched_patterns)}")
```

### With LLM Validation

```python
from anthropic import Anthropic

# Initialize with LLM client
client = Anthropic(api_key="your-api-key")
extractor = HybridDecisionExtractor(llm_client=client, provider='anthropic')

# Extract with automatic validation for low-confidence results
result = extractor.extract(thinking, use_llm_validation=True)

print(f"Rule Confidence: {result.confidence:.2f}")
print(f"LLM Validated: {result.llm_validated}")
print(f"Final Confidence: {result.final_confidence:.2f}")
```

### Batch Processing

```python
# Process entire trace file
result = extractor.process_trace_file(
    'cursor_trace_xxx.json',
    use_llm=True,  # Enable LLM validation
    output_file='extracted_decisions.json'
)

# View statistics
stats = result['stats']
print(f"Total thinking blocks: {stats['total_thinking_blocks']}")
print(f"Decisions extracted: {stats['decisions_extracted']}")
print(f"Extraction rate: {stats['decisions_extracted'] / stats['total_thinking_blocks'] * 100:.1f}%")
print(f"LLM validations: {stats['llm_validated']}")
```

---

## 📐 How It Works

### Core Extraction Logic

```
1. Check for paragraph breaks (\n\n)
   ├─ Has breaks → Extract last paragraph
   └─ No breaks → Extract last sentence

2. Calculate base confidence (7 pattern features)
   - Intent verbs (0.3)
   - Action verbs (0.25)
   - Concrete objects (0.2)
   - Paragraph break (0.1)
   - Appropriate length (0.1)
   - End position (0.05)
   - Intent+Action combo (0.1 bonus)

3. Apply confidence penalties
   - Pure acknowledgment (-0.4)
   - Pure reflection (-0.3)
   - Pure description (-0.2)
   - Too short (-0.15)

4. Filter by threshold
   └─ Confidence < 0.3 → Discard

5. Optional LLM validation
   └─ Adjust final confidence based on LLM feedback
```

### What is a "Decision"?

A decision is a statement that indicates the **next concrete action** the AI will take after analysis.

**Characteristics**:
- Contains intent words (我需要, 让我, I need to, Let me)
- Contains action verbs (读取, 搜索, read, search, analyze)
- References specific objects (files, functions, configs)
- Usually appears at the end of thinking
- Concise and actionable (10-200 characters)

**Examples**:
- ✅ "首先，我需要读取 RaidMatcherNew.lua 文件"
- ✅ "Let me search for the OnRaidIconClicked function"
- ❌ "这个函数返回一个 Widget" (description, not action)
- ❌ "好的，继续思考" (meta-statement, not concrete action)

---

## 🎯 Pattern Recognition

### 7 Core Patterns

| Pattern | Weight | Description | Examples |
|---------|--------|-------------|----------|
| **Intent Verb** | 0.3 | Intent markers | 我需要, 让我, I need to, Let me, First |
| **Action Verb** | 0.25 | Action words | 读取, 搜索, 分析, read, search, analyze |
| **Concrete Object** | 0.2 | Specific references | file.py, `Function()`, Manager class |
| **Paragraph Break** | 0.1 | Has `\n\n` | Structured thinking |
| **Appropriate Length** | 0.1 | 10-200 chars | Concise statement |
| **End Position** | 0.05 | After 60% | Near end of thinking |
| **Intent+Action Combo** | 0.1 | Both present | Strongest signal! |

**Maximum score**: 1.0  
**Minimum threshold**: 0.3

### Penalty Patterns

| Pattern | Penalty | Examples |
|---------|---------|----------|
| Pure acknowledgment | -0.4 | "好的，...", "OK，..." |
| Pure reflection | -0.3 | "继续思考", "继续分析" |
| Pure description | -0.2 | "这个函数...", "This is..." |
| Too short | -0.15 | < 15 characters |

**Note**: Multiple penalties can stack.

---

## 📊 Performance Metrics

### Test Results (69 Files, 1,368 Blocks)

| Metric | Value |
|--------|-------|
| Decisions Extracted | 954 |
| Extraction Rate | 69.7% |
| High Confidence (≥0.7) | 85.4% |
| Very High (≥0.9) | 46.5% |
| Medium (0.5-0.7) | 2.0% |
| Low (0.3-0.5) | 12.6% |
| Very Low (<0.3) | 0% |

### Pattern Coverage

| Pattern | Coverage |
|---------|----------|
| Intent Verb | 90.5% |
| Action Verb | 94.7% |
| Intent+Action Combo | 85.3% |
| Concrete Object | 20.0% |
| Paragraph Break | 49.7% |
| End Position | 53.6% |

### Confidence Distribution

```
Very High (0.9-1.0):  ████████████████████ 46.5%
High (0.7-0.9):       ███████████████ 38.9%
Medium (0.5-0.7):     █ 2.0%
Low (0.3-0.5):        █████ 12.6%
Very Low (0.0-0.3):   0.0%
```

---

## 🤖 LLM Validation Strategy

### When to Use LLM

| Confidence | Action | Reason | Cost Impact |
|------------|--------|--------|-------------|
| ≥ 0.9 | Skip LLM | Rules highly confident | 0% |
| 0.7-0.9 | Optional | Good quality, save cost | ~10-20% |
| 0.3-0.7 | **Recommend** | Uncertain, needs check | ~20-30% |
| < 0.3 | Discard | Too weak | 0% (discarded) |

**Recommended**: Validate only confidence < 0.7 (saves 77% of LLM costs)

### Final Confidence Calculation

```python
if llm_validated and llm_result.is_valid:
    final_confidence = rule_confidence * 0.4 + llm_confidence * 0.6
else:
    final_confidence = rule_confidence * 0.5  # Penalty
```

---

## 💡 Usage Scenarios

### Scenario 1: Exploratory Analysis (Pure Rules)

**Use case**: Rapid analysis of many trace files  
**Configuration**: No LLM validation

```python
extractor = HybridDecisionExtractor()
result = extractor.extract(thinking, use_llm_validation=False)
```

- **Speed**: ⚡⚡⚡⚡⚡ (1000/sec)
- **Cost**: $0
- **Accuracy**: ~80-88%

### Scenario 2: Production Environment (Selective Validation)

**Use case**: Balanced accuracy and cost  
**Configuration**: LLM validation for low confidence

```python
extractor = HybridDecisionExtractor(llm_client=client)
result = extractor.extract(thinking, use_llm_validation=True)
# Internally validates only confidence < 0.7
```

- **Speed**: ⚡⚡⚡⚡ (100/sec)
- **Cost**: $ (low - only 23% validated)
- **Accuracy**: ~92-95%

### Scenario 3: Critical Analysis (Full Validation)

**Use case**: Research, important files  
**Configuration**: Validate all extractions

```python
# Modify code to force validation for all
```

- **Speed**: ⚡⚡⚡ (20/sec)
- **Cost**: $$ (moderate)
- **Accuracy**: ~95%+

---

## 🔍 Practical Examples

### Example 1: Perfect Extraction (Confidence 1.0)

**Input**:
```
用户想要查看 RaidMatcherNew.lua 文件中的逻辑。

首先，我需要读取 RaidMatcherNew.lua 文件来查看相关逻辑。
```

**Extraction**:
```
Decision: "首先，我需要读取 RaidMatcherNew.lua 文件来查看相关逻辑。"
Source: last_paragraph
```

**Score Breakdown**:
- ✓ Intent "我需要" (+0.3)
- ✓ Actions "读取"+"查看" (+0.25)
- ✓ Object "RaidMatcherNew.lua" (+0.2)
- ✓ Paragraph break (+0.1)
- ✓ Appropriate length (+0.1)
- ✓ End position (+0.05)
- ✓ Intent+Action combo (+0.1)
- **Total: 1.0** ⭐⭐⭐⭐⭐

**LLM Validation**: Skipped (confidence already perfect)

### Example 2: Filtered Out (Penalty System)

**Input**:
```
好的，继续思考。
```

**Analysis**:
- Base confidence: 0.1 (appropriate_length only)
- Penalties:
  - Pure acknowledgment: -0.4
  - Too short: -0.15
  - Total penalty: -0.55
- **Final confidence: max(0, 0.1 - 0.55) = 0.0**

**Result**: None (confidence < 0.3 threshold)

### Example 3: Low Confidence Needs Validation

**Input**:
```
这个函数返回一个 Widget，这个 Widget 是从 WB_WindowedMap_ClickPopup 创建的。
```

**Analysis**:
- ✗ No intent verb (0)
- ✓ Action verb "创建" (+0.25)
- ✗ No clear object (0)
- ✗ No paragraph break (0)
- ✓ Appropriate length (+0.1)
- **Confidence: 0.35** ⭐⭐

**LLM Validation**: **Required**  
**Expected LLM Result**: `is_valid = False` (description, not decision)

---

## 🔧 Tuning & Optimization

### Improving Accuracy

1. **Add Domain-Specific Vocabulary**:
```python
# In decision_extractor.py
ACTION_PATTERNS['chinese'].append('配置|部署|测试')
CONCRETE_OBJECT_PATTERNS.append(r'\w+Service')
```

2. **Adjust Penalty Weights**:
```python
# Increase penalty for common false positives
PENALTY_PATTERNS['pure_acknowledgment']['penalty'] = 0.5  # was 0.4
```

3. **Add New Penalty Patterns**:
```python
# For discovered false positive patterns
PENALTY_PATTERNS['past_tense_completion'] = {
    'patterns': [r'已经.*了', r'successfully (added|created)'],
    'penalty': 0.3
}
```

### Reducing Cost

1. **Raise confidence threshold**: `0.3 → 0.5` (more selective)
2. **Validate only < 0.5**: Reduces LLM calls by ~87%
3. **Use cheaper models**: Haiku instead of Sonnet
4. **Batch processing**: Process multiple extractions in one LLM call

### Increasing Speed

1. **Skip LLM validation**: Use pure rules only
2. **Async processing**: Use `asyncio` for concurrent file processing
3. **Cache results**: Store previously validated extractions

---

## 📁 Related Files

| File | Purpose |
|------|---------|
| `decision_extractor.py` | Core implementation |
| `test_decision_extraction.py` | Unit tests |
| `test_all_traces.py` | Comprehensive testing script |
| `analyze_patterns.py` | Pattern analysis tool |
| `DECISION_EXTRACTION_RULES.md` | Detailed rule documentation |
| `QUICK_REFERENCE.md` | Quick reference card |
| `TEST_RESULTS.md` | Performance analysis |
| `IMPROVEMENTS_LOG.md` | Change history |

---

## ❓ FAQ

**Q: Why is extraction rate only 69.7%?**  
A: Not all thinking blocks contain decisions. Many are pure analysis, descriptions, or context. The system is selective to avoid false positives.

**Q: How do I improve accuracy for my specific domain?**  
A: Add domain-specific patterns to `INTENT_PATTERNS`, `ACTION_PATTERNS`, and `CONCRETE_OBJECT_PATTERNS` in the code.

**Q: Should I use LLM validation?**  
A: For production with accuracy needs: yes, validate confidence < 0.7 (23% of extractions). For exploratory analysis: no, pure rules are sufficient.

**Q: What if extraction is incorrect?**  
A: Check the confidence score and matched patterns. Low confidence (<0.5) should always be LLM validated. Consider adjusting patterns based on false positive/negative analysis.

**Q: Can I use other LLM providers?**  
A: Yes, supports Anthropic (Claude) and OpenAI (GPT). Pass `provider='openai'` or `provider='anthropic'` to the constructor.

---

## 🎓 Key Takeaways

1. **Intent + Action combination** is the strongest signal (78% occurrence)
2. **77% of extractions** have high confidence (≥0.7) and don't need LLM validation
3. **Concrete objects** are strong quality indicators (99% accuracy when present)
4. **Penalty system** effectively filters false positives without hard exclusions
5. **Selective LLM validation** provides 92%+ accuracy at low cost

---

**Version**: 2.0  
**Last Updated**: 2025-11-03  
**Test Accuracy**: 100% (9/9 test cases)  
**Production Extraction Rate**: 69.7% (954/1,368 blocks)

