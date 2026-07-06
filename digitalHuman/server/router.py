# -*- coding: utf-8 -*-
'''
@File    :   api.py
'''

from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from digitalHuman.server.api.common.common_api_v0 import router as commonRouter
from digitalHuman.server.api.asr.asr_api_v0 import router as asrRouter
from digitalHuman.server.api.tts.tts_api_v0 import router as ttsRouter
from digitalHuman.server.api.llm.llm_api_v0 import router as llmRouter
from digitalHuman.server.api.agent.agent_api_v0 import router as agentRouter
from digitalHuman.server.api.rag.rag_api_v0 import router as ragRouter
from digitalHuman.server.api.analytics.analytics_api_v0 import router as analyticsRouter
from digitalHuman.utils import config, logger
from digitalHuman.engine import EnginePool
from digitalHuman.agent import AgentPool

# Rate Limiting
try:
    from slowapi import Limiter, _rate_limit_exceeded_handler
    from slowapi.util import get_remote_address
    from slowapi.errors import RateLimitExceeded
    limiter = Limiter(key_func=get_remote_address, default_limits=["60/minute"])
    SLOWAPI_AVAILABLE = True
except ImportError:
    limiter = None
    SLOWAPI_AVAILABLE = False


__all__ = ["app"]

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize engine and agent pools on startup."""
    logger.info("[Server] Initializing engine pool...")
    enginePool = EnginePool()
    enginePool.setup(config.SERVER.ENGINES)
    agentPool = AgentPool()
    agentPool.setup(config.SERVER.AGENTS)
    logger.info("[Server] Engine pool and agent pool initialized.")
    yield
    logger.info("[Server] Shutting down...")

app = FastAPI(
    title=config.COMMON.NAME,
    description=f"景小游 ScenicGuide AI — Digital Human Tour Guide System | {config.COMMON.NAME}",
    version=config.COMMON.VERSION,
    lifespan=lifespan,
)

# Rate Limiting 配置
if SLOWAPI_AVAILABLE and limiter:
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)
    logger.info(f"[Server] Rate limiter enabled: 60/minute default")
else:
    logger.warning("[Server] slowapi not installed, rate limiting disabled")

# 统一异常处理
from digitalHuman.server.exception_handler import global_exception_handler
app.add_exception_handler(RequestValidationError, global_exception_handler)
app.add_exception_handler(StarletteHTTPException, global_exception_handler)
app.add_exception_handler(Exception, global_exception_handler)
logger.info("[Server] Global exception handler registered")

CORS_ORIGINS = getattr(config.SERVER, 'CORS_ORIGINS', [
    "http://localhost:3000",
    "http://localhost:8880",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:8880",
    "http://0.0.0.0:3000",
    "http://0.0.0.0:8880",
])
logger.info(f"[Server] CORS origins: {CORS_ORIGINS}")

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GLOABLE_PREFIX = "/adh"
# 路由
app.include_router(commonRouter, prefix=GLOABLE_PREFIX, tags=["COMMON"])
app.include_router(asrRouter, prefix=GLOABLE_PREFIX, tags=["ASR"])
app.include_router(ttsRouter, prefix=GLOABLE_PREFIX, tags=["TTS"])
app.include_router(llmRouter, prefix=GLOABLE_PREFIX, tags=["LLM"])
app.include_router(agentRouter, prefix=GLOABLE_PREFIX, tags=["AGENT"])
app.include_router(ragRouter, prefix=GLOABLE_PREFIX, tags=["RAG"])
app.include_router(analyticsRouter, prefix=GLOABLE_PREFIX, tags=["ANALYTICS"])
