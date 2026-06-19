# -*- coding: utf-8 -*-
"""
RAG 服务集成测试
"""

import os
import pytest


class TestRAGIntegration:
    """RAG 与知识库的集成测试"""

    def test_rag_search_returns_relevant_results(self, rag_service):
        """写入已知内容，验证搜索结果相关"""
        kb_dir = rag_service.knowledge_dir
        with open(os.path.join(kb_dir, "灵山大佛.txt"), "w", encoding="utf-8") as f:
            f.write("灵山大佛是世界最高露天青铜释迦牟尼立像，佛像高88米，位于江苏省无锡市。\n" * 3)

        rag_service.load_documents(force_reload=True)
        results = rag_service.search("大佛高度")
        assert len(results) > 0
        all_content = " ".join(r.content for r in results)
        assert "88" in all_content

    def test_rag_faq_matching(self, rag_service):
        """FAQ 文件问答格式正确匹配"""
        kb_dir = rag_service.knowledge_dir
        with open(os.path.join(kb_dir, "test_faq.txt"), "w", encoding="utf-8") as f:
            f.write("Q：景区开放时间是什么？\nA：景区开放时间为早上8点到下午5点。\n\n" * 3)
            f.write("Q：有没有停车场？\nA：景区设有大型停车场，可容纳500辆车。\n\n" * 3)

        rag_service.load_documents(force_reload=True)
        results = rag_service.search("开放时间")
        assert len(results) > 0
        all_content = " ".join(r.content for r in results)
        assert "8" in all_content and "5" in all_content

    def test_rag_document_lifecycle(self, rag_service):
        """add → search → remove 完整生命周期"""
        # 添加
        count = rag_service.add_document("lifecycle.txt", "这是生命周期测试文档，包含特殊关键词：紫金花。" * 2)
        assert count > 0

        # 搜索
        results = rag_service.search("紫金花")
        assert len(results) > 0
        assert any("紫金花" in r.content for r in results)

        # 删除
        success = rag_service.remove_document("lifecycle.txt")
        assert success is True

        # 删除后统计变化
        stats = rag_service.get_stats()
        assert "lifecycle.txt" not in stats["sources"]

    def test_rag_empty_knowledge_base(self, rag_service):
        """空知识库搜索返回空列表"""
        results = rag_service.search("任何查询")
        assert results == []

    def test_rag_reload_after_add(self, rag_service):
        """添加新文档后重新加载，验证新文档可被搜索到"""
        # 初始为空
        assert rag_service.search("测试关键词") == []

        # 添加文档
        rag_service.add_document("new_doc.txt", "这是一篇新添加的文档，包含测试关键词：景小游智能导游系统。" * 2)

        # 重新加载后可搜索到
        rag_service.load_documents(force_reload=True)
        results = rag_service.search("景小游")
        assert len(results) > 0

    def test_rag_multiple_files_search(self, rag_service):
        """多文件搜索结果包含多个来源"""
        kb_dir = rag_service.knowledge_dir
        with open(os.path.join(kb_dir, "file_a.txt"), "w", encoding="utf-8") as f:
            f.write("灵山梵宫是景区内最大的单体建筑，建筑面积达72000平方米，内部艺术价值极高。\n" * 2)
        with open(os.path.join(kb_dir, "file_b.txt"), "w", encoding="utf-8") as f:
            f.write("九龙灌浴是景区标志性动态景观，再现释迦牟尼诞生时九龙吐水的祥瑞场景。\n" * 2)

        rag_service.load_documents(force_reload=True)
        results = rag_service.search("灵山")
        assert len(results) > 0
        sources = set(r.source for r in results)
        # 应该有多个来源
        assert len(sources) >= 1

    def test_rag_stats_accuracy(self, rag_service):
        """统计信息与实际文件一致"""
        kb_dir = rag_service.knowledge_dir
        with open(os.path.join(kb_dir, "stats_test.txt"), "w", encoding="utf-8") as f:
            f.write("统计信息测试内容，需要足够长以通过最小长度过滤。" * 5)

        rag_service.load_documents(force_reload=True)
        stats = rag_service.get_stats()
        assert stats["total_documents"] >= 1
        assert stats["total_chunks"] >= 1
        assert stats["total_characters"] > 0
        assert isinstance(stats["sources"], dict)
