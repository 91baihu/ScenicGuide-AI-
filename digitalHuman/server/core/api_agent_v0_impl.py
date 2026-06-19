# -*- coding: utf-8 -*-
'''
@File    :   agent_api_v0_impl.py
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


def save_agent_config(api_key: str, provider: str = "", base_url: str = "", model: str = "") -> Dict:
    """保存配置到 configs/user_config.json"""
    from digitalHuman.agent.scenic_guide_agent import LLM_PROVIDERS, DEFAULT_PROVIDER

    # 确定提供商
    provider = provider or DEFAULT_PROVIDER
    provider_cfg = LLM_PROVIDERS.get(provider, LLM_PROVIDERS[DEFAULT_PROVIDER])

    config = {
        "api_key": api_key or "",
        "provider": provider,
        "base_url": base_url or provider_cfg["base_url"],
        "model": model or provider_cfg["default_model"],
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


# ==================== 数字人配置持久化 ====================

DH_CONFIG_PATH = os.path.join(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
    "configs", "digital_human_config.json")

DEFAULT_DH_CONFIG = {
    "appearance": {
        "model": "HaruGreeter",
        "scale": 1.0,
        "position_x": 0,
        "position_y": 0,
        "lip_factor": 5.0,
    },
    "voice": {
        "engine": "default",
        "speed": 1.0,
        "pitch": 1.0,
        "volume": 1.0,
        "voice_name": "",
    },
    "clothing": {
        "style": "default",
        "color_primary": "#10b981",
        "color_secondary": "#0ea5e9",
        "accessories": [],
    },
    "personality": {
        "name": "景小游",
        "greeting": "你好！我是景小游，很高兴为你服务！",
        "system_prompt_suffix": "",
    },
}


def load_digital_human_config() -> Dict:
    """加载数字人配置"""
    if not os.path.exists(DH_CONFIG_PATH):
        return DEFAULT_DH_CONFIG.copy()
    try:
        with open(DH_CONFIG_PATH, 'r', encoding='utf-8') as f:
            saved = json.load(f)
        # 合并默认值（防止缺少新增字段）
        merged = DEFAULT_DH_CONFIG.copy()
        for key in merged:
            if key in saved:
                if isinstance(merged[key], dict):
                    merged[key] = {**merged[key], **saved[key]}
                else:
                    merged[key] = saved[key]
        return merged
    except Exception:
        return DEFAULT_DH_CONFIG.copy()


def save_digital_human_config(config_data: Dict) -> Dict:
    """保存数字人配置"""
    os.makedirs(os.path.dirname(DH_CONFIG_PATH), exist_ok=True)
    # 合并默认值
    merged = DEFAULT_DH_CONFIG.copy()
    for key in merged:
        if key in config_data:
            if isinstance(merged[key], dict):
                merged[key] = {**merged[key], **config_data[key]}
            else:
                merged[key] = config_data[key]
    with open(DH_CONFIG_PATH, 'w', encoding='utf-8') as f:
        json.dump(merged, f, ensure_ascii=False, indent=2)
    return {"status": "ok", "message": "数字人配置已保存"}
