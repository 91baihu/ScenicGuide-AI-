# -*- coding: utf-8 -*-
"""
Analytics API 端点测试
"""

import pytest


class TestAnalyticsOverview:
    """测试 /analytics/v0/overview"""

    @pytest.mark.asyncio
    async def test_overview_returns_200(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/overview")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0

    @pytest.mark.asyncio
    async def test_overview_has_required_fields(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/overview")
        data = resp.json()
        assert "total_conversations" in data["data"]
        assert "total_messages" in data["data"]
        assert "avg_messages_per_conversation" in data["data"]
        assert "today_conversations" in data["data"]
        assert "today_messages" in data["data"]


class TestAnalyticsServiceVolume:
    """测试 /analytics/v0/service-volume"""

    @pytest.mark.asyncio
    async def test_volume_returns_200(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/service-volume")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert isinstance(data["data"], list)

    @pytest.mark.asyncio
    async def test_volume_accepts_days_param(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/service-volume?days=7")
        assert resp.status_code == 200


class TestAnalyticsTouristConcerns:
    """测试 /analytics/v0/tourist-concerns"""

    @pytest.mark.asyncio
    async def test_concerns_returns_200(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/tourist-concerns")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert isinstance(data["data"], list)


class TestAnalyticsHotQuestions:
    """测试 /analytics/v0/hot-questions"""

    @pytest.mark.asyncio
    async def test_hot_questions_returns_200(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/hot-questions")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0

    @pytest.mark.asyncio
    async def test_hot_questions_respects_limit(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/hot-questions?limit=5")
        data = resp.json()
        assert len(data["data"]) <= 5


class TestAnalyticsOther:
    """测试其他分析端点"""

    @pytest.mark.asyncio
    async def test_route_preferences(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/route-preferences")
        assert resp.status_code == 200
        assert resp.json()["code"] == 0

    @pytest.mark.asyncio
    async def test_consumption(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/consumption")
        assert resp.status_code == 200
        assert resp.json()["code"] == 0

    @pytest.mark.asyncio
    async def test_satisfaction(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/satisfaction")
        assert resp.status_code == 200
        data = resp.json()
        assert data["code"] == 0
        assert "avg_engagement_score" in data["data"]

    @pytest.mark.asyncio
    async def test_peak_hours(self, test_client):
        from httpx import AsyncClient, ASGITransport
        async with AsyncClient(transport=ASGITransport(app=test_client), base_url="http://test") as client:
            resp = await client.get("/adh/analytics/v0/peak-hours")
        assert resp.status_code == 200
        assert resp.json()["code"] == 0
