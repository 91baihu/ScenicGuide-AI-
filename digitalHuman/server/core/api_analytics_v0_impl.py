# -*- coding: utf-8 -*-
"""
Analytics API 实现层 — 数据分析与统计
"""

from typing import List, Dict
from collections import Counter
from digitalHuman.utils.database import ConversationDB
from digitalHuman.utils.logger import logger

# ======================== 游客关注点关键词词典 ========================

TOPIC_KEYWORDS = {
    "门票价格": ["门票", "票价", "多少钱", "价格", "收费", "优惠", "免费", "折扣"],
    "开放时间": ["时间", "几点", "开放", "关门", "营业", "闭园", "开园"],
    "交通路线": ["怎么去", "路线", "交通", "公交", "自驾", "停车", "地铁", "大巴"],
    "景点推荐": ["推荐", "值得", "好玩", "必去", "景点", "好看", "哪个"],
    "美食餐饮": ["吃", "餐厅", "美食", "小吃", "素斋", "饭店", "饿"],
    "住宿酒店": ["住", "酒店", "民宿", "住宿", "宾馆"],
    "表演活动": ["表演", "演出", "活动", "时间表", "节目", "schedule"],
    "亲子游览": ["孩子", "小孩", "亲子", "儿童", "带娃", "婴儿车"],
    "天气季节": ["天气", "下雨", "季节", "穿什么", "热", "冷", "防晒"],
    "祈福体验": ["祈福", "拜佛", "烧香", "许愿", "灵验", "功德"],
}

# 路线相关关键词
ROUTE_KEYWORDS = ["路线", "行程", "怎么玩", "游览", "顺序", "先去", "再去"]

# 消费相关类别
CONSUMPTION_KEYWORDS = {
    "餐饮消费": ["吃饭", "餐厅", "美食", "小吃", "素斋", "价格"],
    "门票消费": ["门票", "票价", "套票", "联票", "优惠"],
    "交通消费": ["停车", "打车", "公交", "大巴", "油费"],
    "纪念品消费": ["纪念品", "文创", "商店", "礼品", "特产"],
    "住宿消费": ["酒店", "民宿", "住宿", "房价"],
}


def _match_keywords(text: str, keywords: List[str]) -> bool:
    """检查文本是否包含关键词列表中的任意一个"""
    return any(kw in text for kw in keywords)


def analyze_tourist_concerns(user_messages: List[Dict]) -> List[Dict]:
    """
    分析游客关注点分布
    基于关键词词典统计各话题出现频率
    返回: [{"category": "门票价格", "count": 156, "percentage": 23.5}, ...]
    """
    if not user_messages:
        return []

    topic_counts = Counter()
    total_matched = 0

    for msg in user_messages:
        content = msg.get("content", "")
        matched = False
        for category, keywords in TOPIC_KEYWORDS.items():
            if _match_keywords(content, keywords):
                topic_counts[category] += 1
                matched = True
        if matched:
            total_matched += 1

    if total_matched == 0:
        return []

    # 按计数降序排列，计算百分比
    result = []
    for category, count in topic_counts.most_common():
        result.append({
            "category": category,
            "count": count,
            "percentage": round(count / total_matched * 100, 1),
        })

    return result


def analyze_hot_questions(user_messages: List[Dict], limit: int = 10) -> List[Dict]:
    """
    分析热门问答
    使用简单的文本相似度聚类，将相似问题分组
    返回: [{"question": "门票多少钱", "count": 45}, ...]
    """
    if not user_messages:
        return []

    # 提取所有用户问题
    questions = [msg.get("content", "").strip() for msg in user_messages if msg.get("content", "").strip()]
    if not questions:
        return []

    # 简单聚类：用前 N 个字符作为分组 key
    question_groups = Counter()
    representative = {}  # group_key -> representative question

    for q in questions:
        # 取前 20 个字符作为粗略分组 key
        key = q[:20]
        question_groups[key] += 1
        # 保留最短的作为代表性问题
        if key not in representative or len(q) < len(representative[key]):
            representative[key] = q

    # 按计数降序，取 top N
    result = []
    for key, count in question_groups.most_common(limit):
        result.append({
            "question": representative[key],
            "count": count,
        })

    return result


