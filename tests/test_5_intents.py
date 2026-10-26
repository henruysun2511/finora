# -*- coding: utf-8 -*-
import sys
import asyncio

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app.services.nlp.nlp_service import nlp_service

async def test_5_intents():
    print("==================================================================")
    print(" KIỂM TRA ĐẦY ĐỦ 5 NHÁNH INTENT THEO CHUẨN BACKEND FINORA_BE ")
    print("==================================================================")

    test_cases = [
        # Nhánh 1: add_transaction (Sinh giao dịch)
        ("ăn bát phở bò 45k", "add_transaction"),
        ("vừa nhận lương 15 triệu", "add_transaction"),
        ("chuyển khoản 200k tiền trọ", "add_transaction"),

        # Nhánh 2: query_spending (Truy vấn chi tiêu)
        ("tháng này tôi đã tiêu bao nhiêu tiền?", "query_spending"),
        ("xem báo cáo thống kê tuần này", "query_spending"),
        ("kiểm tra hạn mức ngân sách còn lại", "query_spending"),

        # Nhánh 3: chitchat (Tán gẫu / Xin lời khuyên)
        ("chào em, em là ai thế?", "chitchat"),
        ("cảm ơn bạn nhiều nhé!", "chitchat"),
        ("cho mình xin lời khuyên tiết kiệm tiền với", "chitchat"),

        # Nhánh 4: out_of_scope (Ngoài phạm vi tài chính)
        ("dự báo thời tiết ngày mai mưa hay nắng?", "out_of_scope"),
        ("viết cho tôi đoạn code python tính giai thừa", "out_of_scope"),
        ("giá bitcoin hôm nay bao nhiêu rồi?", "out_of_scope"),

        # Nhánh 5: intent_unclear (Không rõ ý định)
        ("???", "intent_unclear"),
        ("a", "intent_unclear"),
        ("...", "intent_unclear"),
    ]

    passed = 0
    for text, expected in test_cases:
        res = await nlp_service.classify_intent(text)
        actual = res.get("intent")
        conf = res.get("confidence", 0)
        status = "PASSED" if actual == expected else "FAILED"
        print(f"[{status}] '{text}' => {actual} (expected: {expected}, conf: {conf:.2f})")
        if actual == expected:
            passed += 1

    print("==================================================================")
    print(f" KẾT QUẢ: {passed}/{len(test_cases)} ca kiểm thử THÀNH CÔNG!")
    print("==================================================================")
    assert passed == len(test_cases), "Có ca kiểm thử Intent bị trượt!"

if __name__ == "__main__":
    asyncio.run(test_5_intents())
