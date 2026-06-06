# -*- coding: utf-8 -*-
'''
@File    :   deepseek_llm.py
@Author  :   adapted for DeepSeek API
'''

from ..builder import LLMEngines
from ..engineBase import BaseLLMEngine
from digitalHuman.protocol import TextMessage, RoleMessage, ROLE_TYPE, eventStreamText, eventStreamThink, eventStreamDone, eventStreamError
from digitalHuman.core import OpenaiLLM
from digitalHuman.utils import logger

__all__ = ["DeepSeekLLMEngine"]


@LLMEngines.register("DeepSeek")
class DeepSeekLLMEngine(BaseLLMEngine):
    """DeepSeek LLM Engine - compatible with OpenAI API format.

    Supports DeepSeek models including:
    - deepseek-chat (general purpose)
    - deepseek-reasoner (with reasoning/think output)
    """
    async def run(self, input, streaming: bool = True, **kwargs):
        try:
            paramters = self.checkParameter(**kwargs)
            API_URL = paramters["base_url"]
            API_KEY = paramters["api_key"]
            API_MODEL = paramters["model"]

            # Build system prompt for tour guide role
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
            thinkResponses = ""
            responses = ""

            async for chunk in OpenaiLLM.chat(
                base_url=API_URL,
                api_key=API_KEY,
                model=API_MODEL,
                messages=messages
            ):
                if not chunk: continue
                if len(chunk.choices) == 0: continue
                delta = chunk.choices[0].delta.model_dump()
                # DeepSeek reasoner models return reasoning_content
                if 'reasoning_content' in delta and delta['reasoning_content']:
                    reasoning_content = delta['reasoning_content']
                    thinkResponses += reasoning_content
                    yield eventStreamThink(reasoning_content)
                elif 'content' in delta and delta['content']:
                    content = delta['content']
                    responses += content
                    yield eventStreamText(content)

            yield eventStreamDone()
        except Exception as e:
            logger.error(f"[DeepSeekLLMEngine] Exception: {e}", exc_info=True)
            yield eventStreamError(str(e))
