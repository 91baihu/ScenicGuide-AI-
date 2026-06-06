#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
景小游 端到端测试套件
覆盖: 景区问答/推荐/闲聊/投诉 30题
验证: FAQ精确匹配、意图识别、响应延迟
运行: python test_e2e.py
"""

import sys, time, json
sys.path.insert(0, '.')

# ============================================================
#  Test Data: 30 questions covering 4 intent categories
# ============================================================
TEST_CASES = [
    # === QA (景区问答) - 15题 ===
    ("西湖在哪里", "qa"),
    ("雷峰塔门票多少钱", "qa"),
    ("怎么去西湖", "qa"),
    ("西湖有什么好吃的", "qa"),
    ("荷花什么时候开", "qa"),
    ("西湖适合带小孩吗", "qa"),
    ("三潭印月怎么去", "qa"),
    ("灵隐寺怎么去", "qa"),
    ("西湖十景是什么", "qa"),
    ("从杭州东站怎么去西湖", "qa"),
    ("西湖免费景点有哪些", "qa"),
    ("西湖水质怎么样", "qa"),
    ("西湖有导游服务吗", "qa"),
    ("西湖周边停车方便吗", "qa"),
    ("西湖可以带宠物吗", "qa"),

    # === RECOMMEND (推荐) - 5题 ===
    ("推荐一日游路线", "recommend"),
    ("哪里看日落最好", "recommend"),
    ("有什么值得去的景点", "recommend"),
    ("必吃的美食有哪些", "recommend"),
    ("推荐适合情侣的路线", "recommend"),

    # === CHAT (闲聊) - 5题 ===
    ("今天天气真好", "chat"),
    ("我昨天去了西湖很美", "chat"),
    ("谢谢你", "chat"),
    ("你叫什么名字", "chat"),
    ("这里好漂亮啊", "chat"),

    # === COMPLAINT (投诉) - 5题 ===
    ("太差了我要投诉", "complaint"),
    ("排队太久了受不了", "complaint"),
    ("这个景点太坑了", "complaint"),
    ("厕所太脏了我要举报", "complaint"),
    ("服务态度不好", "complaint"),
]


def run_tests():
    from services.scenic_rag import get_rag_service
    from digitalHuman.agent.scenic_guide_agent import ScenicGuideAgent, IntentType

    rag = get_rag_service()
    rag.load_documents()
    agent = ScenicGuideAgent.__new__(ScenicGuideAgent)

    print("=" * 70)
    print(" 景小游 ScenicGuide AI - 端到端测试报告")
    print("=" * 70)
    print(f" 测试时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f" 测试用例: {len(TEST_CASES)} 题")
    print()

    # ====== Test 1: FAQ exact match ======
    print("-" * 70)
    print(" 测试1: FAQ 精确匹配 (目标: 50对 100%命中)")
    print("-" * 70)

    faq_hits = 0
    for query, intent in TEST_CASES:
        if intent == "qa":
            result = rag.search_by_faq(query)
            if result:
                faq_hits += 1

    qa_count = sum(1 for _, i in TEST_CASES if i == "qa")
    print(f" 结果: {faq_hits}/{qa_count} QA问题命中FAQ ({100*faq_hits//qa_count}%)")
    print(f" 状态: {'PASS' if faq_hits >= qa_count * 0.9 else 'FAIL'}")

    # ====== Test 2: Intent recognition ======
    print()
    print("-" * 70)
    print(" 测试2: 意图识别准确率")
    print("-" * 70)

    intent_correct = 0
    intent_map = {"qa": IntentType.QA, "recommend": IntentType.RECOMMEND,
                  "chat": IntentType.CHAT, "complaint": IntentType.COMPLAINT}

    for query, expected in TEST_CASES:
        result = agent._classify_intent(query)
        ok = result == intent_map[expected]
        if ok:
            intent_correct += 1
        else:
            print(f"  [MISMATCH] '{query}' -> {result} (expected: {intent_map[expected]})")

    print(f" 结果: {intent_correct}/{len(TEST_CASES)} ({100*intent_correct//len(TEST_CASES)}%)")
    print(f" 状态: {'PASS' if intent_correct >= len(TEST_CASES) * 0.9 else 'FAIL'}")

    # ====== Test 3: RAG retrieval latency ======
    print()
    print("-" * 70)
    print(" 测试3: RAG 检索延迟 (目标: < 5秒)")
    print("-" * 70)

    latencies = []
    for query, intent in TEST_CASES:
        start = time.time()
        results = rag.search(query, top_k=3)
        elapsed = time.time() - start
        latencies.append(elapsed)

    avg_latency = sum(latencies) / len(latencies)
    max_latency = max(latencies)
    min_latency = min(latencies)
    print(f" 平均延迟: {avg_latency*1000:.1f}ms")
    print(f" 最大延迟: {max_latency*1000:.1f}ms")
    print(f" 最小延迟: {min_latency*1000:.1f}ms")
    print(f" 状态: {'PASS' if avg_latency < 5.0 else 'FAIL'}")

    # ====== Test 4: Response quality ======
    print()
    print("-" * 70)
    print(" 测试4: 回复质量检查")
    print("-" * 70)

    quality_pass = 0
    for query, intent in TEST_CASES:
        results = rag.search(query, top_k=1)
        has_result = len(results) > 0 and results[0].score > 0.1
        # FAQ match for QA questions
        faq = rag.search_by_faq(query) if intent == "qa" else None
        has_faq = faq is not None
        if has_result or has_faq:
            quality_pass += 1

    print(f" 结果: {quality_pass}/{len(TEST_CASES)} 问题有有效回复")
    print(f" 状态: {'PASS' if quality_pass >= len(TEST_CASES) * 0.9 else 'FAIL'}")

    # ====== Summary ======
    print()
    print("=" * 70)
    print(" 测试汇总")
    print("=" * 70)

    all_pass = (faq_hits >= qa_count * 0.9 and
                intent_correct >= len(TEST_CASES) * 0.9 and
                avg_latency < 5.0 and
                quality_pass >= len(TEST_CASES) * 0.9)

    results_table = [
        ("FAQ精确匹配", f"{faq_hits}/{qa_count}", faq_hits >= qa_count * 0.9),
        ("意图识别", f"{intent_correct}/{len(TEST_CASES)}", intent_correct >= len(TEST_CASES) * 0.9),
        ("检索延迟", f"{avg_latency*1000:.0f}ms", avg_latency < 5.0),
        ("回复质量", f"{quality_pass}/{len(TEST_CASES)}", quality_pass >= len(TEST_CASES) * 0.9),
    ]

    for name, value, ok in results_table:
        status = "PASS" if ok else "FAIL"
        print(f"  {name:12s}  {value:12s}  {status}")

    print()
    print(f"  总评: {'ALL PASS' if all_pass else '部分未通过 - 需修复'}")
    print("=" * 70)


if __name__ == '__main__':
    run_tests()
