# -*- coding: utf-8 -*-
"""
统一异常处理中间件
"""

from fastapi import Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
from digitalHuman.utils import logger
from digitalHuman.protocol import RESPONSE_CODE


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """全局异常处理器"""
    # 获取请求路径和方法
    path = request.url.path
    method = request.method
    request_id = request.headers.get("request-id", "unknown")

    if isinstance(exc, RequestValidationError):
        # Pydantic 校验错误
        errors = exc.errors()
        error_detail = "; ".join([f"{e.get('loc', ['?'])[-1]}: {e.get('msg', '')}" for e in errors[:3]])
        logger.warning(f"[ExceptionHandler] Validation error: {method} {path} | {error_detail}")
        return JSONResponse(
            status_code=422,
            content={
                "code": RESPONSE_CODE.ERROR,
                "message": f"请求参数校验失败: {error_detail}",
                "data": None
            }
        )

    if isinstance(exc, StarletteHTTPException):
        # HTTP 异常（404、405 等）
        logger.warning(f"[ExceptionHandler] HTTP {exc.status_code}: {method} {path}")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "code": RESPONSE_CODE.ERROR,
                "message": exc.detail or f"HTTP {exc.status_code}",
                "data": None
            }
        )

    # 未知异常
    logger.error(f"[ExceptionHandler] Unhandled error: {method} {path} | {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "code": RESPONSE_CODE.ERROR,
            "message": "服务器内部错误，请稍后重试",
            "data": None
        }
    )
