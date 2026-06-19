# -*- coding: utf-8 -*-
"""
pytest fixtures
"""

import os
import sys
import pytest

# 确保项目根目录在 sys.path 中
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture
def temp_dir(tmp_path):
    """临时目录 fixture"""
    return str(tmp_path)


@pytest.fixture
def rag_service(tmp_path):
    """RAG 服务 fixture（使用临时目录）"""
    from services.scenic_rag import ScenicRAGService

    knowledge_dir = str(tmp_path / "knowledge_base")
    persist_dir = str(tmp_path / "outputs" / "rag_db")
    os.makedirs(knowledge_dir, exist_ok=True)

    rag = ScenicRAGService(knowledge_dir=knowledge_dir, persist_dir=persist_dir)
    # 跳过向量模型加载（测试环境无网络）
    rag._embedder_tried = True
    rag._embedding_available = False
    return rag


@pytest.fixture
def sample_knowledge(rag_service, tmp_path):
    """预填充知识库的 RAG 服务 fixture"""
    kb_dir = rag_service.knowledge_dir

    # 写入测试文档（内容需超过10字符才会被RAG索引）
    with open(os.path.join(kb_dir, "景点介绍.txt"), "w", encoding="utf-8") as f:
        f.write("灵山大佛位于江苏省无锡市太湖之滨，佛像高88米，是世界最高露天青铜释迦牟尼立像。\n")
        f.write("灵山梵宫建筑面积达72000平方米，内部汇集东阳木雕、琉璃、油画等多种传统工艺，被誉为东方卢浮宫。\n")
        f.write("九龙灌浴是景区标志性动态景观，总高27.2米，再现花开见佛九龙沐浴的祥瑞景象。\n")

    with open(os.path.join(kb_dir, "FAQ.txt"), "w", encoding="utf-8") as f:
        f.write("Q：灵山大佛有多高？\nA：灵山大佛高88米，含台基总高101.5米，是世界最高露天青铜佛像。\n")
        f.write("Q：门票多少钱？\nA：灵山胜境成人票210元，以景区官方公布为准，儿童老人可享优惠。\n")

    rag_service.load_documents(force_reload=True)
    return rag_service


@pytest.fixture
def test_client():
    """FastAPI TestClient fixture"""
    from httpx import AsyncClient, ASGITransport
    from digitalHuman.server.router import app

    return app


@pytest.fixture
def populated_db(tmp_path):
    """带测试数据的 ConversationDB fixture"""
    from digitalHuman.utils.database import ConversationDB

    db = ConversationDB(db_path=str(tmp_path / "test_analytics.db"))
    # 创建 10 个测试会话，每个有用户消息和助手回复
    for i in range(10):
        db.create_conversation(f"conv-{i}")
        db.add_message(f"conv-{i}", "user", f"灵山大佛门票多少钱？我想去祈福 {i}")
        db.add_message(f"conv-{i}", "assistant", f"灵山胜境成人票210元。 {i}")
    # 添加一些有不同关键词的消息
    db.create_conversation("conv-extra-1")
    db.add_message("conv-extra-1", "user", "推荐一下游览路线，怎么去梵宫？")
    db.add_message("conv-extra-1", "assistant", "推荐历史探秘路线，约6小时。")

    db.create_conversation("conv-extra-2")
    db.add_message("conv-extra-2", "user", "附近有什么好吃的餐厅吗？")
    db.add_message("conv-extra-2", "assistant", "景区内有素斋餐厅。")

    return db


@pytest.fixture
def dh_config_path(tmp_path):
    """临时数字人配置文件路径"""
    return str(tmp_path / "digital_human_config.json")
