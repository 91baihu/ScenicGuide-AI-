# -*- coding: utf-8 -*-
"""
ScenicGuideAgent — 景区导游智能体
在线模式: 系统角色 + 对话上下文 + 用户问题 → AI大模型原生回答
支持多LLM提供商切换 (DeepSeek/Qwen/智谱/Kimi/豆包)
支持上下文管理（5轮对话历史）
"""

import asyncio
from typing import AsyncGenerator, Dict
from collections import deque

from .builder import AGENTS
from .agentBase import BaseAgent
from digitalHuman.protocol import *
from digitalHuman.utils import logger
from digitalHuman.core import OpenaiLLM
from digitalHuman.utils.database import ConversationDB
from services.scenic_rag import get_rag_service

__all__ = ["ScenicGuideAgent"]

# ==================== LLM 提供商配置 ====================

LLM_PROVIDERS = {
    "DeepSeek": {
        "name": "DeepSeek",
        "base_url": "https://api.deepseek.com/v1",
        "default_model": "deepseek-v4-flash",
    },
    "Qwen": {
        "name": "Qwen",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "default_model": "qwen-plus",
    },
    "ZhipuGLM": {
        "name": "ZhipuGLM",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-4-flash",
    },
    "Kimi": {
        "name": "Kimi",
        "base_url": "https://api.moonshot.cn/v1",
        "default_model": "moonshot-v1-8k",
    },
    "Doubao": {
        "name": "Doubao",
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "default_model": "doubao-1.5-pro-32k",
    },
}

DEFAULT_PROVIDER = "DeepSeek"


