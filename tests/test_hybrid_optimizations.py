# -*- coding: utf-8 -*-
import asyncio
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from app.services.nlp.pii_masker import mask_pii
from app.services.nlp.nlp_service import nlp_service
from app.services.ocr.parser import OCRParser


def test_pii_masker():
    sample = (
        "Chuyen khoan STK 19036123456789 tai Techcombank, "
        "SDT 0912345678, email user@example.com, "
        "CCCD 079099001234 an pho bo het 45000"
    )
    masked = mask_pii(sample)
    assert "19036123456789" not in masked
    assert "0912345678" not in masked
    assert "user@example.com" not in masked
    assert "079099001234" not in masked
    assert "45000" in masked, "Số tiền giao dịch không được phép bị che!"
    print("[PASS] PII Masker che đúng thông tin nhạy cảm và giữ nguyên số tiền")


def test_ocr_parser_row_grouping():
    mock_ocr_result = [[
        [[[10, 10], [100, 10], [100, 30], [10, 30]], ("Phở bò", 0.98)],
        [[[250, 12], [320, 12], [320, 31], [250, 31]], ("45.000đ", 0.97)],
        [[[10, 50], [120, 50], [120, 70], [10, 70]], ("Tổng cộng", 0.99)],
        [[[250, 51], [320, 51], [320, 71], [250, 71]], ("45.000đ", 0.99)],
    ]]
    parsed = OCRParser.parse(mock_ocr_result)
    lines = parsed.split("\n")
    assert len(lines) == 2, f"Expected 2 grouped rows, got {lines}"
    assert "Phở bò" in lines[0] and "45.000đ" in lines[0]
    assert "Tổng cộng" in lines[1] and "45.000đ" in lines[1]
    print("[PASS] OCRParser gom đúng các cột trên cùng 1 hàng ngang")


def _run_sync(coro):
    """Chạy coroutine không cần tạo socketpair của asyncio (tương thích sandbox)."""
    try:
        while True:
            coro.send(None)
    except StopIteration as stop:
        return stop.value


def test_local_unified_nlu():
    r1 = _run_sync(nlp_service.analyze_unified("Sáng nay ăn phở bò 45k", today="2026-11-27"))
    print("r1:", r1)
    assert r1["source"] == "local"
    assert r1["intent"] == "add_transaction"
    assert r1["category"] == "Ăn uống"
    assert r1["transaction"]["amount"] == 45000.0
    assert r1["transaction"]["type"] == "EXPENSE"
    assert r1["transaction"]["date"] == "2026-11-27"

    r2 = _run_sync(nlp_service.analyze_unified("1tr2 ăn lẩu chia 4 người", today="2026-11-27"))
    print("r2:", r2)
    assert r2["source"] == "local"
    assert r2["transaction"]["amount"] == 300000.0
    assert r2["category"] == "Ăn uống"

    r3 = _run_sync(nlp_service.analyze_unified("Vừa nhận lương 15 triệu", today="2026-11-27"))
    print("r3:", r3)
    assert r3["source"] == "local"
    assert r3["transaction"]["name"] == "Nhận lương"
    assert r3["transaction"]["amount"] == 15000000.0
    assert r3["transaction"]["type"] == "INCOME"

    r4 = _run_sync(nlp_service.analyze_unified("Tháng này tôi tiêu bao nhiêu tiền?"))
    print("r4:", r4)
    assert r4["source"] == "local"
    assert r4["intent"] == "query_spending"

    print("[PASS] Unified NLU xử lý local thành công cho các ca phổ biến (0ms, 0 LLM call)")


def test_local_stt_sync_pipeline():
    from types import SimpleNamespace
    from app.services.speech.stt_service import STTService

    svc = STTService()
    svc._local_available = True
    svc._local_model = SimpleNamespace(
        transcribe=lambda path, language="vi", beam_size=5, vad_filter=True, initial_prompt=None: (
            [SimpleNamespace(text="Vừa đổ xăng "), SimpleNamespace(text="hết 50 nghìn")],
            None,
        )
    )
    text = svc._transcribe_local_sync(b"fake-audio-bytes", "audio/webm;codecs=opus")
    assert text == "Vừa đổ xăng hết 50 nghìn"
    print("[PASS] Local STT xử lý file tạm và ghép transcript tiếng Việt chính xác")


if __name__ == "__main__":
    test_pii_masker()
    test_ocr_parser_row_grouping()
    test_local_unified_nlu()
    test_local_stt_sync_pipeline()
    print("ALL HYBRID OPTIMIZATION TESTS PASSED!")

