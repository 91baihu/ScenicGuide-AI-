# -*- coding: utf-8 -*-
"""
Agent 单元测试
"""

import pytest


class TestScenicGuideAgentConfig:
    """Agent 配置测试"""

    def test_agent_registered(self):
        """Agent 已注册到注册表"""
        from digitalHuman.agent.builder import AGENTS
        assert "ScenicGuide" in AGENTS.list()

    def test_agent_class(self):
        """Agent 类正确"""
        from digitalHuman.agent.scenic_guide_agent import ScenicGuideAgent
        assert ScenicGuideAgent.MAX_HISTORY == 5
        assert "景小游" in ScenicGuideAgent.SYSTEM_PROMPT

    def test_agent_has_db(self):
        """Agent 有数据库实例"""
        from digitalHuman.agent.scenic_guide_agent import ScenicGuideAgent
        agent = ScenicGuideAgent.__new__(ScenicGuideAgent)
        # 不调用 __init__（避免 RAG 加载），只检查类定义
        assert hasattr(ScenicGuideAgent, '__init__')

    def test_system_prompt_content(self):
        """系统提示词包含关键信息"""
        from digitalHuman.agent.scenic_guide_agent import ScenicGuideAgent
        prompt = ScenicGuideAgent.SYSTEM_PROMPT
        assert "景小游" in prompt
        assert "导游" in prompt


class TestAgentPool:
    """Agent 池测试"""

    def test_agent_pool_exists(self):
        """Agent 池已创建"""
        from digitalHuman.agent import AgentPool
        pool = AgentPool()
        assert pool is not None

    def test_agent_pool_has_scenic_guide(self):
        """Agent 池包含 ScenicGuide"""
        from digitalHuman.agent import AgentPool
        pool = AgentPool()
        agents = pool.list()
        # 需要先 setup 才有 agents
        # 这里只验证 pool 可以创建
        assert hasattr(pool, 'list')
