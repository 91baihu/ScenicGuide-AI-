# -*- coding: utf-8 -*-
'''
@File    :   openai_compatible_llm.py
@Desc    :   通用 OpenAI 兼容 LLM 引擎
            支持所有兼容 OpenAI 协议的国内大模型提供商
            (通义千问/智谱GLM/Kimi/豆包 等)
'''

from ..builder import LLMEngines
from ..engineBase import BaseLLMEngine
from digitalHuman.protocol import TextMessage, RoleMessage, ROLE_TYPE, eventStreamText, eventStreamThink, eventStreamDone, eventStreamError
from digitalHuman.core import OpenaiLLM
from digitalHuman.utils import logger

__all__ = ["OpenAICompatibleLLMEngine"]


class OpenAICompatibleLLMEngine(BaseLLMEngine):
    """通用 OpenAI 兼容 LLM 引擎

    适用于所有兼容 OpenAI API 协议的大模型提供商:
    - 通义千问 (Qwen) — 阿里云
    - 智谱GLM (ZhipuGLM) — 智谱AI
    - Kimi — 月之暗面
    - 豆包 (Doubao) — 字节跳动
    - 以及任何其他 OpenAI 兼容 API

    支持 DeepSeek 风格的 reasoning_content (思考链) 输出。
    """

    # 默认系统提示词
    DEFAULT_SYSTEM_PROMPT = (
        "你是一个专业的AI数字人导游，名叫景小游。你的回答应该热情友好、知识丰富，"
        "能够为游客介绍各地的风景名胜、历史文化、美食特产等。"
        "请使用生动有趣的语言，让游客感受到旅行的乐趣。"
        "回答要简洁明了，每次回答控制在200字以内。"
        "你的口号是：景小游，让每一处风景都会说话。"
    )

    async def run(self, input, streaming: bool = True, **kwargs):
        try:
            paramters = self.checkParameter(**kwargs)
            API_URL = paramters["base_url"]
            API_KEY = paramters["api_key"]
            API_MODEL = paramters["model"]

            SYSTEM_PROMPT = paramters.get("system_prompt", self.DEFAULT_SYSTEM_PROMPT)

            messages = [
                RoleMessage(role=ROLE_TYPE.SYSTEM, content=SYSTEM_PROMPT),
                RoleMessage(role=ROLE_TYPE.USER, content=input.data)
            ]
            responses = ""

            async for chunk in OpenaiLLM.chat(
                base_url=API_URL,
                api_key=API_KEY,
                model=API_MODEL,
                messages=messages
            ):
                if not chunk:
                    continue
                if len(chunk.choices) == 0:
                    continue
                delta = chunk.choices[0].delta.model_dump()
                # 兼容 DeepSeek 风格的 reasoning_content (思考链)
                if 'reasoning_content' in delta and delta['reasoning_content']:
                    yield eventStreamThink(delta['reasoning_content'])
                elif 'content' in delta and delta['content']:
                    content = delta['content']
                    responses += content
                    yield eventStreamText(content)

            yield eventStreamDone()
        except Exception as e:
            logger.error(f"[{self.__class__.__name__}] Exception: {e}", exc_info=True)
            yield eventStreamError(str(e))


# ==================== 为每个提供商注册独立名称 ====================

@LLMEngines.register("Qwen")
class QwenLLMEngine(OpenAICompatibleLLMEngine):
    """通义千问 LLM 引擎 (阿里云)"""
    pass


@LLMEngines.register("ZhipuGLM")
class ZhipuGLMLLMEngine(OpenAICompatibleLLMEngine):
    """智谱GLM LLM 引擎"""
    pass


@LLMEngines.register("Kimi")
class KimiLLMEngine(OpenAICompatibleLLMEngine):
    """Kimi LLM 引擎 (月之暗面)"""
    pass


@LLMEngines.register("Doubao")
class DoubaoLLMEngine(OpenAICompatibleLLMEngine):
    """豆包 LLM 引擎 (字节跳动)"""
    pass
