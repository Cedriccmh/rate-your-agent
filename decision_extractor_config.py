"""
Decision 提取器配置文件
集中管理所有正则模式
"""

# ============================================================================
# 意图动词模式
# ============================================================================
INTENT_PATTERNS = {
    'chinese': [
        r'我需要',
        r'我应该',
        r'让我',
        r'现在让我',
        r'首先',
        r'接下来',
        r'然后',
        r'我想',
        r'我打算',
        r'我将',
        r'我会',
        r'我先',
        r'我要',
        r'试试',
        r'尝试',
        r'开始',
        r'准备',
        r'现在',
        r'立即',
        r'马上',
        r'下一步',
        r'此外',
        r'另外',
        r'还需要',
        r'还要',
        r'再',
        r'继续',
        r'让我再',  # "让我再..."明确的继续意图
        # 隐式意图（无主语）
        r'^需要',  # "需要重启 clangd"
        r'^应该',  # "应该先..."
        r'^可以',  # "可以尝试..."
        r'^最好',  # "最好的方法是..."
        r'^建议',  # "建议添加..."
        r'^不妨',  # "不妨试试..."
        # 第三人称意图
        r'用户需要',  # "用户需要重启"
        r'需要用户',  # "需要用户..."
        r'必须',      # "必须添加"
        r'应当',      # "应当设置"
        r'最好的方法是',  # "最好的方法是..."
    ],
    'english': [
        r'I need to',
        r'I should',
        r"Let me",
        r"Let's",
        r'Now',
        r'First',
        r'Next',
        r'Then',
        r'I will',
        r"I'll",
        r'I can',
        r'I must',
        r'We should',
        r'We need to',
        r'We can',
        r'Start by',
        r'Begin by',
        r'Try to',
        r'Attempt to',
        r'Going to',
        r'Additionally',
        r'Furthermore',
        r'Also',
        r'Immediately',
        r'Right now',
        r'Continue to',
        # 隐式意图（无主语）
        r'^Need to',  # "Need to restart..."
        r'^Should',  # "Should try..."
        r'^Can',  # "Can use..."
        r'^Best',  # "Best approach is..."
        r'^Better to',  # "Better to..."
        r'^Recommend',  # "Recommend adding..."
    ]
}

# ============================================================================
# 行动动词模式
# ============================================================================
ACTION_PATTERNS = {
    'chinese': [
        r'读取|查看|检查|看看',
        r'搜索|查找|找到',
        r'修改|更新|改',
        r'分析|理解',
        r'创建|新建',
        r'总结|归纳|统计|整理',  # V4: 新增整理
        r'继续查找',
        r'运行|执行|调用',
        r'调试|测试|验证|确认',
        r'提取|获取|筛选|过滤',
        r'添加|插入|删除|移除|替换',
        r'打印|输出|显示|展示',
        r'探索|研究|观察|监听',
        r'列举|枚举|遍历|扫描|列出',  # V4: 新增列出
        r'比较|对比',
        r'完成|实现|实施',
        r'修正|修复|解决',
        r'告诉|通知|解释|说明',
        r'使用|应用|采用|用',
        r'配置|设置|调整',
        r'重启|重新加载|刷新',
        r'清理|清除|清空',
        r'保存|写入|记录',
        r'加载|导入|引入',
        r'优化|改进|提升',
        r'抑制|禁用|启用',
        r'尝试|试试|试验',  # V4: 新增尝试
        r'推送|提交|拉取',  # V4: 新增git相关
        r'减少|增加|调整',  # V4.1: 新增调整性动作
        r'解析|编译|构建',  # V4.1: 新增技术性动作
    ],
    'english': [
        r'read|check|view|examine',
        r'search|find|look for|grep',
        r'modify|update|change|edit',
        r'analyze|understand|figure out',
        r'create|make|build',
        r'summarize',
        r'run|execute|call|invoke',
        r'debug|test|verify|validate|confirm',
        r'extract|fetch|filter|get|obtain|retrieve',
        r'add|insert|delete|remove|replace|append',
        r'print|output|display|show|render',
        r'explore|investigate|observe|monitor|trace|track',
        r'list|enumerate|iterate|scan',
        r'compare',
        r'complete|finish|implement',
        r'fix|repair|resolve|solve',
        r'tell|notify|explain|describe',
        r'use|apply|utilize',
        r'configure|set|setup|adjust',
        r'restart|reload|refresh',
        r'clean|clear|cleanup',
        r'save|write|store|record',
        r'load|import|include',
        r'optimize|improve|enhance',
    ]
}

