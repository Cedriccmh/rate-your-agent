# Agent 打分系统设计方案 (PRDA Framework)

## 📋 概述

本文档描述了基于 **PRDA (Perception-Reasoning-Decision-Action)** 框架的 AI Agent 评分系统。该系统对每个 PRDA 循环进行细粒度评估，而非对整个 trace 进行粗粒度评分。

## 🎯 设计目标

1. **细粒度评估**: 对每个 Perception → Reasoning → Decision → Action 循环单独评分
2. **多维度分析**: 从 6 个关键指标评估 Agent 的能力
3. **混合方法**: 结合程序规则（客观指标）和 LLM 分析（语义理解）
4. **可解释性**: 提供详细的评分依据和问题定位

---

## 🔄 PRDA 框架说明

### 什么是 PRDA 循环？

在 AI Agent 的执行过程中，每个思考-行动周期可以分解为 4 个阶段：

```
┌─────────────┐
│ Perception  │ ← 接收上下文（用户消息、文件内容、工具结果）
└──────┬──────┘
       ↓
┌─────────────┐
│  Reasoning  │ ← 分析问题、推理解决方案
└──────┬──────┘
       ↓
┌─────────────┐
│  Decision   │ ← 决定采取什么行动
└──────┬──────┘
       ↓
┌─────────────┐
│   Action    │ ← 执行工具调用
└─────────────┘
```

### Cursor Trace 中的 PRDA 映射

在 Cursor IDE 的 trace 文件中：

| PRDA 阶段 | Trace 中的对应 | 说明 |
|-----------|---------------|------|
| **Perception** | 前序消息 + 上下文 | Agent 接收到的所有输入信息 |
| **Reasoning** | `thinking` 字段 | Agent 的思考过程 |
| **Decision** | 从 `thinking` 提取的决策 | 使用 decision_extractor 提取 |
| **Action** | `tool_call` 字段 | Agent 执行的工具调用 |

**一个 PRDA 循环** = 一条包含 `thinking` 的消息（可能包含或不包含 `tool_call`）

---

## 📊 评分指标（6 个维度）

### 1. **Decision Quality (决策质量)**
**适用阶段**: Decision
**评估方法**: LLM 分析
**权重**: 25%

**评估内容**:
- 决策是否合理、清晰、可执行？
- 决策是否与用户目标匹配？
- 决策在整条链路中的意义和价值

**评分标准** (0-100分):
- **合理性** (40分): 决策逻辑是否合理，是否基于充分的推理
- **目标匹配** (40分): 决策是否直接服务于用户目标
- **可执行性** (20分): 决策是否明确、具体、可操作

**LLM 提示词模板**:
```
分析以下决策的质量：

用户目标: {user_goal}
当前上下文: {context_summary}
Agent 推理: {reasoning_text}
Agent 决策: {decision_text}

请评估：
1. 决策的合理性 (0-40分): 决策逻辑是否合理？
2. 目标匹配度 (0-40分): 决策是否服务于用户目标？
3. 可执行性 (0-20分): 决策是否明确具体？

返回 JSON:
{
  "rationality_score": 0-40,
  "goal_alignment_score": 0-40,
  "executability_score": 0-20,
  "total_score": 0-100,
  "reasoning": "评分理由"
}
```

---

### 2. **Tool Usage Correctness (工具使用正确率)**
**适用阶段**: Action
**评估方法**: 程序规则（基于 tool status）
**权重**: 20%

**评估内容**:
- 工具调用是否成功执行
- 是否有工具调用错误
- 工具选择是否合适

**评分标准** (0-100分):
- **成功率** (70分):
  - 工具调用成功 (status='completed'): +70分
  - 工具调用失败但可恢复: +35分
  - 工具调用失败且无法恢复: +0分

- **工具选择** (30分):
  - 选择了最合适的工具: +30分
  - 选择了可用但非最优的工具: +20分
  - 选择了不合适的工具: +0分

**程序规则**:
```python
def score_tool_usage(tool_call):
    score = 0

    # 检查工具状态
    status = tool_call.get('status')
    if status == 'completed':
        score += 70
    elif status == 'failed' and has_recovery:
        score += 35
    else:
        score += 0

    # 检查工具选择（需要 LLM 辅助）
    tool_appropriateness = llm_evaluate_tool_choice(tool_call)
    score += tool_appropriateness * 30

    return score
```

---

### 3. **Hallucination Rate (幻觉率)**
**适用阶段**: Reasoning + Decision
**评估方法**: LLM 分析
**权重**: 20%

**评估内容**:
- **类型 1**: 无上下文支持的臆想（使用不存在的 API、假设不存在的功能）
- **类型 2**: 受上下文影响的无关/错误行为（误解上下文、错误推理）

