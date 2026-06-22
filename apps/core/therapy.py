"""
jieba分词 + 阅读疗愈维度标签引擎
替代单一健康关键词，提供三维疗愈标签：
  - 焦虑舒缓 (anxiety_relief)
  - 睡眠改善 (sleep_improvement)
  - 怀旧疗愈 (nostalgia_therapy)
同时过滤营销类健康谣言关键词。
"""
import jieba
import re
from collections import Counter

# ====================== 疗愈维度词库 ======================

THERAPY_DIMENSIONS = {
    'anxiety_relief': {
        'label': '焦虑舒缓',
        'icon': '',
        'keywords': [
            # 核心词
            '焦虑', '紧张', '不安', '担忧', '恐慌', '恐惧', '害怕',
            '压力', '压抑', '烦躁', '心烦', '心神不宁', '坐立不安',
            # 舒缓方式
            '放松', '平静', '安心', '镇定', '宁神', '安神', '静心',
            '冥想', '正念', '深呼吸', '放松训练', '渐进式放松',
            '平和', '安宁', '安稳', '释然', '宽慰', '抚慰',
            # 情绪管理
            '情绪调节', '情绪管理', '心态平和', '心平气和',
            '坦然', '从容', '淡定', '豁达', '想开', '看开',
        ],
    },
    'sleep_improvement': {
        'label': '睡眠改善',
        'icon': '',
        'keywords': [
            # 睡眠问题
            '失眠', '入睡困难', '多梦', '易醒', '早醒', '浅睡',
            '睡眠不足', '熬夜', '睡眠障碍', '夜醒', '睡不好',
            '嗜睡', '昏沉', '困倦', '疲惫', '乏力', '没精神',
            # 改善方式
            '助眠', '安眠', '催眠', '入睡', '熟睡', '深度睡眠',
            '睡前', '就寝', '作息', '生物钟', '褪黑素',
            '睡眠质量', '好睡眠', '睡个好觉', '安心入睡',
            # 中医相关
            '心肾不交', '阴虚火旺', '养心安神', '酸枣仁',
        ],
    },
    'nostalgia_therapy': {
        'label': '怀旧疗愈',
        'icon': '',
        'keywords': [
            # 怀旧触发
            '回忆', '往事', '过去', '从前', '小时候', '当年', '年轻',
            '青春', '老照片', '故乡', '老家', '童年', '旧时光',
            '岁月', '光阴', '记忆', '怀念', '思念', '想念', '缅怀',
            '老歌', '老电影', '旧物', '老物件', '故人',
            # 情感
            '乡愁', '怀旧', '念旧', '情感寄托', '精神寄托',
            '温暖回忆', '美好时光', '难忘', '感慨', '追忆',
            # 疗愈方式
            '回忆疗法', '怀旧疗法', '生命回顾', '叙事疗法',
            '人生故事', '口述历史', '生命故事', '回忆录',
        ],
    },
}

# 扩展疗愈子维度（精细标签）
THERAPY_SUB_TAGS = {
    'music_healing': {'label': '音乐疗愈', 'keywords': ['音乐', '歌曲', '旋律', '歌唱', '合唱', '听歌', '乐器', '钢琴', '古筝']},
    'art_healing': {'label': '艺术疗愈', 'keywords': ['绘画', '书法', '手工', '园艺', '插花', '陶艺', '编织', '剪纸', '摄影']},
    'nature_healing': {'label': '自然疗愈', 'keywords': ['自然', '花园', '森林', '树木', '花草', '阳光', '鸟鸣', '散步', '户外']},
    'social_healing': {'label': '社交疗愈', 'keywords': ['陪伴', '交流', '聊天', '朋友', '家人', '聚会', '社区', '志愿者', '互助']},
    'reading_healing': {'label': '阅读疗愈', 'keywords': ['阅读疗法', '读书', '朗读', '共读', '诗歌', '散文', '文学', '朗诵']},
}


# ====================== 营销/谣言过滤词库 ======================

MARKETING_FILTER = [
    # 绝对化用语
    '特效', '神药', '根治', '治愈', '永不复发', '百分之百',
    '立竿见影', '药到病除', '一针见效', '三天见效', '七天痊愈',
    # 营销话术
    '限时抢购', '点击购买', '立即下单', '限时优惠', '最后一天',
    '名额有限', '免费领取', '转发', '分享到', '点赞',
    '加微信', '加QQ', '电话订购', '热线', '400',
    '权威认证', '央视推荐', '明星代言', '诺贝尔奖', '祖传秘方',
    # 谣言模式
    '震惊', '速看', '马上删', '紧急通知', '最新研究', '重大发现',
    '千万别', '一定要转', '不转不是', '所有人都',
    # 伪科学
    '排毒', '酸碱体质', '酸性体质', '碱性食物', '辟谷',
    '量子', '远红外', '磁疗', '能量', '纳米', '干细胞',
]

