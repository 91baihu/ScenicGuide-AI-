# -*- coding: utf-8 -*-
"""
数字人配置 API 端点测试
"""

import os
import json
import pytest


@pytest.fixture(autouse=True)
def clean_dh_config():
    """每个测试前清理配置文件，确保测试隔离"""
    from digitalHuman.server.core.api_agent_v0_impl import DH_CONFIG_PATH
    if os.path.exists(DH_CONFIG_PATH):
        os.remove(DH_CONFIG_PATH)
    yield
    if os.path.exists(DH_CONFIG_PATH):
        os.remove(DH_CONFIG_PATH)


class TestDigitalHumanConfig:
    """测试数字人配置 API"""

    @pytest.mark.asyncio
    async def test_load_default_config(self, test_client):
        """测试加载默认配置（无文件时返回默认值）"""
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/agent/v0/digital-human/config")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        # 检查默认配置结构
        assert "appearance" in data["data"]
        assert "voice" in data["data"]
        assert "clothing" in data["data"]
        assert "personality" in data["data"]
        assert data["data"]["personality"]["name"] == "景小游"

    @pytest.mark.asyncio
    async def test_save_and_load_config(self, test_client):
        """测试保存后加载配置"""
        from httpx import AsyncClient, ASGITransport
        config = {
            "appearance": {"model": "Haru", "scale": 1.5},
            "voice": {"speed": 1.2},
            "personality": {"name": "小导游"},
        }
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            # 保存
            save_resp = await client.put("/adh/agent/v0/digital-human/config", json=config)
            assert save_resp.status_code == 200
            assert save_resp.json()["code"] == 0

            # 加载
            load_resp = await client.get("/adh/agent/v0/digital-human/config")
            data = load_resp.json()
            assert data["code"] == 0
            assert data["data"]["appearance"]["model"] == "Haru"
            assert data["data"]["appearance"]["scale"] == 1.5
            assert data["data"]["voice"]["speed"] == 1.2
            assert data["data"]["personality"]["name"] == "小导游"
            # 未修改的字段应保持默认值
            assert data["data"]["clothing"]["style"] == "default"

    @pytest.mark.asyncio
    async def test_partial_config_update(self, test_client):
        """测试部分配置更新"""
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            # 只更新 personality
            await client.put("/adh/agent/v0/digital-human/config", json={
                "personality": {"name": "测试导游"},
            })
            resp = await client.get("/adh/agent/v0/digital-human/config")
            data = resp.json()
            assert data["data"]["personality"]["name"] == "测试导游"
            # 其他字段应保持默认
            assert data["data"]["appearance"]["model"] == "HaruGreeter"
