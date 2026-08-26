# Đề Xuất Cấu Trúc Dự Án: AI Microservice

Vì dự án này đóng vai trò là một **AI Microservice** (tách biệt hoàn toàn với Backend chính và Frontend), cấu trúc sẽ trở nên cực kỳ tinh gọn, hiệu năng cao và tập trung 100% vào việc xử lý dữ liệu nặng (Hình ảnh, Giọng nói, LLM). 

Lúc này, Backend chính của bạn sẽ gọi sang hệ thống này (qua API) để nhờ xử lý AI, sau đó lấy chuỗi JSON trả về để lưu vào Database.

Dưới đây là cấu trúc tối ưu cho AI Microservice của bạn:

## Cây Thư Mục Đề Xuất

```text
app/
├── api/
│   ├── v1/
│   │   ├── ocr.py           # Nhận ảnh hóa đơn -> Trả về JSON thông tin
│   │   ├── voice.py         # Nhận file ghi âm -> Trả về Text / JSON phân loại
│   │   ├── chat.py          # Nhận User Context (Số dư) + Chat -> Trả về câu trả lời đa cá tính
│   │   ├── classifier.py    # Nhận Bank SMS / Text thô -> Trả về phân loại Giao dịch
│   │   └── router.py        # Gom tất cả API lại
│
├── core/                    
│   ├── config.py            # API Keys (Gemini, Database, v.v.)
│   ├── security.py          # Xác thực bằng Internal API Key (Chỉ cho phép Backend chính gọi)
│   └── prompts.py           # Kho chứa các System Prompts (Rất quan trọng cho Persona)
│
├── schemas/                 # Pydantic Models để chuẩn hóa JSON Input/Output
│   ├── request/
│   │   ├── chat_req.py      # Ví dụ: chứa `current_balance`, `user_intent`
│   │   └── voice_req.py
│   └── response/
│       ├── receipt_res.py   # Cấu trúc JSON Hóa đơn (Bạn đã làm)
│       └── intent_res.py    # Cấu trúc JSON bóc tách chi tiêu
│
├── services/                # Tầng Xử lý AI Cốt Lõi
│   ├── llm/                 # Xử lý Logic về Text & Chatbot
│   │   ├── gemini_svc.py    # Giao tiếp API Google Gemini
│   │   └── persona_svc.py   # Logic "Đắp" tính cách (Prompt injection) dựa vào số dư
│   │
│   ├── ocr/                 # Xử lý Logic về Hình Ảnh
│   │   ├── paddle_service.py# Nhận diện chữ từ ảnh (Đã hoàn thiện)
│   │   └── parser.py        # (Đã hoàn thiện)
│   │
│   └── speech/              # Xử lý Logic về Giọng nói
│       ├── stt_service.py   # Speech-to-Text (Dùng model Whisper hoặc API)
│       └── tts_service.py   # Text-to-Speech (Nếu AI cần nói lại cho người dùng)
│
├── utils/                   
│   ├── audio_utils.py       # Convert/Resize định dạng âm thanh từ Backend gửi sang
│   └── image_utils.py       # Tiền xử lý ảnh (Resize, Crop) giúp PaddleOCR chạy nhanh hơn
│
└── main.py                  # Entrypoint khởi tạo FastAPI
```

---

## Luồng Hoạt Động (Flow) Của Hệ Thống Mới

### 1. Trợ Lý Đa Cá Tính (Persona-based Chatbot)
Vì AI không giữ Database, Backend chính sẽ phải "mớm" thông tin số dư cho AI mỗi lần gọi.
- **Request từ Backend**: `POST /api/v1/chat` mang theo payload: `{"message": "Hôm nay tiêu nhiều quá", "user_context": {"balance": 50000}}`
- **AI Microservice**: Tầng `persona_svc.py` sẽ phân tích `balance` -> Chọn Prompt "Người nghèo/Chỉ trích" -> Kẹp chung với tin nhắn -> Gửi cho `gemini_svc.py`.
- **Response**: Trả về câu trả lời đã được cá nhân hóa để Backend hiển thị cho người dùng.

### 2. Ghi Nhận Giọng Nói Thành Text & Phân Loại Giao Dịch
- **Request từ Backend**: `POST /api/v1/voice` mang theo file `audio.m4a`.
- **AI Microservice**:
  1. Gửi vào `speech/stt_service.py` để dịch thành Text (ví dụ: *"Trưa nay ăn phở hết 50 cành"*).
  2. Gửi Text qua `gemini_svc.py` để bóc tách (Sử dụng tính năng **Structured Outputs** giống hệt phần OCR).
- **Response**: AI trả về JSON `{"amount": 50000, "category": "Ăn uống", "description": "Ăn phở"}`. Backend chính nhận JSON này và lưu thẳng vào Database.

### Lợi Ích Của Cấu Trúc Này
- **Cực kỳ nhẹ và độc lập**: Không dính dáng đến database tài chính, không phải lo việc transaction bị lỗi.
- **Dễ scale (Mở rộng)**: Các tác vụ AI như PaddleOCR hay Whisper tốn rất nhiều GPU/CPU. Việc tách riêng ra thành Microservice giúp bạn dễ dàng treo hệ thống này trên một server có GPU riêng (như server hiện tại bạn đang test), trong khi Backend chính chạy trên server CPU rẻ tiền.
- **Bảo mật**: Dùng `security.py` để chặn mọi request từ bên ngoài, chỉ cho phép địa chỉ IP hoặc Server Backend chính của bạn gọi vào.
