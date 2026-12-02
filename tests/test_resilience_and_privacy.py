# -*- coding: utf-8 -*-
import asyncio
import io
import os
import sys
import time
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from PIL import Image

from app.core.config import settings
from app.core.resilience import EngineCircuitBreaker, TTLCache, parse_structured_json
from app.schemas.response.receipt import ReceiptParseResponse
from app.services.llm.gemini_svc import GeminiClient
from app.services.nlp.pii_masker import mask_pii
from app.services.ocr.image_preprocess import optimize_receipt_image
from app.services.ocr.ocr_unified_service import OCRUnifiedService
from app.services.speech.stt_service import STTService


def test_pii_masker_credit_and_financial_data():
    sample = (
        "Thanh toan the tin dung 4111222233334444 va 9704-1234-5678-9012, "
        "CVV 842, OTP 591204, hop dong vay HD-2026-99881, ma CIC CIC99887766, "
        "STK 19036123456789, CCCD 079099001234, SDT 0912345678, email a@b.vn "
        "an pho bo het 45000 va mua do 200.000đ tong 15 triệu"
    )
    masked = mask_pii(sample)
    for secret in [
        "4111222233334444",
        "9704-1234-5678-9012",
        "842",
        "591204",
        "HD-2026-99881",
        "CIC99887766",
        "19036123456789",
        "079099001234",
        "0912345678",
        "a@b.vn",
    ]:
        assert secret not in masked, f"Sensitive value leaked: {secret} in {masked}"

    # Amounts must stay intact
    assert "45000" in masked
    assert "200.000đ" in masked
    assert "15 triệu" in masked
    print("[PASS] Upgraded PII Masker shields credit/card/OTP/CIC/STK while keeping amounts")


def test_parse_structured_json_resilience():
    fenced = """Here is the receipt:
```json
{
  "merchant_name": "Highlands Coffee",
  "items": [{"name": "Phin Sua Da", "quantity": "2", "unit_price": "39.000đ", "total": "78.000"}],
  "subtotal": "78.000",
  "tax": null,
  "total_amount": "78.000đ",
  "date": "2026-12-02",
}
```
"""
    parsed = parse_structured_json(fenced, ReceiptParseResponse)
    assert parsed.merchant_name == "Highlands Coffee"
    assert parsed.total_amount == 78000.0
    assert len(parsed.items) == 1
    assert parsed.items[0].quantity == 2.0
    assert parsed.items[0].unit_price == 39000.0

    try:
        parse_structured_json("", ReceiptParseResponse)
        assert False, "Empty text should raise ValueError"
    except ValueError:
        pass
    print("[PASS] parse_structured_json handles fences, trailing commas, and VN number strings")


def test_circuit_breaker_and_ttl_cache():
    cb = EngineCircuitBreaker(name="test", failure_threshold=2, cooldown_seconds=1.0)
    assert not cb.is_open()
    assert cb.record_failure(RuntimeError("err1")) is False
    assert not cb.is_open()
    assert cb.record_failure(RuntimeError("err2")) is True
    assert cb.is_open()
    cb.reset()
    assert not cb.is_open()

    cache = TTLCache(max_size=2, ttl_seconds=1.0)
    k1 = TTLCache.hash_bytes("img", b"abc")
    cache.set(k1, {"ok": 1}, ttl_seconds=1.0)
    assert cache.get(k1) == {"ok": 1}
    print("[PASS] EngineCircuitBreaker and TTLCache work as expected")


