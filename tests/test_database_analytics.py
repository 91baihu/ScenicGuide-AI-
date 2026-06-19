# -*- coding: utf-8 -*-
"""
数据库分析方法测试
"""

import os
import pytest
from digitalHuman.utils.database import ConversationDB


class TestDatabaseAnalytics:
    """测试 ConversationDB 新增的分析方法"""

    def test_get_total_conversations(self, populated_db):
        """测试获取总会话数"""
        total = populated_db.get_total_conversations()
        assert total == 12  # 10 + 2 extra

    def test_get_total_messages(self, populated_db):
        """测试获取总消息数"""
        total = populated_db.get_total_messages()
        assert total == 24  # 12 conversations * 2 messages each

    def test_get_today_messages(self, populated_db):
        """测试获取今日消息统计"""
        result = populated_db.get_today_messages()
        assert "today_conversations" in result
        assert "today_messages" in result
        assert isinstance(result["today_conversations"], int)
        assert isinstance(result["today_messages"], int)

    def test_get_messages_by_date(self, populated_db):
        """测试按日期分组消息"""
        result = populated_db.get_messages_by_date(days=7)
        assert isinstance(result, list)
        # 每条记录应有 date, conversations, messages 字段
        if len(result) > 0:
            assert "date" in result[0]
            assert "conversations" in result[0]
            assert "messages" in result[0]

    def test_get_user_messages(self, populated_db):
        """测试获取用户消息"""
        result = populated_db.get_user_messages(limit=100)
        assert isinstance(result, list)
        assert len(result) == 12  # 12 user messages
        # 每条应有 content 和 created_at
        assert "content" in result[0]
        assert "created_at" in result[0]

    def test_get_conversations_by_hour(self, populated_db):
        """测试按小时分组"""
        result = populated_db.get_conversations_by_hour()
        assert isinstance(result, list)
        if len(result) > 0:
            assert "hour" in result[0]
            assert "count" in result[0]

    def test_get_avg_messages_per_conversation(self, populated_db):
        """测试平均消息数计算"""
        avg = populated_db.get_avg_messages_per_conversation()
        assert isinstance(avg, float)
        assert avg == 2.0  # 24 messages / 12 conversations

    def test_empty_database(self, tmp_path):
        """测试空数据库"""
        db = ConversationDB(db_path=str(tmp_path / "empty.db"))
        assert db.get_total_conversations() == 0
        assert db.get_total_messages() == 0
        assert db.get_avg_messages_per_conversation() == 0.0
        assert db.get_messages_by_date() == []
        assert db.get_user_messages() == []
        assert db.get_conversations_by_hour() == []
        result = db.get_today_messages()
        assert result["today_conversations"] == 0
        assert result["today_messages"] == 0
