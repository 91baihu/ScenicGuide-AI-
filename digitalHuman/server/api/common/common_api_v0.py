# -*- coding: utf-8 -*-
'''
@File    :   common.py
'''

import time
from fastapi import APIRouter, WebSocket
from fastapi.responses import JSONResponse
from digitalHuman.server.ws import WebsocketManager
from digitalHuman.utils import logger

router = APIRouter(prefix="/common/v0")
wsManager = WebsocketManager()

# 服务启动时间
_start_time = time.time()

# ========================= 健康检查 ===========================
@router.get("/health", summary="Health Check")
def api_health():
    """健康检查端点"""
    from digitalHuman.engine import EnginePool
    from digitalHuman.agent import AgentPool

    uptime_seconds = int(time.time() - _start_time)
    hours = uptime_seconds // 3600
    minutes = (uptime_seconds % 3600) // 60
    seconds = uptime_seconds % 60

    # 检查各组件状态
    components = {}
    try:
        pool = EnginePool()
        components["engine_pool"] = "ok" if pool else "not initialized"
    except Exception:
        components["engine_pool"] = "error"

    try:
        pool = AgentPool()
        components["agent_pool"] = "ok" if pool else "not initialized"
    except Exception:
        components["agent_pool"] = "error"

    try:
        from services.scenic_rag import get_rag_service
        rag = get_rag_service()
        stats = rag.get_stats()
        components["rag_service"] = f"ok ({stats.get('total_chunks', 0)} chunks)"
    except Exception:
        components["rag_service"] = "disabled"

    return JSONResponse(content={
        "code": 0,
        "message": "success",
        "data": {
            "status": "healthy",
            "version": "v3.0.0",
            "uptime": f"{hours}h {minutes}m {seconds}s",
            "components": components
        }
    }, status_code=200)


# ========================= 心跳包 ===========================
@router.websocket("/heartbeat")
async def websocket_heartbeat(websocket: WebSocket):
    try:
        await wsManager.connect(websocket)
        while True:
            data = await websocket.receive_text()
            if data == "ping":
                await wsManager.sendMessage("pong", websocket)
            else:
                # 暂不处理其它消息格式: 非探活则关闭接口
                await wsManager.sendMessage("Received unsupported message", websocket)
                wsManager.disconnect(websocket)
    except Exception as e:
        logger.error(f"[SERVER] websocket_heartbeat: {str(e)}")
        wsManager.disconnect(websocket)
