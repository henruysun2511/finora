# -*- coding: utf-8 -*-
import sys
import asyncio

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app.services.nlp.nlp_service import nlp_service
from app.services.llm.persona_service import persona_service

async def run_tests():
    print("==================================================================")
    print(" 1. KIỂM THỬ PHÂN LOẠI INTENT (5 NHÁNH CHUẨN BACKEND) ")
    print("==================================================================")
    r1 = await nlp_service.classify_intent("ăn bát phở bò 45k")
    print("  'ăn bát phở bò 45k' ->", r1)
    assert r1["intent"] == "add_transaction"

    r2 = await nlp_service.classify_intent("tháng này tôi đã tiêu bao nhiêu?")
    print("  'tháng này tôi đã tiêu bao nhiêu?' ->", r2)
    assert r2["intent"] == "query_spending"

    r3 = await nlp_service.classify_intent("chào em, chúc một ngày tốt lành")
    print("  'chào em, chúc một ngày tốt lành' ->", r3)
    assert r3["intent"] == "chitchat"

    r4 = await nlp_service.classify_intent("thời tiết hôm nay thế nào?")
    print("  'thời tiết hôm nay thế nào?' ->", r4)
    assert r4["intent"] == "out_of_scope"

    r5 = await nlp_service.classify_intent("???")
    print("  '???' ->", r5)
    assert r5["intent"] == "intent_unclear"

    print("\n==================================================================")
    print(" 2. KIỂM THỬ PHÂN LOẠI DANH MỤC (CATEGORY & CANDIDATES) ")
    print("==================================================================")
    c1 = await nlp_service.classify_category("phở bò gia truyền")
    print("  phở bò gia truyền ->", c1)
    assert c1["category"] == "Ăn uống"

    c2 = await nlp_service.classify_category("đổ xăng xe máy")
    print("  đổ xăng xe máy ->", c2)
    assert c2["category"] == "Di chuyển"

    c3 = await nlp_service.classify_category("mua áo sơ mi shopee")
    print("  mua áo sơ mi shopee ->", c3)
    assert c3["category"] == "Mua sắm"

    print("\n==================================================================")
    print(" 3. KIỂM THỬ 7 AI MASCOT CỦA FINORA ")
    print("==================================================================")
    mascots = ["ash", "penny", "sage", "nora", "jade", "ruby", "bellingham"]
    for m in mascots:
        res = await persona_service.generate_response({
            "mascot": m,
            "action": "chitchat",
            "balance": 1000000,
            "budget": 5000000
        })
        text = res.get("text")
        print(f"  [{m.upper()}] chitchat -> {text}")
        assert text and len(text) > 5

    # Test template phản ứng khi thâm hụt số dư
    res_ash_debt = await persona_service.generate_response({
        "mascot": "ash",
        "balance": 20000,
        "budget": 5000000,
        "amount": 70000,
        "category": "Ăn uống"
    })
    print(f"  [ASH Overbudget] -> {res_ash_debt.get('text')}")
    assert "text" in res_ash_debt

    res_ruby_luxury = await persona_service.generate_response({
        "mascot": "ruby",
        "action": "advice"
    })
    print(f"  [RUBY Advice] -> {res_ruby_luxury.get('text')}")
    assert "text" in res_ruby_luxury

    res_bellingham = await persona_service.generate_response({
        "mascot": "bellingham",
        "action": "chitchat"
    })
    print(f"  [BELLINGHAM] -> {res_bellingham.get('text')}")
    assert "text" in res_bellingham

    print("\n==================================================================")
    print(" 4. KIỂM THỬ DYNAMIC SYSTEM_PROMPT TỪ DATABASE (KHÔNG HARDCODE) ")
    print("==================================================================")
    db_system_prompt = (
        "Bạn là Linh vật thử nghiệm động được tải trực tiếp từ Database AssetTier. "
        "Mỗi câu trả lời luôn bắt đầu bằng cụm từ [TỪ_DATABASE]."
    )
    res_dynamic = await persona_service.generate_response({
        "mascot": "ash",
        "system_prompt": db_system_prompt,
        "text": "Xin chào, bạn được cấu hình từ đâu thế?",
        "balance": 500000
    })
    print(f"  [DYNAMIC PROMPT OUTPUT] -> {res_dynamic.get('text')}")
    assert "text" in res_dynamic
    assert len(res_dynamic["text"]) > 0

    print("\n==================================================================")
    print(" TẤT CẢ TEST ĐÃ VƯỢT QUA CHUẨN XÁC 100%! ")
    print("==================================================================")

if __name__ == "__main__":
    asyncio.run(run_tests())