def analyze_route_preferences(user_messages: List[Dict]) -> List[Dict]:
    """
    分析路线偏好
    提取用户提到的路线和景点组合
    返回: [{"route": "灵山大佛-梵宫-九龙灌浴", "count": 32}, ...]
    """
    if not user_messages:
        return []

    # 已知景点名称
    scenic_spots = [
        "灵山大佛", "梵宫", "九龙灌浴", "五印坛城", "祥符禅寺",
        "拈花湾", "五灯湖", "曼飞龙塔", "阿育王柱", "天下第一掌",
        "百子戏弥勒", "降魔浮雕", "万佛殿", "灵山梵宫", "五方五佛",
    ]

    route_mentions = Counter()

    for msg in user_messages:
        content = msg.get("content", "")
        # 检查是否是路线相关问题
        is_route = _match_keywords(content, ROUTE_KEYWORDS)
        # 提取提到的景点
        mentioned = [spot for spot in scenic_spots if spot in content]

        if is_route and len(mentioned) >= 2:
            route = "-".join(mentioned)
            route_mentions[route] += 1
        elif len(mentioned) >= 2:
            # 即使不是路线问题，提到多个景点也计入
            route = "-".join(mentioned)
            route_mentions[route] += 1

    result = []
    for route, count in route_mentions.most_common(10):
        result.append({"route": route, "count": count})

    return result


def analyze_satisfaction(conversations: List[Dict]) -> Dict:
    """
    分析满意度指标
    基于对话模式推断：参与度、完成率、回访率
    返回: {"avg_engagement_score": 7.8, "completion_rate": 0.85, "return_rate": 0.32}
    """
    if not conversations:
        return {"avg_engagement_score": 0, "completion_rate": 0, "return_rate": 0}

    total = len(conversations)
    msg_counts = [c.get("message_count", 0) for c in conversations]

    # 参与度：基于平均消息数，映射到 0-10 分
    avg_msgs = sum(msg_counts) / total if total > 0 else 0
    # 5 轮对话（10条消息）= 8 分，10 轮 = 10 分
    engagement_score = min(10, round(avg_msgs * 0.8, 1))

    # 完成率：消息数 >= 4 的会话视为"完成"（至少 2 轮对话）
    completed = sum(1 for mc in msg_counts if mc >= 4)
    completion_rate = round(completed / total, 2) if total > 0 else 0

    # 回访率：暂无用户标识，用会话时间分布估算
    # 消息数 >= 8 的高参与度用户占比作为代理指标
    high_engagement = sum(1 for mc in msg_counts if mc >= 8)
    return_rate = round(high_engagement / total, 2) if total > 0 else 0

    return {
        "avg_engagement_score": engagement_score,
        "completion_rate": completion_rate,
        "return_rate": return_rate,
    }


def analyze_consumption_topics(user_messages: List[Dict]) -> List[Dict]:
    """
    分析消费相关话题
    返回: [{"category": "餐饮消费", "mentions": 89}, ...]
    """
    if not user_messages:
        return []

    consumption_counts = Counter()

    for msg in user_messages:
        content = msg.get("content", "")
        for category, keywords in CONSUMPTION_KEYWORDS.items():
            if _match_keywords(content, keywords):
                consumption_counts[category] += 1

    result = []
    for category, count in consumption_counts.most_common():
        result.append({"category": category, "mentions": count})

    return result


# ======================== 聚合分析入口 ========================

def get_analytics_overview(db: ConversationDB) -> Dict:
    """获取分析总览数据"""
    total_conv = db.get_total_conversations()
    total_msg = db.get_total_messages()
    today = db.get_today_messages()
    avg_msgs = db.get_avg_messages_per_conversation()

    return {
        "total_conversations": total_conv,
        "total_messages": total_msg,
        "avg_messages_per_conversation": avg_msgs,
        "today_conversations": today["today_conversations"],
        "today_messages": today["today_messages"],
    }


def get_full_analytics(db: ConversationDB) -> Dict:
    """获取完整分析数据（用于一次性加载）"""
    user_messages = db.get_user_messages(limit=2000)
    conversations = db.list_conversations(limit=200)

    return {
        "overview": get_analytics_overview(db),
        "tourist_concerns": analyze_tourist_concerns(user_messages),
        "hot_questions": analyze_hot_questions(user_messages),
        "route_preferences": analyze_route_preferences(user_messages),
        "consumption": analyze_consumption_topics(user_messages),
        "satisfaction": analyze_satisfaction(conversations),
    }


# ======================== 游客行为数据分析 ========================

def get_tourist_overview(db: ConversationDB) -> Dict:
    """获取游客行为总览 KPI"""
    return db.get_tourist_overview()


def get_tourist_monthly_trend(db: ConversationDB) -> List[Dict]:
    """获取月度访问趋势"""
    return db.get_tourist_monthly_trend()


def get_tourist_attraction_popularity(db: ConversationDB, limit: int = 10) -> List[Dict]:
    """获取景点访问热度排名"""
    return db.get_tourist_attraction_popularity(limit)


def get_tourist_consumption_structure(db: ConversationDB) -> List[Dict]:
    """获取消费结构分析"""
    return db.get_tourist_consumption_structure()


def get_tourist_age_distribution(db: ConversationDB) -> List[Dict]:
    """获取年龄段分布"""
    return db.get_tourist_age_distribution()


def get_tourist_satisfaction_distribution(db: ConversationDB) -> List[Dict]:
    """获取满意度评分分布"""
    return db.get_tourist_satisfaction_distribution()
