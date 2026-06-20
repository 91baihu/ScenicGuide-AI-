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
        self._init_tourist_table()
        logger.info(f"[DB] Database initialized at {self.db_path}")

    def _init_tourist_table(self):
        """初始化游客行为数据表"""
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tourist_behavior (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tourist_id TEXT NOT NULL,
                    age INTEGER,
                    gender TEXT,
                    attraction_name TEXT,
                    attraction_type TEXT,
                    visit_date TEXT,
                    stay_duration REAL,
                    ticket_cost REAL,
                    food_cost REAL,
                    shopping_cost REAL,
                    transport_cost REAL,
                    entertainment_cost REAL,
                    total_cost REAL,
                    group_size INTEGER,
                    satisfaction INTEGER
                )
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_tourist_visit_date
                ON tourist_behavior(visit_date)
            """)
            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_tourist_attraction
                ON tourist_behavior(attraction_name)
            """)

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

    # ======================== 游客行为数据方法 ========================

    def import_tourist_data(self, rows: List[Dict]) -> int:
        """批量导入游客行为数据，返回导入行数"""
        with self._connect() as conn:
            conn.executemany(
                """INSERT INTO tourist_behavior
                   (tourist_id, age, gender, attraction_name, attraction_type,
                    visit_date, stay_duration, ticket_cost, food_cost, shopping_cost,
                    transport_cost, entertainment_cost, total_cost, group_size, satisfaction)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                [(r["tourist_id"], r["age"], r["gender"], r["attraction_name"],
                  r["attraction_type"], r["visit_date"], r["stay_duration"],
                  r["ticket_cost"], r["food_cost"], r["shopping_cost"],
                  r["transport_cost"], r["entertainment_cost"], r["total_cost"],
                  r["group_size"], r["satisfaction"]) for r in rows]
            )
        return len(rows)

    def get_tourist_count(self) -> int:
        """获取游客行为数据总行数"""
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) as count FROM tourist_behavior").fetchone()
        return row["count"] if row else 0

    def get_tourist_overview(self) -> Dict:
        """游客总览 KPI"""
        with self._connect() as conn:
            row = conn.execute("""
                SELECT COUNT(DISTINCT tourist_id) as total_tourists,
                       ROUND(AVG(total_cost), 2) as avg_cost,
                       ROUND(AVG(stay_duration), 1) as avg_stay,
                       ROUND(AVG(satisfaction), 1) as avg_satisfaction,
                       ROUND(AVG(ticket_cost), 2) as avg_ticket,
                       ROUND(AVG(food_cost), 2) as avg_food
                FROM tourist_behavior
            """).fetchone()
        return dict(row) if row else {}

    def get_tourist_monthly_trend(self) -> List[Dict]:
        """按月统计访问量趋势"""
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT strftime('%Y-%m', visit_date) as month,
                       COUNT(*) as count
                FROM tourist_behavior
                GROUP BY month
                ORDER BY month ASC
            """).fetchall()
        return [dict(r) for r in rows]

    def get_tourist_attraction_popularity(self, limit: int = 10) -> List[Dict]:
        """景点访问热度排名"""
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT attraction_name as attraction, COUNT(*) as count
                FROM tourist_behavior
                GROUP BY attraction_name
                ORDER BY count DESC
                LIMIT ?
            """, (limit,)).fetchall()
        return [dict(r) for r in rows]

    def get_tourist_consumption_structure(self) -> List[Dict]:
        """消费结构分析 — 各类消费平均值"""
        with self._connect() as conn:
            row = conn.execute("""
                SELECT ROUND(AVG(ticket_cost), 2) as "门票",
                       ROUND(AVG(food_cost), 2) as "餐饮",
                       ROUND(AVG(shopping_cost), 2) as "购物",
                       ROUND(AVG(transport_cost), 2) as "交通",
                       ROUND(AVG(entertainment_cost), 2) as "娱乐"
                FROM tourist_behavior
            """).fetchone()
        if not row:
            return []
        return [{"category": k, "avg_cost": row[k]} for k in ["门票", "餐饮", "购物", "交通", "娱乐"]]

    def get_tourist_age_distribution(self) -> List[Dict]:
        """年龄段分布"""
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT
                    CASE
                        WHEN age < 25 THEN '18-24'
                        WHEN age < 35 THEN '25-34'
                        WHEN age < 45 THEN '35-44'
                        WHEN age < 55 THEN '45-54'
                        WHEN age < 65 THEN '55-64'
                        ELSE '65+'
                    END as age_range,
                    COUNT(*) as count
                FROM tourist_behavior
                GROUP BY age_range
                ORDER BY age_range
            """).fetchall()
        result = [dict(r) for r in rows]
        total = sum(r["count"] for r in result)
        for r in result:
            r["percentage"] = round(r["count"] / total * 100, 1) if total > 0 else 0
        return result

    def get_tourist_satisfaction_distribution(self) -> List[Dict]:
        """满意度评分分布"""
        with self._connect() as conn:
            rows = conn.execute("""
                SELECT satisfaction as score, COUNT(*) as count
                FROM tourist_behavior
                GROUP BY satisfaction
                ORDER BY satisfaction ASC
            """).fetchall()
        result = [dict(r) for r in rows]
        total = sum(r["count"] for r in result)
        for r in result:
            r["percentage"] = round(r["count"] / total * 100, 1) if total > 0 else 0
        return result
