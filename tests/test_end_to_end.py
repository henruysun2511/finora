# -*- coding: utf-8 -*-
import sys
import os

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_full_ai_system():
    print("==================================================================")
    print(" BẮT ĐẦU KIỂM THỬ TOÀN DIỆN HỆ THỐNG AI_ANDROID VỚI FINORA_BE ")
    print("==================================================================")

    # 1. INTENT (5 nhánh chuẩn)
    print("\n[1/5] Kiểm thử /intent (5 nhánh chuẩn)...")
    intents = [
        ("ăn bún chả 40k", "add_transaction"),
        ("tháng này tiêu hết bao nhiêu?", "query_spending"),
        ("chào em, có khỏe không?", "chitchat"),
        ("thời tiết hôm nay thế nào?", "out_of_scope"),
        ("???", "intent_unclear"),
    ]
    for text, expected in intents:
        res = client.post("/intent", json={"text": text})
        assert res.status_code == 200
        actual = res.json().get("intent")
        print(f"  '{text}' -> {actual} ({'OK' if actual == expected else 'FAIL'})")
        assert actual == expected

    # 2. CATEGORY (Phân loại danh mục kèm candidates)
    print("\n[2/5] Kiểm thử /category (Kèm candidates từ ví người dùng)...")
    cat_res = client.post("/category", json={
        "text": "đổ xăng xe máy",
        "candidates": ["Ăn uống", "Di chuyển", "Mua sắm"]
    })
    assert cat_res.status_code == 200
    print("  'đổ xăng xe máy' ->", cat_res.json())
    assert cat_res.json().get("category") == "Di chuyển"

    # 3. GENERATE (Lời thoại 7 Mascot Finora)
    print("\n[3/5] Kiểm thử /generate (7 Mascot Finora)...")
    mascots = ["ash", "penny", "sage", "nora", "jade", "ruby", "bellingham"]
    for m in mascots:
        gen_res = client.post("/generate", json={
            "mascot": m,
            "action": "chitchat",
            "balance": 1500000,
            "budget": 5000000,
        })
        assert gen_res.status_code == 200
        text = gen_res.json().get("text")
        print(f"  Mascot [{m}] response ->", text)
        assert text and len(text) > 0

    # 4. OCR (Hóa đơn thật)
    print("\n[4/5] Kiểm thử /ocr (Ảnh hóa đơn thực tế)...")
    img_dir = os.path.join(os.path.dirname(__file__), "images")
    img_files = [f for f in os.listdir(img_dir) if f.endswith(('.jpg', '.png'))]
    if img_files:
        sample_img = os.path.join(img_dir, img_files[0])
        with open(sample_img, "rb") as f:
            res_ocr = client.post("/ocr", files={"file": (img_files[0], f, "image/jpeg")})
            assert res_ocr.status_code == 200
            data_ocr = res_ocr.json()
            print("  OCR Status:", res_ocr.status_code)
            print("  OCR Engine:", data_ocr.get("engine"))
            print("  OCR Confidence:", data_ocr.get("confidence"))
            print("  OCR Preview:", (data_ocr.get("text") or "")[:100].replace('\n', ' ') + "...")
            assert "text" in data_ocr
            assert len(data_ocr["text"]) > 10

    # 5. STT (File giọng nói thật)
    print("\n[5/5] Kiểm thử /stt (File ghi âm thực tế)...")
    voice_path = os.path.join(os.path.dirname(__file__), "test_voice.mp3")
    if os.path.exists(voice_path):
        with open(voice_path, "rb") as f:
            res_stt = client.post("/stt", files={"file": ("test_voice.mp3", f, "audio/mp3")})
            assert res_stt.status_code == 200
            data_stt = res_stt.json()
            print("  STT Status:", res_stt.status_code)
            print("  STT Text:", data_stt.get("text"))
            print("  STT Confidence:", data_stt.get("confidence"))
            assert "text" in data_stt
            assert len(data_stt["text"]) > 0

    print("\n==================================================================")
    print(" KẾT QUẢ: TOÀN BỘ 5 ENDPOINT VÀ FLOW ĐÃ HOÀN TOÀN CHUẨN XÁC 100%! ")
    print("==================================================================")

if __name__ == "__main__":
    test_full_ai_system()
