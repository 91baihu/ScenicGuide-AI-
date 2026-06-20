# -*- coding: utf-8 -*-
"""
数据分析 API — 管理后台数据可视化
"""

from fastapi import APIRouter, Query
from fastapi.responses import JSONResponse
from digitalHuman.server.reponse import Response
from digitalHuman.protocol import BaseResponse

router = APIRouter(prefix="/analytics/v0")


# ========================= 响应模型 ===========================

class AnalyticsOverviewResp(BaseResponse):
    data: dict = {}

class AnalyticsVolumeResp(BaseResponse):
    data: list = []

class AnalyticsConcernsResp(BaseResponse):
    data: list = []

class AnalyticsHotQuestionsResp(BaseResponse):
    data: list = []

class AnalyticsRoutesResp(BaseResponse):
    data: list = []

class AnalyticsConsumptionResp(BaseResponse):
    data: list = []

class AnalyticsSatisfactionResp(BaseResponse):
    data: dict = {}

class AnalyticsPeakHoursResp(BaseResponse):
    data: list = []


# ========================= 工具函数 ===========================

def _get_db():
    from digitalHuman.utils.database import ConversationDB
    return ConversationDB()


# ========================= 接口实现 ===========================

@router.get("/overview", response_model=AnalyticsOverviewResp, summary="获取数据总览")
def api_analytics_overview():
    """获取数据总览 KPI"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_analytics_overview
        response.data = get_analytics_overview(db)
        response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsOverviewResp), status_code=200)


@router.get("/service-volume", response_model=AnalyticsVolumeResp, summary="服务量趋势")
def api_analytics_service_volume(days: int = Query(default=30, ge=1, le=365)):
    """获取服务量趋势数据"""
    response = Response()
    try:
        db = _get_db()
        response.data = db.get_messages_by_date(days)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsVolumeResp), status_code=200)


@router.get("/tourist-concerns", response_model=AnalyticsConcernsResp, summary="游客关注点")
def api_analytics_tourist_concerns():
    """获取游客关注点分布"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import analyze_tourist_concerns
        user_messages = db.get_user_messages(limit=2000)
        response.data = analyze_tourist_concerns(user_messages)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsConcernsResp), status_code=200)


@router.get("/hot-questions", response_model=AnalyticsHotQuestionsResp, summary="热门问答")
def api_analytics_hot_questions(limit: int = Query(default=10, ge=1, le=50)):
    """获取热门问答 Top N"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import analyze_hot_questions
        user_messages = db.get_user_messages(limit=2000)
        response.data = analyze_hot_questions(user_messages, limit)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsHotQuestionsResp), status_code=200)


@router.get("/route-preferences", response_model=AnalyticsRoutesResp, summary="路线偏好")
def api_analytics_route_preferences():
    """获取路线偏好数据"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import analyze_route_preferences
        user_messages = db.get_user_messages(limit=2000)
        response.data = analyze_route_preferences(user_messages)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsRoutesResp), status_code=200)


@router.get("/consumption", response_model=AnalyticsConsumptionResp, summary="消费分析")
def api_analytics_consumption():
    """获取消费话题分析"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import analyze_consumption_topics
        user_messages = db.get_user_messages(limit=2000)
        response.data = analyze_consumption_topics(user_messages)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsConsumptionResp), status_code=200)


@router.get("/satisfaction", response_model=AnalyticsSatisfactionResp, summary="满意度分析")
def api_analytics_satisfaction():
    """获取满意度指标"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import analyze_satisfaction
        conversations = db.list_conversations(limit=200)
        response.data = analyze_satisfaction(conversations)
        response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsSatisfactionResp), status_code=200)


@router.get("/peak-hours", response_model=AnalyticsPeakHoursResp, summary="访问高峰")
def api_analytics_peak_hours():
    """获取访问高峰时段分布"""
    response = Response()
    try:
        db = _get_db()
        response.data = db.get_conversations_by_hour()
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(AnalyticsPeakHoursResp), status_code=200)


# ========================= 游客行为数据接口 ===========================

class TouristOverviewResp(BaseResponse):
    data: dict = {}

class TouristTrendResp(BaseResponse):
    data: list = []

class TouristAttractionsResp(BaseResponse):
    data: list = []

class TouristConsumptionResp(BaseResponse):
    data: list = []

class TouristAgeResp(BaseResponse):
    data: list = []

class TouristSatisfactionResp(BaseResponse):
    data: list = []


@router.get("/tourist-overview", response_model=TouristOverviewResp, summary="游客行为总览")
def api_tourist_overview():
    """获取游客行为总览 KPI"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_tourist_overview
        response.data = get_tourist_overview(db)
        response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(TouristOverviewResp), status_code=200)


@router.get("/tourist-monthly-trend", response_model=TouristTrendResp, summary="月度访问趋势")
def api_tourist_monthly_trend():
    """获取月度访问趋势"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_tourist_monthly_trend
        response.data = get_tourist_monthly_trend(db)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(TouristTrendResp), status_code=200)


@router.get("/tourist-attractions", response_model=TouristAttractionsResp, summary="景点热度排名")
def api_tourist_attractions():
    """获取景点访问热度排名"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_tourist_attraction_popularity
        response.data = get_tourist_attraction_popularity(db)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(TouristAttractionsResp), status_code=200)


@router.get("/tourist-consumption", response_model=TouristConsumptionResp, summary="消费结构分析")
def api_tourist_consumption():
    """获取消费结构分析"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_tourist_consumption_structure
        response.data = get_tourist_consumption_structure(db)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(TouristConsumptionResp), status_code=200)


@router.get("/tourist-age-distribution", response_model=TouristAgeResp, summary="年龄段分布")
def api_tourist_age_distribution():
    """获取年龄段分布"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_tourist_age_distribution
        response.data = get_tourist_age_distribution(db)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(TouristAgeResp), status_code=200)


@router.get("/tourist-satisfaction", response_model=TouristSatisfactionResp, summary="满意度分布")
def api_tourist_satisfaction():
    """获取满意度评分分布"""
    response = Response()
    try:
        db = _get_db()
        from digitalHuman.server.core.api_analytics_v0_impl import get_tourist_satisfaction_distribution
        response.data = get_tourist_satisfaction_distribution(db)
        response.ok("success")
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(TouristSatisfactionResp), status_code=200)
