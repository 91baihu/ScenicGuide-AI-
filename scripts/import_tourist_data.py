# -*- coding: utf-8 -*-
"""
游客行为数据导入脚本
从 xlsx 文件读取游客行为数据并批量导入 SQLite 数据库。

用法：python scripts/import_tourist_data.py
"""

import os
import sys
import glob
import sqlite3

# 添加项目根目录到 sys.path
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PROJECT_ROOT)

DB_PATH = os.path.join(PROJECT_ROOT, "outputs", "conversations.db")

# 查找 xlsx 文件（处理中文路径编码问题）
XLSX_DIR = os.path.join(PROJECT_ROOT, "docs", "示范景区公开资料包")


def find_xlsx_file():
    """查找目录中的 xlsx 文件（排除临时文件）"""
    if not os.path.isdir(XLSX_DIR):
        print(f"[ERROR] 目录不存在: {XLSX_DIR}")
        return None
    for f in os.listdir(XLSX_DIR):
        if f.endswith(".xlsx") and not f.startswith("~"):
            return os.path.join(XLSX_DIR, f)
    print(f"[ERROR] 未找到 xlsx 文件: {XLSX_DIR}")
    return None


def read_xlsx_data(xlsx_path: str):
    """读取 xlsx 文件，返回行列表（不含 attraction_content）"""
    try:
        import openpyxl
    except ImportError:
        print("[ERROR] 需要安装 openpyxl: pip install openpyxl")
        sys.exit(1)

    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    ws = wb[wb.sheetnames[0]]

    rows = []
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True)):
        r = list(row)
        # 跳过空行
        if r[0] is None:
            continue
        rows.append({
            "tourist_id": str(r[0]),
            "age": int(r[2]) if r[2] else 0,
            "gender": str(r[3]) if r[3] else "",
            "attraction_name": str(r[4]) if r[4] else "",
            "attraction_type": str(r[6]) if r[6] else "",
            "visit_date": str(r[7])[:10] if r[7] else "",  # 取日期部分 YYYY-MM-DD
            "stay_duration": float(r[8]) if r[8] else 0,
            "ticket_cost": float(r[9]) if r[9] else 0,
            "food_cost": float(r[10]) if r[10] else 0,
            "shopping_cost": float(r[11]) if r[11] else 0,
            "transport_cost": float(r[12]) if r[12] else 0,
            "entertainment_cost": float(r[13]) if r[13] else 0,
            "total_cost": float(r[14]) if r[14] else 0,
            "group_size": int(r[15]) if r[15] else 1,
            "satisfaction": int(r[16]) if r[16] else 3,
        })

    wb.close()
    return rows


def init_table(conn: sqlite3.Connection):
    """确保表存在"""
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
    conn.commit()


def clear_existing(conn: sqlite3.Connection):
    """清空已有数据（可重复导入）"""
    cursor = conn.execute("SELECT COUNT(*) as count FROM tourist_behavior")
    count = cursor.fetchone()[0]
    if count > 0:
        print(f"[INFO] 清空已有数据: {count} 条")
        conn.execute("DELETE FROM tourist_behavior")
        conn.commit()


def batch_insert(conn: sqlite3.Connection, rows: list, batch_size: int = 1000):
    """分批插入数据"""
    total = len(rows)
    for start in range(0, total, batch_size):
        end = min(start + batch_size, total)
        batch = rows[start:end]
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
              r["group_size"], r["satisfaction"]) for r in batch]
        )
        conn.commit()
        print(f"[INFO] 已导入 {end}/{total} 条")


def verify(conn: sqlite3.Connection):
    """验证导入结果"""
    cursor = conn.execute("SELECT COUNT(*) FROM tourist_behavior")
    count = cursor.fetchone()[0]
    print(f"\n[OK] 导入完成！数据库中共有 {count} 条游客行为数据")
    print(f"[OK] 数据库路径: {DB_PATH}")

    # 显示简单统计
    row = conn.execute("""
        SELECT COUNT(DISTINCT tourist_id) as tourists,
               ROUND(AVG(total_cost), 2) as avg_cost,
               ROUND(AVG(satisfaction), 1) as avg_sat
        FROM tourist_behavior
    """).fetchone()
    print(f"[OK] 独立游客数: {row[0]}, 平均消费: {row[1]}, 平均满意度: {row[2]}")


def main():
    print("=" * 50)
    print("景小游 — 游客行为数据导入工具")
    print("=" * 50)

    # 1. 查找 xlsx 文件
    xlsx_path = find_xlsx_file()
    if not xlsx_path:
        sys.exit(1)
    print(f"[INFO] 数据文件: {xlsx_path}")

    # 2. 读取数据
    print("[INFO] 正在读取 xlsx 文件...")
    rows = read_xlsx_data(xlsx_path)
    print(f"[INFO] 读取到 {len(rows)} 条数据")

    if not rows:
        print("[WARN] 无数据可导入")
        sys.exit(0)

    # 3. 连接数据库
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)

    # 4. 初始化表
    init_table(conn)

    # 5. 清空已有数据
    clear_existing(conn)

    # 6. 批量插入
    print("[INFO] 正在导入数据...")
    batch_insert(conn, rows)

    # 7. 验证
    verify(conn)

    conn.close()


if __name__ == "__main__":
    main()
