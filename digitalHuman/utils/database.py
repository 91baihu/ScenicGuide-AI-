# -*- coding: utf-8 -*-
"""
ConversationDB — 对话历史持久化存储
使用 SQLite，无需额外依赖
"""

import os
import sqlite3
from typing import List, Dict, Optional
from datetime import datetime
from digitalHuman.utils.logger import logger

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "outputs", "conversations.db")


class ConversationDB:
    """对话历史 SQLite 存储"""

    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        """初始化数据库表"""
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS conversations (
                    id TEXT PRIMARY KEY,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    conversation_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (conversation_id) REFERENCES conversations(id)
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_messages_conversation
                ON messages(conversation_id, id)
            """)
        logger.info(f"[DB] Database initialized at {self.db_path}")

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def create_conversation(self, conversation_id: str) -> str:
        """创建新会话"""
        with self._connect() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO conversations (id) VALUES (?)",
                (conversation_id,)
            )
        return conversation_id

    def add_message(self, conversation_id: str, role: str, content: str):
        """添加一条消息"""
        with self._connect() as conn:
            # 确保会话存在
            conn.execute(
                "INSERT OR IGNORE INTO conversations (id) VALUES (?)",
                (conversation_id,)
            )
            conn.execute(
                "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
                (conversation_id, role, content)
            )
            conn.execute(
                "UPDATE conversations SET updated_at = CURRENT_TIMESTAMP WHERE id = ?",
                (conversation_id,)
            )

    def get_history(self, conversation_id: str, limit: int = 10) -> List[Dict]:
        """获取会话历史（最近 limit 条）"""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT role, content, created_at FROM messages
                   WHERE conversation_id = ?
                   ORDER BY id DESC LIMIT ?""",
                (conversation_id, limit)
            ).fetchall()
        # 反转为时间正序
        return [{"role": r["role"], "content": r["content"], "created_at": r["created_at"]} for r in reversed(rows)]

    def list_conversations(self, limit: int = 50) -> List[Dict]:
        """列出最近的会话"""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT c.id, c.created_at, c.updated_at,
                          COUNT(m.id) as message_count
                   FROM conversations c
                   LEFT JOIN messages m ON c.id = m.conversation_id
                   GROUP BY c.id
                   ORDER BY c.updated_at DESC
                   LIMIT ?""",
                (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def delete_conversation(self, conversation_id: str) -> bool:
        """删除会话及其所有消息"""
        with self._connect() as conn:
            cursor = conn.execute("DELETE FROM messages WHERE conversation_id = ?", (conversation_id,))
            conn.execute("DELETE FROM conversations WHERE id = ?", (conversation_id,))
            return cursor.rowcount > 0

    def get_message_count(self, conversation_id: str) -> int:
        """获取会话消息数量"""
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) as count FROM messages WHERE conversation_id = ?",
                (conversation_id,)
            ).fetchone()
        return row["count"] if row else 0

    # ======================== 数据分析方法 ========================

    def get_total_conversations(self) -> int:
        """获取总会话数"""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) as count FROM conversations").fetchone()
        return row["count"] if row else 0

    def get_total_messages(self) -> int:
        """获取总消息数"""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) as count FROM messages").fetchone()
        return row["count"] if row else 0

    def get_today_messages(self) -> Dict[str, int]:
        """获取今日会话数和消息数"""
        today = datetime.now().strftime("%Y-%m-%d")
        with self._connect() as conn:
            conv_row = conn.execute(
                "SELECT COUNT(*) as count FROM conversations WHERE DATE(created_at) = ?",
                (today,)
            ).fetchone()
            msg_row = conn.execute(
                "SELECT COUNT(*) as count FROM messages WHERE DATE(created_at) = ?",
                (today,)
            ).fetchone()
        return {
            "today_conversations": conv_row["count"] if conv_row else 0,
            "today_messages": msg_row["count"] if msg_row else 0,
        }

    def get_messages_by_date(self, days: int = 30) -> List[Dict]:
        """按日期分组获取消息数和服务量趋势"""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT DATE(m.created_at) as date,
                          COUNT(DISTINCT m.conversation_id) as conversations,
                          COUNT(m.id) as messages
                   FROM messages m
                   WHERE m.created_at >= DATE('now', ?)
                   GROUP BY DATE(m.created_at)
                   ORDER BY date ASC""",
                (f"-{days} days",)
            ).fetchall()
        return [dict(r) for r in rows]

    def get_user_messages(self, limit: int = 1000) -> List[Dict]:
        """获取用户消息（用于话题分析）"""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT content, created_at FROM messages
                   WHERE role = 'user'
                   ORDER BY id DESC LIMIT ?""",
                (limit,)
            ).fetchall()
        return [dict(r) for r in rows]

    def get_conversations_by_hour(self) -> List[Dict]:
        """按小时分组统计会话分布（访问高峰）"""
        with self._connect() as conn:
            rows = conn.execute(
                """SELECT strftime('%H', created_at) as hour,
                          COUNT(*) as count
                   FROM conversations
                   GROUP BY hour
                   ORDER BY hour ASC"""
            ).fetchall()
        return [dict(r) for r in rows]

    def get_avg_messages_per_conversation(self) -> float:
        """获取每个会话的平均消息数"""
        total_conv = self.get_total_conversations()
        if total_conv == 0:
            return 0.0
        total_msg = self.get_total_messages()
        return round(total_msg / total_conv, 1)
