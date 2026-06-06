# -*- coding: utf-8 -*-
'''
@File    :   agent_api_v0_impl.py
@Author  :   一力辉
'''


from typing import List, Dict
from digitalHuman.agent import AgentPool
from digitalHuman.utils import config
from digitalHuman.protocol import *
from digitalHuman.server.models import AgentEngineInput

agentPool = AgentPool()

def get_agent_list() -> List[EngineDesc]:
    agents = agentPool.list()
    return [agentPool.get(agent).desc() for agent in agents]

def get_agent_default() -> EngineDesc:
    return agentPool.get(config.SERVER.AGENTS.DEFAULT).desc()

def get_agent_param(name: str) -> List[ParamDesc]:
    engine = agentPool.get(name)
    return engine.parameters()

async def create_agent_conversation(name: str, param: Dict) -> str:
    engine = agentPool.get(name)
    id = await engine.createConversation(**param)
    return id

def agent_infer_stream(user: UserDesc, items: AgentEngineInput):
    input = TextMessage(data=items.data)
    streamContent = agentPool.get(items.engine).run(input=input, user=user, streaming=True, conversation_id=items.conversation_id, **items.config)
    return streamContent

# ==================== 配置持久化 ====================

import os
import json

USER_CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))), "configs", "user_config.json")


def save_agent_config(api_key: str) -> Dict:
    """保存配置到 configs/user_config.json"""
    config = {
        "api_key": api_key or "sk-efc28db22ea548a7ad66b8709073a46f",
        "base_url": "https://api.deepseek.com/v1",
        "model": "deepseek-v4-flash",
    }
    os.makedirs(os.path.dirname(USER_CONFIG_PATH), exist_ok=True)
    with open(USER_CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    return {"status": "ok", "message": "配置已保存"}


def load_agent_config() -> Dict:
    """加载已保存的配置"""
    if not os.path.exists(USER_CONFIG_PATH):
        return {}
    try:
        with open(USER_CONFIG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return {}