def test_optimize_receipt_image():
    img = Image.new("RGBA", (2400, 1600), color=(255, 255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    raw_bytes = buf.getvalue()

    opt_bytes, mime = optimize_receipt_image(raw_bytes, max_dim=1280, quality=80)
    assert mime == "image/jpeg"
    with Image.open(io.BytesIO(opt_bytes)) as out_img:
        assert max(out_img.size) == 1280
        assert out_img.format == "JPEG"
    print("[PASS] optimize_receipt_image resizes >1280px RGBA PNG to <=1280px JPEG")


async def test_gemini_failover_chain():
    client = GeminiClient()
    chain = client._get_model_chain("gemini-2.5-flash")
    assert "gemini-3.5-flash" not in chain
    assert "gemini-3.5-flash-lite" not in chain
    assert chain[0] == "gemini-2.5-flash"
    assert "gemini-2.5-flash-lite" in chain

    called_models = []

    async def fake_generate_content(model, contents, config=None):
        called_models.append(model)
        if model == "gemini-2.5-flash":
            raise RuntimeError("404 NOT_FOUND")
        return SimpleNamespace(text='{"intent": "add_transaction", "confidence": 0.95}')

    fake_aio_models = SimpleNamespace(generate_content=fake_generate_content)
    client._client = SimpleNamespace(aio=SimpleNamespace(models=fake_aio_models))

    with patch.object(settings, "gemini_api_key", "dummy-test-key"):
        res = await client.classify_intent_json("ăn phở bò 45k")
        assert res.intent == "add_transaction"
        assert called_models == ["gemini-2.5-flash", "gemini-2.5-flash-lite"]
    print("[PASS] GeminiClient fails over to valid fallback models without 3.5-flash")


async def test_strict_local_media_privacy_stt_and_ocr():
    # 1. STT: local fails + strict_local_media_privacy=True -> Gemini Audio MUST NOT be called
    stt = STTService()
    stt._local_available = False
    gemini_audio_mock = AsyncMock(return_value="should not be called")

    with (
        patch.object(settings, "strict_local_media_privacy", True),
        patch.object(settings, "stt_primary", "local"),
        patch.object(stt.gemini, "transcribe_audio", gemini_audio_mock),
    ):
        try:
            await stt.transcribe(b"sensitive-voice-data", "audio/mp3")
            assert False, "Expected RuntimeError when local STT fails under strict privacy"
        except RuntimeError:
            pass
        assert gemini_audio_mock.call_count == 0

    # 2. OCR: local fails + strict_local_media_privacy=True -> Gemini Vision MUST NOT be called
    ocr = OCRUnifiedService()
    gemini_vision_mock = AsyncMock(return_value="should not be called")

    with (
        patch.object(settings, "strict_local_media_privacy", True),
        patch.object(settings, "ocr_primary", "local"),
        patch("app.services.ocr.ocr_unified_service.paddle_svc._available", False),
        patch.object(ocr.gemini, "extract_text_from_image", gemini_vision_mock),
    ):
        try:
            await ocr.extract_text(b"sensitive-receipt-image", "image/jpeg")
            assert False, "Expected RuntimeError when local OCR fails under strict privacy"
        except RuntimeError:
            pass
        assert gemini_vision_mock.call_count == 0

    # 3. OCR single-pass Local-first: PaddleOCR local -> parse_receipt (text only)
    ocr2 = OCRUnifiedService()
    parse_receipt_mock = AsyncMock(
        return_value=ReceiptParseResponse(merchant_name="Highlands", total_amount=78000.0)
    )
    with (
        patch.object(settings, "strict_local_media_privacy", True),
        patch.object(settings, "ocr_primary", "local"),
        patch("app.services.ocr.ocr_unified_service.paddle_svc._available", True),
        patch(
            "app.services.ocr.ocr_unified_service.paddle_svc.process_image_with_confidence",
            return_value=("Highlands Coffee\nTong cong 78.000d", 0.94),
        ),
        patch.object(ocr2.gemini, "parse_receipt", parse_receipt_mock),
    ):
        res = await ocr2.extract_and_parse_receipt(b"fake-img-bytes", "image/jpeg")
        assert res["engine"] == "paddleocr"
        assert res["confidence"] == 0.94
        assert res["receipt"]["merchant_name"] == "Highlands"
        assert res["receipt"]["total_amount"] == 78000.0
        # Second call hits cache (parse_receipt_mock still called only once)
        res_cached = await ocr2.extract_and_parse_receipt(b"fake-img-bytes", "image/jpeg")
        assert res_cached["receipt"]["total_amount"] == 78000.0
        assert parse_receipt_mock.call_count == 1

    print("[PASS] Strict Local Media Privacy enforced for both STT and OCR + single-pass cache")


def _run_sync_coro(coro):
    """Chạy coroutine không cần tạo socketpair của asyncio (tương thích Windows sandbox)."""
    try:
        while True:
            coro.send(None)
    except StopIteration as stop:
        return stop.value


async def _direct_wait_for(aw, timeout=None):
    return await aw


async def _direct_to_thread(func, *args, **kwargs):
    return func(*args, **kwargs)


def main():
    test_pii_masker_credit_and_financial_data()
    test_parse_structured_json_resilience()
    test_circuit_breaker_and_ttl_cache()
    test_optimize_receipt_image()
    with (
        patch("asyncio.wait_for", _direct_wait_for),
        patch("asyncio.to_thread", _direct_to_thread),
    ):
        _run_sync_coro(test_gemini_failover_chain())
        _run_sync_coro(test_strict_local_media_privacy_stt_and_ocr())
    print("\nALL RESILIENCE & PRIVACY TESTS PASSED!")


if __name__ == "__main__":
    main()
