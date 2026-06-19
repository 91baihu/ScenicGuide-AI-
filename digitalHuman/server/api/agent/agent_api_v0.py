from typing import Dict
# -*- coding: utf-8 -*-
'''
@File    :   agentApi.py
'''

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel
from digitalHuman.utils import config
from digitalHuman.agent import AgentPool
from digitalHuman.server.reponse import Response, streamInteralError
from digitalHuman.server.header import HeaderInfo
from digitalHuman.server.models import *
from digitalHuman.server.core.api_agent_v0_impl import *

router = APIRouter(prefix="/agent/v0")
agentPool = AgentPool()


# ========================= 获取agent支持列表 ===========================
@router.get("/engine", response_model=EngineListResp, summary="Get Agent Engine List")
def api_get_agent_list():
    """
    获取agent支持引擎列表
    """
    response = Response()
    try:
        response.data = get_agent_list()
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(EngineListResp), status_code=200)

# ========================= 获取agent默认引擎 ===========================
@router.get("/engine/default", response_model=EngineDefaultResp, summary="Get Default Agent Engine")
def api_get_agent_default():
    """
    获取默认agent引擎
    """
    response = Response()
    try:
        response.data = get_agent_default()
    except Exception as e:
        response.data = ""
        response.error(str(e))
    return JSONResponse(content=response.validate(EngineDefaultResp), status_code=200)


# ========================= 获取agent引擎参数列表 ===========================
@router.get("/engine/{engine}", response_model=EngineParam, summary="Get Agent Engine Param")
def api_get_agent_param(engine: str):
    """
    获取agent引擎配置参数列表
    """
    response = Response()
    try:
        response.data = get_agent_param(engine)
    except Exception as e:
        response.data = []
        response.error(str(e))
    return JSONResponse(content=response.validate(EngineParam), status_code=200)

# ========================= 创建agent会话 ===========================
@router.post("/engine/{engine}", response_model=ConversationIdResp, summary="Create Agent Conversation")
async def api_create_agent_conversation(engine: str, item: ConversationInput):
    """
    创建agent会话
    """
    response = Response()
    try: 
        response.data = await create_agent_conversation(engine, item.data)
    except Exception as e:
        response.data = ""
        response.error(str(e))
    return JSONResponse(content=response.validate(ConversationIdResp), status_code=200)

# ========================= 执行agent引擎 ===========================
@router.post("/engine", summary="AI Agent Inference")
async def api_agent_infer(request: Request, header: HeaderInfo, items: AgentEngineInput):
    # Rate limiting
    try:
        from digitalHuman.server.router import limiter
        if limiter:
            await limiter.check_rate_limit(request, "20/minute")
    except Exception:
        pass
    if items.engine.lower() == "default":
        items.engine = config.SERVER.AGENTS.DEFAULT
    response = Response()
    try:
        streamContent = agent_infer_stream(header, items)
        return StreamingResponse(streamContent, media_type="text/event-stream")
    except Exception as e:
        response.error(str(e))
        return StreamingResponse(streamInteralError("Interal Error"), media_type="text/event-stream")

# ========================= 配置保存 ===========================

class ConfigSaveRequest(BaseModel):
    api_key: str = ""
    provider: str = ""
    base_url: str = ""
    model: str = ""

@router.post("/config/save", summary="保存Agent配置")
async def api_save_config(req: ConfigSaveRequest):
    """保存 Agent LLM 配置 (API Key / 提供商 / 模型)"""
    result = save_agent_config(
        api_key=req.api_key,
        provider=req.provider,
        base_url=req.base_url,
        model=req.model,
    )
    return JSONResponse(content=result, status_code=200)

@router.get("/config/load", summary="加载已保存的Agent配置")
def api_load_config():
    """加载已保存的 Agent 配置"""
    result = load_agent_config()
    return JSONResponse(content=result, status_code=200)


@router.get("/providers", summary="获取可用LLM提供商列表")
def api_get_providers():
    """获取所有可用的 LLM 提供商及其默认配置"""
    from digitalHuman.agent.scenic_guide_agent import LLM_PROVIDERS
    return JSONResponse(content={
        "code": 0,
        "message": "success",
        "data": list(LLM_PROVIDERS.values()),
    }, status_code=200)


# ========================= 数字人配置 ===========================

class DigitalHumanConfigResp(BaseResponse):
    data: dict = {}

class DigitalHumanConfigSaveRequest(BaseModel):
    appearance: dict = {}
    voice: dict = {}
    clothing: dict = {}
    personality: dict = {}

class DigitalHumanConfigSaveResp(BaseResponse):
    data: dict = {}

@router.get("/digital-human/config", response_model=DigitalHumanConfigResp, summary="加载数字人配置")
def api_load_digital_human_config():
    """加载数字人配置"""
    response = Response()
    try:
        response.data = load_digital_human_config()
        response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(DigitalHumanConfigResp), status_code=200)

@router.put("/digital-human/config", response_model=DigitalHumanConfigSaveResp, summary="保存数字人配置")
def api_save_digital_human_config(req: DigitalHumanConfigSaveRequest):
    """保存数字人配置"""
    response = Response()
    try:
        result = save_digital_human_config(req.model_dump())
        response.data = result
        response.ok("success")
    except Exception as e:
        response.data = {}
        response.error(str(e))
    return JSONResponse(content=response.validate(DigitalHumanConfigSaveResp), status_code=200)