# 编译正则
MARKETING_RE = re.compile('|'.join(re.escape(k) for k in MARKETING_FILTER))


# ====================== 分词分析引擎 ======================

class TherapyTagger:
    """jieba 疗愈维度标签分析器"""

    def __init__(self):
        # 预加载疗愈词库到 jieba
        all_words = set()
        for dim in THERAPY_DIMENSIONS.values():
            for w in dim['keywords']:
                all_words.add(w)
                jieba.add_word(w, freq=10)
        for sub in THERAPY_SUB_TAGS.values():
            for w in sub['keywords']:
                all_words.add(w)
                jieba.add_word(w, freq=8)

    def analyze(self, text: str) -> dict:
        """
        分析文本，返回疗愈维度评分和建议标签
        返回格式:
        {
            'therapy_tags': ['焦虑舒缓', '睡眠改善'],
            'therapy_scores': {'anxiety_relief': 12, 'sleep_improvement': 8, ...},
            'sub_tags': ['音乐疗愈', '阅读疗愈'],
            'is_marketing': False,
            'marketing_hits': [],
            'top_keywords': ['焦虑', '失眠', ...],
            'readability': 'high' | 'medium' | 'low',
        }
        """
        if not text:
            return self._empty_result()

        # jieba 分词
        words = jieba.lcut(text)
        word_set = set(words)

        # 计算各维度得分
        scores = {}
        for dim_key, dim_data in THERAPY_DIMENSIONS.items():
            score = sum(1 for kw in dim_data['keywords'] if kw in text)
            scores[dim_key] = score

        # 子标签
        sub_tags = []
        for sub_key, sub_data in THERAPY_SUB_TAGS.items():
            if any(kw in text for kw in sub_data['keywords']):
                sub_tags.append(sub_data['label'])

        # 主标签（得分 > 2）
        main_tags = []
        for dim_key, dim_data in THERAPY_DIMENSIONS.items():
            if scores[dim_key] >= 2:
                main_tags.append(dim_data['label'])

        # 如果没有明显疗愈标签，取最高分
        if not main_tags:
            best = max(scores, key=scores.get)
            if scores[best] >= 1:
                main_tags.append(THERAPY_DIMENSIONS[best]['label'])

        # 营销/谣言检测
        marketing_hits = MARKETING_RE.findall(text)
        is_marketing = len(marketing_hits) >= 2

        # 高频疗愈关键词 Top 10
        therapy_words = []
        for dim_data in THERAPY_DIMENSIONS.values():
            therapy_words.extend(dim_data['keywords'])
        word_counter = Counter(w for w in words if w in therapy_words)
        top_keywords = [w for w, _ in word_counter.most_common(10)]

        # 可读性评估（根据文本长度和段落结构）
        readability = 'medium'
        if len(text) > 500 and text.count('\n') > 3:
            readability = 'high'
        elif len(text) < 100:
            readability = 'low'

        return {
            'therapy_tags': main_tags,
            'therapy_scores': {k: v for k, v in sorted(scores.items(), key=lambda x: -x[1]) if v > 0},
            'sub_tags': sub_tags,
            'is_marketing': is_marketing,
            'marketing_hits': marketing_hits[:10],
            'top_keywords': top_keywords,
            'readability': readability,
        }

    def _empty_result(self):
        return {
            'therapy_tags': [],
            'therapy_scores': {},
            'sub_tags': [],
            'is_marketing': False,
            'marketing_hits': [],
            'top_keywords': [],
            'readability': 'low',
        }

    def classify_article(self, title: str, content: str) -> dict:
        """对文章进行完整分类：疗愈标签 + 是否谣言 + 目标人群"""
        result = self.analyze(title + ' ' + content[:2000])

        # 判断目标人群
        elderly_kw = ['老年', '老人', '长者', '退休', '60岁', '高龄',
                      '高血压', '糖尿病', '冠心病', '养老', '晚年']
        audience = 'elderly' if any(k in title + content[:300] for k in elderly_kw) else 'all'

        return {**result, 'target_audience': audience}


# ====================== 书籍疗愈标签 ======================

BOOK_THERAPY_CATEGORIES = {
    'anxiety_relief': [
        '正念冥想入门', '焦虑缓解手册', '情绪自救', '心灵平静之书',
        '森田疗法', '认知行为治疗', '活在当下', '不焦虑的生活',
        '焦虑症的自救', '战胜焦虑', '心理自助', '放松与冥想',
    ],
    'sleep_improvement': [
        '睡眠革命', '失眠自我调理', '好睡眠100法', '睡出健康',
        '失眠的中医调理', '睡眠障碍临床诊疗', '安心入眠',
    ],
    'nostalgia_therapy': [
        '我们的年代', '记忆中的味道', '故乡的故事', '老照片里的时光',
        '生命故事访谈录', '人生回忆录写作指南', '岁月如歌',
    ],
}

# 全局单例
tagger = TherapyTagger()