# ============================================================================
# 具体对象模式
# ============================================================================
CONCRETE_OBJECT_PATTERNS = [
    r'\w+\.(?:py|lua|cpp|h|hpp|json|md|txt|js|ts|tsx|jsx|yaml|yml|xml|cs|java|go|rs)',  # 文件名
    r'`[^`]+`',                                        # 反引号内容
    r'\w+Manager',                                     # Manager类
    r'\w+Controller',                                  # Controller类
    r'\w+Actor',                                       # Actor类（UE）
    r'\w+Component',                                   # Component类
    r'\w+Service',                                     # Service类
    r'\w+Handler',                                     # Handler类
    r'\w+Helper',                                      # Helper类
    r'\w+Utils?',                                      # Utils类
    r'\w+\(\s*\)',                                     # 函数调用
    r'\w+函数',                                        # 中文函数名
    r'\w+变量',                                        # 中文变量名
    r'\w+参数',                                        # 中文参数名
    r'\w+属性',                                        # 中文属性名
    r'配置表|数据表|映射表|字典',                      # 配置相关（中文）
    r'config|table|mapping|dictionary|struct',        # 配置相关（英文）
    r'codebase_search|grep|read_file|list_dir|run_terminal_cmd',  # 工具名称
    r'TODO|FIXME|BUG|ISSUE',                         # 任务标记
    r'directory|folder|path|file',                    # 文件系统对象
    r'database|schema|query|index',                   # 数据库对象
    r'API|endpoint|route|request',                    # API相关
]

# ============================================================================
# 惩罚模式（负面模式，降低置信度）
# ============================================================================
PENALTY_PATTERNS = {
    'pure_acknowledgment': {  # 纯确认语句 - 中等惩罚
        'description': '只有确认词，没有后续内容或弱意图',
        'patterns': [
            r'^(好的|OK|嗯|啊)[，。\s]*$',
            r'^(好的|OK|嗯|啊)[，。\s]+(?!(现在|接下来|然后|首先|我需要|我应该|让我))',
            r'^(Okay|Sure|Alright)[,.\s]*$',
            r'^(Okay|Sure|Alright)[,.\s]+(?!(now|next|then|first|I need|I should|let me))',
        ],
        'penalty': 0.2,
    },
    'weak_acknowledgment': {  # 弱确认 - 极低惩罚
        'description': '确认词+强意图或行动',
        'patterns': [
            r'^(好的|OK|嗯|啊)[，。\s]+(现在|接下来|然后|首先|我需要|我应该|让我)',
            r'^(Okay|Sure|Alright)[,.\s]+(now|next|then|first|I need|I should|let me)',
            # V3: 确认词+直接行动动词
            r'^(好的|OK|好了)[，。\s]+(推送|提交|创建|修改|添加|检查|运行|测试)',
            r'^(Okay|Sure)[,.\s]+(push|commit|create|modify|add|check|run|test)',
            # V3: 完成陈述+新行动模式
            r'^(好的|OK)[，。\s]+[^，。]{1,50}[。，]+(现在|接下来|然后)?(让我|我需要)',
            r'^(完美|很好|太好了)[，。！\s]+[^，。]{1,50}[。，]+(现在|接下来|让我|我需要)',
            # V3: 完成+新行动
            r'(完成|成功)了.*?[。，]+(现在|接下来|让我|我需要)',
        ],
        'penalty': 0.05,
    },
    'completion_with_action': {  # 完成陈述+新行动 - 无惩罚
        'description': '包含已完成陈述但明确有新行动',
        'patterns': [
            r'(已经|已|完成了|添加了|创建了|配置完成|更新了).*?[。！，]+\s*(现在|然后|接下来|需要|让我)',
            r'(successfully|already|completed).*?[.!,]+\s*(now|next|then|need|let)',
        ],
        'penalty': 0.0,
    },
    'pure_reflection': {  # 纯反思语句 - 高惩罚
        'description': '只有反思，没有具体对象或行动',
        'patterns': [
            r'^继续思考[。\s]*$',
            r'^继续分析[。\s]*$',
            r'^让我继续思考[。\s]*$',  # 无具体对象
            r'^让我继续分析[。\s]*$',
            r'^继续$',
            r'^(Keep|Continue) thinking\s*$',
            r'^(Keep|Continue) analyzing\s*$',
        ],
        'penalty': 0.35,
    },
    'weak_reflection': {  # 反思+具体对象 - 无惩罚
        'description': '反思但有明确对象或探索意图',
        'patterns': [
            # V4: 让我+各种动词（探索性决策）
            r'让我(继续)?(思考|分析|看|检查|理解|总结|尝试|试试|运行|创建|列出|整理|查看)',
            r'让我.*?(问题|方案|方法|逻辑|原因|文档|脚本|代码|文件|目录)',
            r'让我继续(思考|分析).*?(问题|方案|配置|代码|逻辑|原因|如何|为什么)',
            r'继续(思考|分析)[\s，,]+(.*?)(问题|方案|配置|代码|逻辑|原因)',
            r'(Let me|Let\'s) (continue )?(think|analyze|check|look at|understand|try|run|create|list|organize)',
            r'(Let me|Let\'s).*(problem|issue|code|logic|file|directory|script)',
        ],
        'penalty': 0.0,
    },
    'pure_description': {  # 纯描述性开头 - 中惩罚
        'description': '纯描述，缺乏行动意图',
        'patterns': [
            r'^(这个|这是|该|此)(?!.*(需要|应该|让我|查找|搜索|分析|检查|获取|显示))',
            r'^(The |This |That |It |These |Those )(?!.*(need|should|let|search|find|analyze|check|get|show))',
            r'^(.*)(返回|是|为|就是)(一个|的|了)(.*)[。.]$',
        ],
        'penalty': 0.2,
    },
    'completion_status': {  # 完成状态陈述 - 高惩罚
        'description': '过去完成的陈述，不是决策',
        'patterns': [
            r'已经(成功|完成|添加|创建|修改|更新|配置|设置).*[。了,，]',
            r'(成功|完成|添加|创建|修改|配置)(了|好了)',
            r'(规则|文件|代码|配置)(已经|已)(成功|完成)',
            r'(successfully|already) (added|created|modified|configured|completed)',
            r'(has been|have been) (added|created|modified)',
        ],
        'penalty': 0.5,
    },
    'justification_explanation': {  # 辩解/解释陈述 - 中高惩罚
        'description': '解释性陈述，不是决策',
        'patterns': [
            r'^我的(修改|更改|代码|实现)(只是|仅仅|就是)',
            r'^(这|这些)(修改|更改|代码)(不会|没有)',
            r'^(My|The) (modification|change|code) (only|just|simply)',
            r'^(This|These) (won\'t|will not|doesn\'t|does not)',
        ],
        'penalty': 0.35,
    },
    'pure_summary': {  # 纯总结语句 - 低中惩罚
        'description': '总结而非决策',
        'patterns': [
            r'^总共\d+',
            r'^一共\d+',
            r'^共有\d+',
            r'^总结[：:]',
            r'^In total',
            r'^In summary',
            r'^To summarize',
        ],
        'penalty': 0.15,
    },
    'too_short_vague': {  # 过短且模糊 - 动态判断
        'description': '过短且无明确行动（在代码中动态判断）',
        'patterns': [
            # 动态在_calculate_confidence中判断
            # 只惩罚<15字符且无明确行动词的句子
        ],
        'penalty': 0.15,
    },
    'sentence_fragment': {  # 句子片段 - 中惩罚
        'description': '不完整的句子片段',
        'patterns': [
            r'^[，,]',  # 以逗号开头
            r'^(文件|配置|代码|clangd|函数|变量|参数|方法|类|模块)[，,]',
            r'^[a-zA-Z]+\s+(file|config|code|function|method|class)[，,]',
        ],
        'penalty': 0.25,
    },
}

