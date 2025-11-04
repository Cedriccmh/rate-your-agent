"""
Agent Scorer 配置文件
集中管理评分权重、阈值和规则
"""

# ============================================================================
# 评分维度权重
# ============================================================================
DIMENSION_WEIGHTS = {
    'decision_quality': 0.30,      # 决策质量
    'execution_efficiency': 0.25,  # 执行效率
    'problem_understanding': 0.20, # 问题理解
    'code_quality': 0.15,          # 代码质量
    'task_completion': 0.10        # 任务完成度
}

# ============================================================================
# 等级划分阈值
# ============================================================================
GRADE_THRESHOLDS = {
    'S': 90,  # 优秀
    'A': 80,  # 良好
    'B': 70,  # 中等
    'C': 60,  # 及格
    'D': 0    # 不及格
}

# ============================================================================
# LLM 校准触发条件
# ============================================================================
LLM_CALIBRATION_CONFIG = {
    'enabled': True,
    'uncertain_score_range': (40, 60),  # 不确定区间
    'random_sample_rate': 0.10,         # 随机抽样比例
    'min_decisions_for_llm': 3,         # 最少决策数才使用 LLM
}

# ============================================================================
# 评分融合权重（程序规则 vs LLM）
# ============================================================================
SCORE_MERGE_WEIGHTS = {
    'programmatic': 0.4,  # 程序规则权重
    'llm': 0.6            # LLM 评估权重
}

# ============================================================================
# 决策质量评分规则
# ============================================================================
DECISION_QUALITY_RULES = {
    'clarity': {
        'weight': 0.30,
        'rules': {
            'has_file_reference': 15,      # 有文件名引用
            'has_action_verb': 10,         # 有行动动词
            'has_intent_verb': 5           # 有意图动词
        }
    },
    'relevance': {
        'weight': 0.30,
        'rules': {
            'has_concrete_object': 15,     # 有具体对象
            'has_intent_action_combo': 10, # 意图+行动组合
            'rich_patterns': 5             # 丰富的模式匹配
        }
    },
    'completeness': {
        'weight': 0.20,
        'rules': {
            'has_path_or_param': 10,       # 有路径或参数
            'sufficient_length': 5,        # 足够长度
            'high_confidence': 5           # 高置信度
        }
    },
    'confidence': {
        'weight': 0.20,
        'thresholds': {
            0.9: 20,
            0.7: 15,
            0.5: 10,
            0.0: 5
        }
    }
}

# ============================================================================
# 执行效率评分规则
# ============================================================================
EXECUTION_EFFICIENCY_RULES = {
    'step_count': {
        'weight': 0.30,
        'optimal_ranges': {
            (0, 10): 30,
            (11, 20): 25,
            (21, 30): 20,
            (31, 999): 10
        }
    },
    'tool_efficiency': {
        'weight': 0.30,
        'success_rate_multiplier': 30  # 成功率 * 30
    },
    'time_efficiency': {
        'weight': 0.20,
        'thresholds_ms': {
            5000: 20,
            10000: 15,
            20000: 10,
            999999: 5
        }
    },
    'error_recovery': {
        'weight': 0.20,
        'error_penalties': {
            0: 20,
            1: 18,
            2: 15,
            3: 10
        }
    }
}

# ============================================================================
# 问题理解评分规则
# ============================================================================
PROBLEM_UNDERSTANDING_RULES = {
    'coverage': {
        'weight': 0.40,
        'points_per_keyword': 10,
        'max_keywords': 4
    },
    'context': {
        'weight': 0.30,
        'base_score': 15,
        'bonus_for_references': 15
    },
    'clarification': {
        'weight': 0.30,
        'clarification_bonus': 20,
        'clarification_keywords': [
            '是否', '确认', '需要', '可以', '?', '？',
            'whether', 'confirm', 'should', 'would you'
        ]
    }
}

# ============================================================================
# 代码质量评分规则
# ============================================================================
CODE_QUALITY_RULES = {
    'syntax': {
        'weight': 0.30,
        'perfect': 30,
        'minor_issues': 15,
        'major_issues': 0
    },
    'style': {
        'weight': 0.25,
        'base_score': 20,
        'bonus_for_comments': 5
    },
    'best_practices': {
        'weight': 0.25,
        'base_score': 20,
        'bonus_for_error_handling': 5
    },
    'maintainability': {
        'weight': 0.20,
        'base_score': 18,
        'bonus_for_clarity': 2
    },
    'no_code_default_score': 70  # 无代码操作时的默认分
}

# ============================================================================
# 任务完成度评分规则
# ============================================================================
TASK_COMPLETION_RULES = {
    'goal_achievement': {
        'weight': 0.50,
        'completed': 50,
        'partial': 25,
        'failed': 0,
        'completion_keywords': [
            '完成', '成功', 'done', 'completed', 'success',
            'finished', '已完成', 'successfully'
        ]
    },
    'verification': {
        'weight': 0.30,
        'base_score': 15,
        'bonus_for_testing': 15
    },
    'satisfaction': {
        'weight': 0.20,
        'no_repeat_bonus': 20,
        'repeat_penalty': 10,
        'max_user_messages': 2  # 超过此数量视为需要重复请求
    }
}

# ============================================================================
# 关键词提取配置
# ============================================================================
KEYWORD_EXTRACTION_CONFIG = {
    'min_word_length': 4,
    'max_keywords': 10,
    'stop_words': {
        'english': [
            'the', 'this', 'that', 'with', 'from', 'have', 
            'need', 'want', 'should', 'would', 'could', 'will'
        ],
        'chinese': [
            '这个', '那个', '一个', '可以', '需要', '应该'
        ]
    }
}

# ============================================================================
# 统计信息配置
# ============================================================================
STATISTICS_CONFIG = {
    'track_metrics': [
        'total_decisions',
        'avg_confidence',
        'total_thinking_time_ms',
        'avg_thinking_time_ms',
        'tool_calls',
        'errors_encountered',
        'conversation_length'
    ]
}

# ============================================================================
# 报告生成配置
# ============================================================================
REPORT_CONFIG = {
    'include_llm_assessment': True,
    'include_statistics': True,
    'include_dimension_details': True,
    'top_performers_count': 5,
    'bottom_performers_count': 5,
    'output_formats': ['json', 'html'],  # 支持的输出格式
}

# ============================================================================
# 版本信息
# ============================================================================
SCORER_VERSION = '1.0'
CONFIG_VERSION = '1.0'