@AGENTS.register("ScenicGuide")
class ScenicGuideAgent(BaseAgent):
    """景区导游智能体

    流程: 用户输入 → AI大模型原生回答 → 流式输出
    上下文: 保留最近5轮对话
    支持多LLM提供商: DeepSeek / Qwen / 智谱GLM / Kimi / 豆包
    """

    MAX_HISTORY = 5

    SYSTEM_PROMPT = (
        "你是景小游，一个专业又亲切的景区智能导游。"
        "用生动自然、热情友好的语气回答游客的所有问题，提供准确详细的旅游建议和信息。"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._conversations: Dict[str, deque] = {}
        self._llm_failures: Dict[str, int] = {}
        self._db = ConversationDB()
        self._rag = get_rag_service()
        self._rag_loaded = False

    def _get_history(self, conversation_id: str) -> deque:
        """获取对话历史，优先从内存读取，否则从数据库加载"""
        if conversation_id not in self._conversations:
            # 从数据库加载历史
            db_history = self._db.get_history(conversation_id, limit=self.MAX_HISTORY * 2)
            history = deque(maxlen=self.MAX_HISTORY * 2)
            for msg in db_history:
                role = ROLE_TYPE.USER if msg["role"] == "user" else ROLE_TYPE.ASSISTANT
                history.append(RoleMessage(role=role, content=msg["content"]))
            self._conversations[conversation_id] = history
        return self._conversations[conversation_id]

    async def run(
        self,
        user: UserDesc,
        input: TextMessage,
        streaming: bool = True,
        conversation_id: str = "",
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """景区导游主入口 — 调用AI大模型API，流式返回原生回答"""
        try:
            # 从服务端持久化配置加载 LLM 提供商信息
            API_KEY = ""
            API_URL = ""
            API_MODEL = ""
            provider_name = DEFAULT_PROVIDER

            try:
                from digitalHuman.server.core.api_agent_v0_impl import load_agent_config
                saved = load_agent_config()
                if saved.get("api_key") and saved["api_key"] != "":
                    API_KEY = saved["api_key"]
                if saved.get("provider") and saved["provider"] in LLM_PROVIDERS:
                    provider_name = saved["provider"]
                if saved.get("base_url"):
                    API_URL = saved["base_url"]
                if saved.get("model"):
                    API_MODEL = saved["model"]
            except Exception:
                pass

            # 使用提供商默认值填充未配置的字段
            provider_cfg = LLM_PROVIDERS.get(provider_name, LLM_PROVIDERS[DEFAULT_PROVIDER])
            if not API_URL:
                API_URL = provider_cfg["base_url"]
            if not API_MODEL:
                API_MODEL = provider_cfg["default_model"]

            # 检查 API Key 是否已配置
            if not API_KEY:
                error_msg = "请先在设置中配置 API Key 后再使用"
                logger.warning(f"[ScenicGuide] {error_msg}")
                yield eventStreamText(error_msg)
                yield eventStreamDone()
                return

            # 获取/创建 conversation_id
            if not conversation_id:
                conversation_id = await self.createConversation()
                yield eventStreamConversationId(conversation_id)

            # 确保数据库中有此会话记录
            self._db.create_conversation(conversation_id)

            query = input.data.strip()
            history = self._get_history(conversation_id)

            logger.info(f"[ScenicGuide] query={query[:60]}")

            # RAG 检索景区知识库（首次使用时异步加载文档，不阻塞事件循环）
            rag_context = ""
            try:
                if not self._rag_loaded:
                    await asyncio.get_event_loop().run_in_executor(
                        None, self._rag.load_documents
                    )
                    self._rag_loaded = True
                rag_results = self._rag.search(query, top_k=3)
                faq_answer = self._rag.search_by_faq(query)
                logger.info(f"[ScenicGuide] RAG: {len(rag_results)} results, FAQ={faq_answer is not None}")
                if faq_answer:
                    rag_context = f"\n\n以下是景区知识库的精确回答，请优先参考：\n{faq_answer}"
                elif rag_results:
                    context_parts = [r.content for r in rag_results]
                    rag_context = f"\n\n以下是景区知识库的相关信息，请结合这些内容回答用户问题：\n" + "\n---\n".join(context_parts)
            except Exception as rag_err:
                logger.warning(f"[ScenicGuide] RAG search failed: {rag_err}")

            # 构建消息
            system_content = self.SYSTEM_PROMPT + rag_context
            messages = [RoleMessage(role=ROLE_TYPE.SYSTEM, content=system_content)]
            for msg in history:
                messages.append(msg)
            messages.append(RoleMessage(role=ROLE_TYPE.USER, content=query))

            # 调试日志
            logger.info(f"[ScenicGuide] ===== Prompt (共{len(messages)}条消息) =====")
            for i, msg in enumerate(messages):
                logger.info(f"[ScenicGuide] [{i}] {msg.role}: {msg.content[:200]}")
            logger.info(f"[ScenicGuide] ===== API: {provider_name}({API_MODEL}) =====")

            # 调用大模型API
            thinkResponses = ""
            responses = ""

            try:
                async for chunk in OpenaiLLM.chat(
                    base_url=API_URL,
                    api_key=API_KEY,
                    model=API_MODEL,
                    messages=messages,
                    temperature=0.7,
                    max_tokens=2000,
                ):
                    if not chunk or len(chunk.choices) == 0:
                        continue
                    delta = chunk.choices[0].delta.model_dump()
                    if 'reasoning_content' in delta and delta['reasoning_content']:
                        thinkResponses += delta['reasoning_content']
                        yield eventStreamThink(delta['reasoning_content'])
                    elif 'content' in delta and delta['content']:
                        responses += delta['content']
                        yield eventStreamText(delta['content'])

                logger.info(f"[ScenicGuide] ===== 模型返回 ({len(responses)} chars) =====")
                logger.info(f"[ScenicGuide] {responses[:500]}")

                history.append(RoleMessage(role=ROLE_TYPE.USER, content=query))
                history.append(RoleMessage(role=ROLE_TYPE.ASSISTANT, content=responses))
                # 持久化到数据库
                self._db.add_message(conversation_id, "user", query)
                self._db.add_message(conversation_id, "assistant", responses)
                yield eventStreamDone()

            except Exception as llm_error:
                err_msg = str(llm_error)
                logger.error(f"[ScenicGuide] LLM API failed: {err_msg}")

                self._llm_failures[conversation_id] = self._llm_failures.get(conversation_id, 0) + 1
                fail_count = self._llm_failures[conversation_id]

                if fail_count >= 3:
                    error_reply = (
                        f"抱歉，大模型连接已连续失败{fail_count}次。\n"
                        f"建议检查API Key和网络连接。\n"
                        f"错误详情：{err_msg[:100]}"
                    )
                else:
                    error_reply = (
                        f"抱歉，大模型暂时不可用（第{fail_count}次失败）。\n"
                        f"请检查API Key和网络连接。\n"
                        f"（{err_msg[:80]}）"
                    )
                yield eventStreamText(error_reply)
                history.append(RoleMessage(role=ROLE_TYPE.USER, content=query))
                history.append(RoleMessage(role=ROLE_TYPE.ASSISTANT, content=error_reply))
                # 持久化到数据库
                self._db.add_message(conversation_id, "user", query)
                self._db.add_message(conversation_id, "assistant", error_reply)
                yield eventStreamDone()

        except Exception as e:
            logger.error(f"[ScenicGuideAgent] Exception: {e}", exc_info=True)
            yield eventStreamError(str(e))