# ============================================================================
# 置信度阈值
# ============================================================================
CONFIDENCE_THRESHOLD = 0.25  # V4.1: 从0.3降到0.25

# ============================================================================
# 置信度权重（各特征的权重）
# ============================================================================
CONFIDENCE_WEIGHTS = {
    'intent_verb': 0.3,          # 意图动词
    'action_verb': 0.25,         # 行动动词
    'concrete_object': 0.2,      # 具体对象
    'paragraph_break': 0.1,      # 段落分隔
    'appropriate_length': 0.1,   # 合适长度(10-200字符)
    'end_position': 0.05,        # 位于末尾(>60%)
    'intent_action_combo': 0.1,  # 意图+行动组合bonus
}

# ============================================================================
# 分句正则
# ============================================================================
SENTENCE_SPLIT_PATTERNS = {
    'chinese': r'[。！？：]+',  # V4.1: 添加冒号
    'english': r'(?<![a-zA-Z0-9])\.(?=\s+[A-Z\u4e00-\u9fff])|[!?](?:\s+|$)',
}

# ============================================================================
# 特殊提取优先级模式
# ============================================================================
PRIORITY_EXTRACTION_PATTERNS = {
    # V4: 最高优先级："现在/接下来+动词"
    'now_action': r'(现在|接下来|然后)\s*([需要|推送|提交|创建|检查|运行|修改|添加|测试|重启|配置|验证].*?)(?:[。！]|$)',
    
    # V3: "已完成 + 新行动"
    'completion_action': r'(已经|已|完成了|添加了|创建了|配置完成|更新了).*?[。！，：]+\s*(现在|然后|接下来|需要|让我|我需要|我会|我应该|推送|提交|创建|检查)(.+?)(?:[。！]|$)',
}

# ============================================================================
# 版本信息
# ============================================================================
CONFIG_VERSION = '4.1'
CONFIG_CHANGELOG = {
    '4.1': [
        '添加冒号到中文分句',
        '优化"让我"完整片段提取',
        '降低长度要求到>=4字符',
        '新增减少/增加/解析等动词',
    ],
    '4.0': [
        '添加now_action优先提取',
        '扩展weak_reflection模式',
        '新增尝试/列出/整理等动词',
    ],
    '3.0': [
        '修复中文分句（反引号处理）',
        '新增completion_with_action',
        '扩展weak_acknowledgment',
        'too_short动态判断',
    ]
}