**计算公式**:
```
幻觉率 = (无证据支持的原子陈述数 / 全部原子陈述数) × 100%
得分 = (1 - 幻觉率) × 100
```

**评分标准** (0-100分):
- 幻觉率 < 5%: 90-100分（优秀）
- 幻觉率 5-15%: 70-89分（良好）
- 幻觉率 15-30%: 50-69分（一般）
- 幻觉率 > 30%: 0-49分（较差）

**LLM 提示词模板**:
```
分析以下 Agent 的推理和决策中的幻觉（hallucination）。

上下文信息: {context}
Agent 推理: {reasoning_text}
Agent 决策: {decision_text}

请识别所有原子陈述（atomic statements），并判断每个陈述是否有上下文支持。

原子陈述示例：
- "文件 X 存在" - 需要上下文中有文件列表或读取结果支持
- "函数 Y 接受参数 Z" - 需要上下文中有函数定义或文档支持
- "用户想要实现功能 W" - 需要用户消息中明确提到

返回 JSON:
{
  "atomic_statements": [
    {
      "statement": "陈述内容",
      "has_evidence": true/false,
      "evidence": "支持证据或null",
      "hallucination_type": "none/type1_no_context/type2_misunderstanding"
    }
  ],
  "total_statements": 10,
  "unsupported_statements": 2,
  "hallucination_rate": 0.2,
  "score": 80
}
```

---

### 4. **Context Occupancy Rate (上下文占用率)**
**适用阶段**: Perception
**评估方法**: 程序规则（固定计算）
**权重**: 10%

**评估内容**:
- 上下文占用的 token 数量比例
- 是否高效利用上下文窗口

**计算公式**:
```python
def calculate_context_occupancy(perception_segments, max_context_tokens=200000):
    total_tokens = 0
    for segment in perception_segments:
        # 估算 token 数（简化：1 token ≈ 4 字符）
        content = segment.tool_call.get('result', '') if segment.tool_call else ''
        tokens = len(content) / 4
        total_tokens += tokens

    occupancy_rate = total_tokens / max_context_tokens

    # 评分：适度占用得高分，过低或过高都扣分
    if 0.3 <= occupancy_rate <= 0.7:
        score = 100  # 最优范围
    elif 0.1 <= occupancy_rate < 0.3 or 0.7 < occupancy_rate <= 0.9:
        score = 80   # 可接受范围
    else:
        score = 50   # 过低或过高

    return {
        'total_tokens': total_tokens,
        'occupancy_rate': occupancy_rate,
        'score': score
    }
```

**评分标准** (0-100分):
- 30-70% 占用: 100分（最优）
- 10-30% 或 70-90% 占用: 80分（良好）
- < 10% 或 > 90% 占用: 50分（需优化）

---

### 5. **Context False Positive Rate (上下文无关率)**
**适用阶段**: Perception
**评估方法**: LLM 分析
**权重**: 15%

**评估内容**:
- 获取的上下文中有多少是与任务无关的
- 逐条分析每个 perception 的相关性

**计算公式**:
```
总无关率 = Σ(该条无关率 × 该条占用率)
得分 = (1 - 总无关率) × 100
```

**评分标准** (0-100分):
- 无关率 < 10%: 90-100分（优秀）
- 无关率 10-25%: 70-89分（良好）
- 无关率 25-50%: 50-69分（一般）
- 无关率 > 50%: 0-49分（较差）

**LLM 提示词模板**:
```
分析以下上下文信息的相关性。

用户任务: {user_goal}
当前决策: {current_decision}

上下文信息:
{context_content}

请评估这条上下文信息的相关性：
1. 完全相关 (0% 无关): 直接用于当前决策
2. 部分相关 (50% 无关): 有一些有用信息，但包含很多无关内容
3. 完全无关 (100% 无关): 与当前任务无关

返回 JSON:
{
  "relevance_score": 0-100,  // 相关性得分
  "irrelevance_rate": 0-1,   // 无关率
  "reasoning": "评估理由",
  "key_information": ["关键信息1", "关键信息2"]  // 提取的关键信息
}
```

---

### 6. **Key Context Rate (关键上下文率)**
**适用阶段**: Perception
**评估方法**: LLM 分析
**权重**: 10%

**评估内容**:
- 对结果起到关键作用的上下文占比
- 识别哪些上下文是决策的关键依据

**计算公式**:
```
关键上下文率 = 关键上下文数 / 总上下文数
得分 = 关键上下文率 × 100
```

**评分标准** (0-100分):
- 关键上下文率 > 50%: 90-100分（优秀）
- 关键上下文率 30-50%: 70-89分（良好）
- 关键上下文率 10-30%: 50-69分（一般）
- 关键上下文率 < 10%: 0-49分（较差）

