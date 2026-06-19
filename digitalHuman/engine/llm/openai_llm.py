# -*- coding: utf-8 -*-
'''
@File    :   openai_llm.py
'''

from ..builder import LLMEngines
from ..engineBase import BaseLLMEngine
from digitalHuman.protocol import TextMessage, RoleMessage, ROLE_TYPE, eventStreamText, eventStreamThink, eventStreamDone, eventStreamError
from digitalHuman.core import OpenaiLLM
from digitalHuman.utils import logger

__all__ = ["OpenAILLMEngine"]


@LLMEngines.register("OpenAI")
class OpenAILLMEngine(BaseLLMEngine):
    """OpenAI LLM Engine - GPT 系列模型

    支持模型: gpt-4o, gpt-4o-mini, gpt-3.5-turbo
    兼容所有 OpenAI 协议的 API
    """
    async def run(self, input, streaming: bool = True, **kwargs):
        try:
            paramters = self.checkParameter(**kwargs)
            API_URL = paramters["base_url"]
            API_KEY = paramters["api_key"]
            API_MODEL = paramters["model"]

            SYSTEM_PROMPT = paramters.get("system_prompt",
                "你是一个专业的AI数字人导游，名叫景小游。你的回答应该热情友好、知识丰富，"
                "能够为游客介绍各地的风景名胜、历史文化、美食特产等。"
                "请使用生动有趣的语言，让游客感受到旅行的乐趣。"
                "回答要简洁明了，每次回答控制在200字以内。"
                "你的口号是：景小游，让每一处风景都会说话。")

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
                if 'content' in delta and delta['content']:
                    content = delta['content']
                    responses += content
                    yield eventStreamText(content)

            yield eventStreamDone()
        except Exception as e:
            logger.error(f"[OpenAILLMEngine] Exception: {e}", exc_info=True)
            yield eventStreamError(str(e))