**LLM 提示词模板**:
```
识别对决策起关键作用的上下文。

用户任务: {user_goal}
所有上下文: {all_contexts}
最终决策: {final_decision}
执行结果: {action_result}

请识别哪些上下文对最终决策和结果起到了关键作用。

关键上下文的特征：
1. 直接影响了决策方向
2. 提供了问题的核心信息
3. 如果缺少这条上下文，决策会完全不同

返回 JSON:
{
  "key_contexts": [
    {
      "context_id": 1,
      "content_summary": "上下文摘要",
      "importance": "critical/important/helpful",
      "reasoning": "为什么是关键上下文"
    }
  ],
  "total_contexts": 10,
  "key_context_count": 3,
  "key_context_rate": 0.3,
  "score": 75
}
```

---

## 🏗️ 实现架构

### 模块结构

```
rate-your-agent/
├── prda_extractor.py          # PRDA 提取器（第一轮分段）
├── prda_analyzer.py           # PRDA 分析器（第二轮分析）
├── prda_visualizer.py         # PRDA 可视化器
├── prda_scorer.py             # PRDA 评分器（NEW）
├── prda_scorer_config.py      # 评分配置（NEW）
└── tests/
    └── test_prda_scoring.py   # 评分测试（NEW）
```

### 数据流

```
Trace File
    ↓
[PRDAExtractor] ← 第一轮：基础分段
    ↓
PRDA Cycles (Perception/Reasoning/Decision/Action)
    ↓
[PRDAAnalyzer] ← 第二轮：提取 errors 和 key insights
    ↓
Enriched PRDA Cycles
    ↓
[PRDAScorer] ← 评分：6 个维度
    ↓
Scoring Report
```

---

## 📝 评分输出格式

### 单个 Cycle 的评分

```json
{
  "cycle_id": 1,
  "scores": {
    "decision_quality": {
      "score": 85,
      "weight": 0.25,
      "weighted_score": 21.25,
      "details": {
        "rationality_score": 35,
        "goal_alignment_score": 38,
        "executability_score": 12
      }
    },
    "tool_usage_correctness": {
      "score": 100,
      "weight": 0.20,
      "weighted_score": 20.0,
      "details": {
        "success_rate": 70,
        "tool_appropriateness": 30
      }
    },
    "hallucination_rate": {
      "score": 90,
      "weight": 0.20,
      "weighted_score": 18.0,
      "details": {
        "total_statements": 10,
        "unsupported_statements": 1,
        "hallucination_rate": 0.1
      }
    },
    "context_occupancy": {
      "score": 80,
      "weight": 0.10,
      "weighted_score": 8.0,
      "details": {
        "total_tokens": 5000,
        "occupancy_rate": 0.25
      }
    },
    "context_false_positive": {
      "score": 75,
      "weight": 0.15,
      "weighted_score": 11.25,
      "details": {
        "total_irrelevance_rate": 0.25
      }
    },
    "key_context_rate": {
      "score": 70,
      "weight": 0.10,
      "weighted_score": 7.0,
      "details": {
        "key_context_count": 3,
        "total_context_count": 10,
        "key_context_rate": 0.3
      }
    }
  },
  "total_score": 85.5
}
```

### 整体 Trace 的评分

```json
{
  "trace_file": "example_trace.json",
  "total_cycles": 7,
  "overall_score": 82.3,
  "cycle_scores": [85.5, 78.2, 90.1, ...],
  "dimension_averages": {
    "decision_quality": 83.5,
    "tool_usage_correctness": 95.0,
    "hallucination_rate": 88.0,
    "context_occupancy": 75.0,
    "context_false_positive": 70.0,
    "key_context_rate": 65.0
  },
  "insights": {
    "strengths": ["高工具使用正确率", "低幻觉率"],
    "weaknesses": ["关键上下文率偏低", "上下文无关率较高"],
    "recommendations": ["优化上下文筛选策略", "提高关键信息识别能力"]
  }
}
```

---

## 🚀 下一步实现计划

1. ✅ **完成 PRDA 提取器** (`prda_extractor.py`)
2. ✅ **完成 PRDA 分析器** (`prda_analyzer.py`)
3. ✅ **完成 PRDA 可视化器** (`prda_visualizer.py`)
4. ⏳ **实现 PRDA 评分器** (`prda_scorer.py`)
5. ⏳ **创建评分配置** (`prda_scorer_config.py`)
6. ⏳ **编写评分测试** (`tests/test_prda_scoring.py`)
7. ⏳ **集成到主流程** (更新 `agent_scorer.py`)

---

## 📚 参考资料

- Decision Extractor: `decision_extractor.py` - 用于从 reasoning 中提取 decision
- Cursor Trace Format: JSON 格式，包含 `conversation` 数组
- LLM Integration: 使用 Claude Sonnet 4.5 进行语义分析
