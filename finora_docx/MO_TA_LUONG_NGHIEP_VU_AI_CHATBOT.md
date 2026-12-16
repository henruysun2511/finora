# MÔ TẢ CHI TIẾT LUỒNG NGHIỆP VỤ AI CHATBOT (TRỢ LÝ TÀI CHÍNH MASCOT)

Tài liệu này mô tả toàn bộ cách hoạt động của hệ thống **AI Chatbot** trong **FINORA**, đi xuyên suốt cả **3 tầng**:
1. **Ứng dụng điện thoại (Flutter - `finora_mb`)**: Giao diện chat, ghi âm, chụp/chọn hóa đơn, thẻ xác nhận, biểu đồ trực quan.
2. **Máy chủ nghiệp vụ (Backend NestJS - `finora_be`)**: Điều phối luồng, kiểm tra quyền ví, giữ an toàn giao dịch qua phiếu chờ xác nhận (`PendingAction`), chạy 10 hàm truy vấn số liệu thật và quản lý 7 nhân vật Mascot.
3. **Dịch vụ AI (Python FastAPI - `finora_ai`)**: Nhận diện giọng nói (STT), đọc ảnh hóa đơn (OCR), phân loại ý định/danh mục, che thông tin nhạy cảm (PII) và gọi mô hình ngôn ngữ (Gemini / model nội bộ).

Văn phong trình bày dễ hiểu, tập trung vào cách dữ liệu chạy và lý do nghiệp vụ đằng sau mỗi bước.

---

## 1. Tổng quan kiến trúc & Nguyên tắc an toàn

AI Chatbot của FINORA không chỉ là một khung chat hỏi đáp thông thường mà là **trợ lý hành động gắn trực tiếp với từng Ví**:

1. **Nguyên tắc "Nháp trước, Lưu sau" (Human-in-the-loop)**:
   - Khi bạn nhắn *"ăn phở 50k"* hay gửi ảnh hóa đơn, AI **không tự ý trừ tiền ví ngay**.
   - Thay vào đó, hệ thống tạo một **phiếu nháp chờ xác nhận (`PendingAction`)** có thời hạn **15 phút** và hiển thị thẻ xem trước ngay trong khung chat.
   - Bạn có thể bấm **Xác nhận** (chính thức ghi sổ), bấm **Sửa** (chỉnh lại số tiền, ví, danh mục, ngày, ghi chú…) hoặc **Từ chối**.
   - Khi bấm xác nhận, Backend **khóa dòng phiếu nháp** (`withLock`) nên dù bạn lỡ bấm nhanh 2 lần liên tiếp cũng chỉ tạo đúng 1 giao dịch.
2. **Nguyên tắc "Số liệu thật 100%" (Chống AI bịa số)**:
   - Khi bạn hỏi về tài chính (*"tháng này tiêu gì nhiều nhất"*, *"số dư các ví"*…), AI **không tự bịa con số**.
   - AI chỉ làm nhiệm vụ hiểu câu hỏi để chọn **1 trong 10 hàm truy vấn được phê duyệt sẵn (`CannedQueryRegistry`)**, lấy số liệu trực tiếp từ `DashboardService` / `AccountsService` giống hệt trên Dashboard chính, rồi mới nhờ AI diễn giải câu trả lời theo tính cách Mascot.
3. **Nguyên tắc "Luôn có đường lùi" (Fallback đa tầng & Circuit Breaker)**:
   - Nếu dịch vụ AI Python gặp lỗi 5 lần liên tiếp, cổng kết nối (`ModelGatewayService`) tạm ngắt 30 giây (*Circuit Breaker*) và hệ thống tự động chuyển về bộ luật kiểm tra nội bộ (*rule-based*) hoặc câu thoại mẫu theo giọng Mascot — đảm bảo chat không bao giờ bị sập lỗi 500.
   - Giới hạn chống spam: tối đa **30 tin nhắn / phút** mỗi người dùng (`ChatRateLimiter`).

---

## 2. Sơ đồ kiến trúc & Luồng phân nhánh tổng thể

```mermaid
flowchart TD
    User["Người dùng trên Flutter (AiChatScreen)"] --> InputType{"Kiểu dữ liệu gửi lên"}

    InputType -->|"Văn bản / Prompt nhanh / Chọn gợi ý"| TextAPI["POST /chat/messages"]
    InputType -->|"Giọng nói (VoiceRecordingModal)"| MediaAPI["POST /chat/messages/media"]
    InputType -->|"Ảnh hóa đơn (ChatInputBar / ScanReceiptScreen)"| MediaAPI

    MediaAPI --> CheckFile{"Âm thanh hay Ảnh?"}
    CheckFile -->|"Âm thanh"| STT["Tải lên Cloudinary + AI STT đổi giọng nói thành chữ"]
    STT --> Classify
    CheckFile -->|"Ảnh hóa đơn"| OCR["Tải lên Cloudinary + AI OCR đọc chữ trên hóa đơn"]
    OCR --> Branch1

    TextAPI --> Pipeline["AiChatService: kiểm tra giới hạn & quyền ví, lưu tin USER"]
    Pipeline --> Classify{"Phân loại Ý định (IntentClassifier)"}

    Classify -->|"1. ADD_TRANSACTION (Ghi thu/chi)"| Branch1["Bóc tách 1 hoặc nhiều giao dịch nháp -> Tạo PendingAction (15 phút)"]
    Branch1 --> CardDraft["Trả về Thẻ xác nhận trong Chat"]
    CardDraft -->|"Người dùng Sửa / Bấm Xác nhận"| ExecuteAPI["POST /chat/pending-actions/:id/execute"]
    ExecuteAPI --> CreateReal["TransactionsService.createTransaction + Lời khuyên Mascot"]

    Classify -->|"2. QUERY_SPENDING (Hỏi số liệu)"| Branch2["QueryPlanner chọn 1 trong 10 hàm CannedQuery"]
    Branch2 --> RealSQL["Lấy số liệu thật từ Dashboard/Accounts -> Dựng Biểu đồ / Stat Card"]

    Classify -->|"3. CHITCHAT (Trò chuyện / Xin lời khuyên)"| Branch3["Nạp 6 tin gần nhất + Bối cảnh ví -> Gemini/Template giọng Mascot"]
    Classify -->|"4. OUT_OF_SCOPE (Ngoài tài chính)"| Branch4["Từ chối khéo theo tính cách Mascot"]
    Classify -->|"5. INTENT_UNCLEAR (Chưa rõ ý)"| Branch5["Trả lời hỏi lại kèm các nút gợi ý nhanh (clarifyActions)"]
```

---

## 3. Luồng chi tiết theo từng kênh đầu vào & nhánh xử lý

### 3.1. Khởi tạo màn hình Chat & Linh vật Mascot (`AiChatScreen`)

1. Khi mở tab **Chat AI** (`/chat-ai`), `AiChatNotifier.initialize()` chạy tuần tự:
   - Lấy mã **Mascot hiện tại** của người dùng (`currentUserMascotProvider`) — 7 cấp độ Mascot gồm: `ash`, `penny`, `sage`, `nora` (mặc định), `jade`, `ruby`, `bellingham` (và hỗ trợ tùy biến `custom` trong cấu hình AI).
   - Lấy danh sách **Ví của người dùng** (`userWalletsProvider`) và tự chọn ví đầu tiên làm `activeWalletId` (có thể đổi ví ở thanh tiêu đề `ChatHeader` -> `switchWallet`).
   - Gọi **`GET /chat/messages?walletId=...`** để tải 30 tin nhắn gần nhất. Nếu là các tin nhắn dạng thẻ xác nhận (`CONFIRMATION_PROMPT`), Backend gắn kèm luôn trạng thái mới nhất của `PendingAction` (`PENDING`, `CONFIRMED`, `REJECTED`, hoặc tự báo `EXPIRED` nếu quá 15 phút).
   - Khi cuộn lên đầu danh sách, App gọi `loadMoreMessages()` truyền `beforeId` để phân trang tải thêm tin cũ.
   - Bấm xóa lịch sử trên header sẽ gọi **`DELETE /chat/messages?walletId=...`**: Backend hủy các `PendingAction` còn hiệu lực và xóa sạch tin nhắn của ví đó.

---

### 3.2. Kênh Giọng nói & Ảnh hóa đơn (`POST /chat/messages/media`)

1. **Từ Flutter**:
   - **Giọng nói**: Người dùng bấm micro trong `ChatInputBar` để mở `VoiceRecordingModal` (hỗ trợ ghi âm trực tiếp hoặc chọn file âm thanh), gửi file dưới dạng `multipart/form-data`.
   - **Ảnh hóa đơn**: Người dùng chọn ảnh/chụp ảnh ngay trong `ChatInputBar` hoặc từ màn hình `ScanReceiptScreen` (`/transactions/scan`).
   - App hiển thị ngay bong bóng tạm thời (*Optimistic UI*); nếu lỗi mạng/server, bong bóng hiện nút **Thử lại** (`retryMediaMessage`) hoặc **Nhập tay**.
2. **Tại Backend (`AiChatService.sendMediaMessage`)**:
   - Kiểm tra định dạng & dung lượng file (Âm thanh tối đa **10MB**, Ảnh tối đa **8MB**).
   - **Nếu là Âm thanh**:
     - Tải bản lưu lên Cloudinary (thư mục audio).
     - Gọi `SpeechToTextService.transcribe(file)` -> gửi sang `finora_ai` endpoint **`POST /stt`** (ưu tiên model `faster-whisper` local nếu bật, dự phòng sang Gemini Audio). Nếu nhận diện thất bại sẽ trả lỗi ngay trước khi lưu gì vào DB.
     - Lấy đoạn văn bản nhận diện được đưa thẳng vào luồng xử lý text (`processText`) với nguồn `TransactionSource.VOICE`.
   - **Nếu là Ảnh hóa đơn**:
     - Tải ảnh lên Cloudinary (thư mục receipts) để lấy `imageUrl` lưu gắn vào giao dịch sau này.
     - Gọi `OcrService.extractText(file)` -> gửi sang `finora_ai` endpoint **`POST /ocr`** (`OCRUnifiedService`: ưu tiên **Gemini Vision** để đọc chuẩn dấu tiếng Việt, dự phòng sang **PaddleOCR** local).
     - Đưa thẳng văn bản OCR vào nhánh tạo nháp giao dịch với nguồn `TransactionSource.RECEIPT_SCAN`.

---

### 3.3. Nhánh 1: Tạo giao dịch nháp & Xác nhận lưu sổ (`ADD_TRANSACTION`)

```mermaid
sequenceDiagram
    actor User as Người dùng
    participant UI as Flutter (Chat & Draft Sheet)
    participant BE as AiChatService (NestJS)
    participant AI as finora_ai (FastAPI + Gemini)
    participant TX as TransactionsService (NestJS)

    User->>UI: Nhắn "Sáng ăn phở 50k, trưa uống trà sữa 35k"
    UI->>BE: POST /chat/messages
    BE->>BE: Lưu tin nhắn USER
    BE->>AI: POST /intent (phân loại ý định)
    AI-->>BE: ADD_TRANSACTION
    BE->>AI: POST /extract-transactions (tách nhiều giao dịch)
    AI-->>BE: Trả về 2 giao dịch nháp (Phở 50k, Trà sữa 35k)
    BE->>BE: Phân loại danh mục, gán ví mặc định, lưu PendingAction (TTL 15 phút)
    BE-->>UI: Trả về ConfirmationPromptCard

    opt Người dùng muốn chỉnh sửa trước khi lưu
        User->>UI: Bấm "Sửa" trên thẻ -> mở EditTransactionDraftBottomSheet
        UI->>UI: Sửa số tiền/ví/danh mục/ngày/ảnh -> Lưu nháp tạm trên thẻ
    end

    User->>UI: Bấm "Xác nhận" trên thẻ
    UI->>BE: POST /chat/pending-actions/:id/execute { action: "CONFIRM", editedData }
    BE->>BE: Khóa hàng PendingAction (chống bấm đúp) & Validate chặt dữ liệu
    BE->>TX: createTransaction() (trừ/cộng ví & đồng bộ ngân sách)
    TX-->>BE: Tạo giao dịch thật thành công
    BE->>BE: Đánh dấu CONFIRMED + Tìm lời khuyên Mascot (MascotAdviceService)
    BE-->>UI: Cập nhật thẻ thành Đã lưu & hiện tin nhắn Mascot + lời khuyên
```

#### Điểm thông minh trong bước tạo nháp (`TransactionDraftService` & `AiChatService`):
- **Hỗ trợ tách nhiều giao dịch trong 1 câu (`fromTextMany`)**: Ví dụ *"Sáng ăn phở 45k, chiều đổ xăng 70k"* sẽ tạo thành 2 `PendingAction` nối tiếp nhau.
- **Fast-path cho câu cực ngắn**: Câu đơn giản 1–3 từ (như *"cà phê 35k"*) chạy ngay bằng Regex siêu nhanh trên Backend mà không cần chờ gọi LLM; câu phức tạp hơn (chia tiền, ghi ngày hôm qua, có địa điểm…) mới gọi sang `finora_ai` (`/extract-transaction` hoặc `/extract-transactions`).
- **Tạo bản ghi Hóa đơn (`Receipt`)**: Nếu xuất phát từ quét ảnh hóa đơn (`kind === 'receipt'`), Backend tự lưu thêm bản ghi `Receipt` (tên cửa hàng, tổng tiền, thuế, tip, dữ liệu OCR) và gắn `receiptId` + `photoUrl` vào bản nháp.
- **Giữ nguyên nháp nếu xác nhận lỗi**: Khi người dùng bấm Xác nhận nhưng tài khoản không đủ tiền hoặc thiếu danh mục (`400 Bad Request`), Backend hoàn tác (`rollback`) mà **vẫn giữ `PendingAction` ở trạng thái `PENDING`** để người dùng mở `EditTransactionDraftBottomSheet` sửa lại rồi bấm Xác nhận tiếp.
- **Tự động hết hạn**: `PendingActionsScheduler` chạy cron **mỗi 5 phút** để đánh dấu `EXPIRED` cho các phiếu nháp quá 15 phút không xử lý.

---

### 3.4. Nhánh 2: Hỏi đáp & Thống kê tài chính (`QUERY_SPENDING`)

Khi người dùng hỏi về tiền bạc (ví dụ *"Tháng này tôi tiêu nhiều nhất vào đâu?"*, *"Số dư các ví?"*, *"Tình hình ngân sách?"*), quy trình chạy theo mô hình **Function Calling an toàn**:

1. **Lập kế hoạch truy vấn (`QueryPlannerService`)**:
   - Thử gọi sang `finora_ai` endpoint **`POST /plan-query`** để Gemini hiểu ngữ nghĩa câu hỏi tiếng Việt (kèm danh sách danh mục hiện có của user và ngày hôm nay) -> chọn ra 1 trong **10 hàm nghiệp vụ cố định** và trích tham số (`timeRange`, `categoryName`, `limit`, `allWallets`).
   - Nếu AI service không khả dụng, tự động rơi về bộ từ khóa `rule_fallback` trong `QueryPlannerService`.
2. **10 hàm truy vấn được phê duyệt sẵn (`CannedQueryRegistry`)**:
   - `get_spending_summary`: Tổng chi/thu và cơ cấu chi theo danh mục (hoặc lọc 1 danh mục) -> dựng **Biểu đồ tròn** (`CHART_PIE`).
   - `get_top_categories`: Top danh mục chi nhiều nhất -> dựng **Biểu đồ cột** (`CHART_BAR`).
   - `get_wallet_balances`: Số dư từng tài khoản và tổng số dư ví -> dựng **Thẻ thống kê** (`STAT_CARD`).
   - `compare_periods`: So sánh tổng chi kỳ này với kỳ liền trước -> dựng **Biểu đồ so sánh** (`CHART_BAR`).
   - `get_recent_transactions`: Danh sách giao dịch gần đây -> dựng **Danh sách giao dịch** (`TRANSACTION_LIST`).
   - `get_budget_health`: Tiến độ ngân sách tháng, tốc độ chi mỗi ngày và dự báo ngày hết tiền -> `STAT_CARD`.
   - `get_rule_50_30_20`: Phân tích chi tiêu theo quy tắc 50% Thiết yếu / 30% Hưởng thụ / 20% Tích lũy -> `CHART_PIE`.
   - `get_spending_habits`: Thói quen chi tiêu theo ngày trong tuần và 4 khung giờ trong ngày -> `CHART_BAR`.
   - `get_debt_summary`: Tổng hợp Sổ nợ (khoản cho vay cần thu hồi và khoản đi vay cần trả) -> `STAT_CARD`.
   - `get_cashflow_savings`: Tổng quan dòng tiền hàng tháng và tỷ lệ tiết kiệm -> `STAT_CARD`.
3. **Hiển thị trên Flutter**:
   - `ChatBubble` nhận biết `messageType` và `payloadJson` để vẽ các card tương tác đẹp mắt: `ChatPieChartCard`, `ChatBarChartCard`, `ChatStatCard`, `ChatTransactionListCard`, kèm phần lời thoại nhận xét số liệu theo giọng Mascot.

---

### 3.5. Nhánh 3, 4, 5: Trò chuyện, Ngoài phạm vi & Hỏi lại (`CHITCHAT`, `OUT_OF_SCOPE`, `INTENT_UNCLEAR`)

- **Nạp ngữ cảnh tài chính thực tế (`loadFinancialContext` & `loadRecentHistory`)**: Trước khi nhờ AI trả lời tự do, Backend lấy nhanh 6 tin nhắn gần nhất (giúp chat nhiều lượt liền mạch) và tóm tắt số dư ví, ngân sách tháng, tổng đã chi tháng này từ `DashboardService`.
- **Cá nhân hóa AI (`MascotToneService`)**:
  - Ưu tiên gọi **Google Gemini** (`GeminiService`) với `systemPrompt` của Mascot tương ứng (hoặc API Key & model riêng nếu user tự cấu hình BYOK trong `SettingsService.getEffectiveAiConfig`).
  - Dự phòng sang Gateway `/generate` (`persona_service` trên `finora_ai`), rồi cuối cùng rơi về kho câu thoại mẫu `MASCOT_VOICES` (không bao giờ trả về chuỗi rỗng).
- **Bảo vệ dữ liệu cá nhân (`pii_masker.py`)**: Ở tầng `finora_ai`, trước khi gửi text thô ra Cloud LLM, hàm `mask_pii()` tự động che số điện thoại, email, số thẻ, số tài khoản ngân hàng, CCCD nhưng vẫn giữ nguyên số tiền để bóc tách chính xác.
- **Nếu AI chưa chắc ý người dùng (`INTENT_UNCLEAR`)**: Trả về câu hỏi lại kèm mảng `clarifyActions` (8 nút bấm gợi ý như *Ghi chép giao dịch mới*, *Báo cáo chi tiêu tháng này*, *Kiểm tra ngân sách*, *Quy tắc 50/30/20*…). Khi user bấm nút, Flutter gửi lại tin nhắn kèm `intentOverride` để đi thẳng vào đúng nhánh mà không cần đoán lại.

---

## 4. Danh sách API chính của Module AI Chatbot

### A. API Backend (`finora_be` — Controller `/chat`, yêu cầu `JwtAuthGuard`)
| Chức năng | Method & Endpoint | Mô tả ngắn |
| :--- | :--- | :--- |
| Gửi tin nhắn văn bản | `POST /chat/messages` | Nhận text (kèm `walletId`, `intentOverride` nếu có), phân loại ý định & trả thẻ/biểu đồ/lời thoại |
| Gửi giọng nói hoặc ảnh hóa đơn | `POST /chat/messages/media` | Upload `file` + `walletId`; đổi giọng nói -> text (STT) hoặc đọc hóa đơn (OCR) |
| Lấy lịch sử hội thoại theo ví | `GET /chat/messages` | Phân trang theo `beforeId`, gắn kèm trạng thái `PendingAction` mới nhất |
| Xem trạng thái phiếu nháp | `GET /chat/pending-actions/:id` | Kiểm tra trạng thái (`PENDING` / `CONFIRMED` / `REJECTED` / `EXPIRED`) |
| Xác nhận hoặc Từ chối phiếu nháp | `POST /chat/pending-actions/:id/execute` | `CONFIRM` (có thể kèm `editedData`) để tạo giao dịch thật hoặc `REJECT` để hủy |
| Xóa toàn bộ lịch sử chat trong ví | `DELETE /chat/messages?walletId=...` | Xóa tin nhắn và hủy các phiếu chờ còn hiệu lực |

### B. API nội bộ sang AI Service (`finora_ai` — FastAPI)
| Endpoint | Vai trò |
| :--- | :--- |
| `POST /intent` | Phân loại ý định người dùng |
| `POST /category` | Gợi ý phân loại danh mục chi tiêu/thu nhập |
| `POST /extract-transaction` & `/extract-transactions` | Bóc tách 1 hoặc nhiều giao dịch từ câu nói/nhắn tự nhiên |
| `POST /extract-receipt` | Phân tích cấu trúc hóa đơn (cửa hàng, món hàng, thuế, tip, tổng tiền) từ text OCR |
| `POST /plan-query` | Agentic Function Calling: chọn 1 trong 10 hàm truy vấn tài chính + tham số |
| `POST /nlu/analyze` | Điểm gộp phân tích NLU (ưu tiên local-first, fallback Gemini có che PII) |
| `POST /ocr` & `POST /ocr/receipt` | Nhận diện chữ trên ảnh hóa đơn (Gemini Vision + PaddleOCR fallback) |
| `POST /stt` & `POST /voice/receipt` | Chuyển giọng nói thành văn bản (faster-whisper + Gemini fallback) |
| `POST /generate` & `/assistant/chat`, `/assistant/personas` | Sinh câu thoại theo nhân vật Mascot |

---

## 5. Danh sách các file liên quan & Vai trò từng file

### 5.1. Phía Flutter (`finora_mb/lib/features/ai_chat/`)

#### A. Màn hình & Thành phần giao diện (Presentation UI)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `presentation/screens/ai_chat_screen.dart` | **Màn hình Chat AI chính**: Khung hội thoại theo ví, cuộn tải tin cũ, banner lỗi kèm nút Nhập tay, chip gợi ý nhanh và thanh nhập liệu. |
| `presentation/widgets/chat_header.dart` | Thanh tiêu đề trên cùng: hiển thị Mascot hiện tại (bấm vào xem thẻ tính cách), nút chuyển đổi giữa các Ví và nút xóa lịch sử chat. |
| `presentation/widgets/mascot_persona_sheet.dart` | Bảng thông tin nhân vật Mascot hiện tại, cấp bậc tài chính và câu châm ngôn đặc trưng. |
| `presentation/widgets/chat_input_bar.dart` | Thanh nhập tin nhắn ở đáy: gõ chữ, nút mở ghi âm giọng nói, nút chụp ảnh / chọn ảnh hóa đơn từ thư viện. |
| `presentation/widgets/voice_recording_modal.dart` | Hộp thoại ghi âm giọng nói (có bộ đếm giờ, hiệu ứng sóng âm, hỗ trợ chọn file audio) gửi cho AI. |
| `presentation/widgets/quick_prompt_chips.dart` | Hàng chip câu hỏi/ghi chép mẫu bấm 1 chạm (*Ăn tối 250k*, *Tiêu nhiều nhất ở đâu?*, *Quy tắc 50/30/20*…). |
| `presentation/widgets/chat_bubble.dart` | **Bộ điều phối hiển thị bong bóng chat**: phân biệt tin User (text/ảnh/audio/nút thử lại) và tin AI (lời thoại, nút gợi ý làm rõ `clarifyActions`, hoặc gọi các thẻ Card tương ứng). |
| `presentation/widgets/confirmation_prompt_card.dart` | **Thẻ xác nhận giao dịch nháp**: hiển thị loại thu/chi, tên, số tiền, danh mục, ví, ngày, ảnh chứng từ cùng 3 nút **Xác nhận**, **Sửa**, **Hủy** (hoặc badge đã lưu / đã hủy / hết hạn). |
| `presentation/widgets/edit_transaction_draft_bottom_sheet.dart` | Bảng trượt cho phép người dùng chỉnh sửa đầy đủ mọi thông tin trên phiếu nháp (loại, số tiền, danh mục, ví, ngày, địa điểm, ghi chú, ảnh, ẩn báo cáo…) trước khi Xác nhận. |
| `presentation/widgets/cards/chat_pie_chart_card.dart` | Thẻ vẽ **Biểu đồ tròn** cơ cấu chi tiêu theo danh mục hoặc quy tắc 50/30/20 ngay trong khung chat. |
| `presentation/widgets/cards/chat_bar_chart_card.dart` | Thẻ vẽ **Biểu đồ cột** (Top danh mục chi tiêu, So sánh kỳ trước/này, Thói quen theo ngày/giờ). |
| `presentation/widgets/cards/chat_stat_card.dart` | Thẻ hiển thị **Số liệu thống kê tổng hợp** (Số dư ví, Tiến độ ngân sách, Sổ nợ, Dòng tiền tiết kiệm). |
| `presentation/widgets/cards/chat_transaction_list_card.dart` | Thẻ hiển thị **Danh sách giao dịch gần đây** trả về từ câu hỏi truy vấn. |

#### B. Quản lý trạng thái, Dữ liệu & Kết nối (Providers, Domain, Data)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `ai_chat.dart` | File gom xuất (barrel file) của module AI Chat. |
| `presentation/providers/ai_chat_providers.dart` | Khai báo `AiChatApiService`, `AiChatRepository`, lấy Mascot hiện tại và danh sách Ví của user. |
| `presentation/providers/ai_chat_state.dart` | Lưu trạng thái màn hình chat (danh sách tin nhắn, ví đang chọn, `mascotId`, cờ đang tải/đang gửi, lỗi…). |
| `presentation/providers/ai_chat_notifier.dart` | **Bộ não điều khiển phía App**: khởi tạo chat, tải/phân trang lịch sử, gửi text/media (Optimistic UI), sửa nháp tạm, gọi `confirmPendingAction` / `rejectPendingAction`, đổi ví, xóa lịch sử. |
| `domain/models/chat_message_model.dart` | Mô hình 1 tin nhắn chat (vai trò, loại tin, text, ảnh/audio, payload biểu đồ/card, gắn kèm `PendingActionSummary`). |
| `domain/models/pending_action_detail_model.dart` | Mô hình kết quả sau khi thực thi `PendingAction` (gồm trạng thái mới và tin nhắn Mascot phản hồi). |
| `domain/models/send_message_input.dart` | Cấu trúc dữ liệu gửi tin nhắn (`SendMessageInput`) và dữ liệu chỉnh sửa nháp (`EditTransactionDraft`). |
| `domain/models/wallet_item_model.dart` | Mô hình rút gọn thông tin Ví dùng trong bộ chọn ví ở Chat AI. |
| `domain/repositories/ai_chat_repository.dart` | Bản hợp đồng quy định các hàm giao tiếp AI Chat. |
| `data/services/ai_chat_api_service.dart` | Gọi HTTP API bằng `Dio` tới `/chat/messages`, `/chat/messages/media`, `/chat/pending-actions/:id/...`. |
| `data/repositories/ai_chat_repository_impl.dart` | Triển khai `AiChatRepository` nối xuống `AiChatApiService`. |

---

### 5.2. Phía Backend NestJS (`finora_be/src/modules/ai-chat/`)

#### A. Điều phối & Kết nối tầng ngoài
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `ai-chat.module.ts` | Đăng ký module với NestJS, kết nối với `Wallets`, `Accounts`, `Categories`, `Transactions`, `Dashboard`, `Mascots`, `Settings`, `Cloudinary`. |
| `ai-chat.controller.ts` | Tiếp nhận 6 API dưới route `/chat` (`POST/GET/DELETE /messages`, `POST /messages/media`, `GET/POST /pending-actions/:id`). |
| `ai-chat.service.ts` | **Nhạc trưởng trung tâm**: thực thi rate-limit, lưu tin USER, gọi phân loại ý định, rẽ 5 nhánh xử lý, quản lý vòng đời `PendingAction`, kiểm tra hợp lệ khi `CONFIRM`, gọi `TransactionsService.createTransaction` và gắn lời khuyên Mascot. |
| `services/model-gateway.service.ts` | Cổng HTTP gọi sang Python AI Service (`finora_ai`) kèm cơ chế timeout, retry ngắn và **Circuit Breaker** (5 lỗi liên tiếp -> tạm ngắt 30s để rơi về fallback). |
| `services/gemini.service.ts` | Gọi trực tiếp Google Gemini SDK từ Backend khi có API Key cá nhân (BYOK) hoặc Key hệ thống. |
| `interceptors/ai-metrics.interceptor.ts` & `services/ai-metrics.service.ts` | Ghi nhận số liệu đo lường độ trễ, nhánh ý định và tỷ lệ fallback phục vụ đánh giá hiệu năng AI. |
| `schedulers/pending-actions.scheduler.ts` | Tác vụ chạy ngầm mỗi 5 phút để tự động đánh dấu `EXPIRED` cho các phiếu nháp quá 15 phút. |

#### B. Các dịch vụ xử lý AI Pipeline (`services/`, `utils/`, `constants/`)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `services/intent-classifier.service.ts` | Phân loại ý định thành 5 nhóm (`ADD_TRANSACTION`, `QUERY_SPENDING`, `CHITCHAT`, `OUT_OF_SCOPE`, `INTENT_UNCLEAR`): ưu tiên model `/intent`, dự phòng bộ luật rule-based tiếng Việt. |
| `services/entity-extractor.service.ts` | Trích xuất số tiền, ngày tháng, loại thu/chi, tên giao dịch, địa điểm bằng rule/regex tiếng Việt (dùng làm fallback cục bộ cực nhanh). |
| `services/category-classifier.service.ts` | Khớp giao dịch với danh mục phù hợp nhất trong ví của user (qua từ khóa `category-keywords.constant.ts` hoặc model `/category`). |
| `services/transaction-draft.service.ts` | Tổng hợp thành bản nháp hoàn chỉnh `fromText`, `fromTextMany` (tách nhiều giao dịch), `fromReceipt` (từ hóa đơn OCR). |
| `services/query-planner.service.ts` | Chọn hàm trong 10 hàm `CannedQueryFunction` và rút trích khoảng thời gian / danh mục (ưu tiên `/plan-query` qua LLM, fallback từ khóa). |
| `services/canned-query.registry.ts` | Chứa 10 hàm truy vấn số liệu thật kết nối trực tiếp `DashboardService` & `AccountsService` để đảm bảo khớp 100% với Dashboard chính. |
| `services/chart-builder.service.ts` | Chuẩn hóa dữ liệu thành payload vẽ Biểu đồ tròn (`buildPie`), Biểu đồ cột (`buildBar`) và So sánh (`buildComparison`). |
| `services/speech-to-text.service.ts` | Gọi endpoint `/stt` trên AI Service để chuyển file âm thanh thành chữ. |
| `services/ocr.service.ts` | Gọi endpoint `/ocr` trên AI Service để đọc chữ trên ảnh hóa đơn. |
| `services/mascot-context.service.ts` | Xác định nhân vật Mascot hiện tại và `systemPrompt` tương ứng theo tài sản ròng của user. |
| `services/mascot-tone.service.ts` | Sinh lời thoại theo đúng tính cách Mascot (ưu tiên Gemini BYOK/hệ thống -> `/generate` -> `MASCOT_VOICES` template). |
| `services/mascot-advice.service.ts` | Kiểm tra bộ quy tắc (`advice-rules.constant.ts`) sau khi lưu giao dịch thành công để gửi thêm lời khuyên tài chính phù hợp. |
| `services/chat-rate-limiter.service.ts` | Giới hạn tần suất gửi tin nhắn (30 tin/phút/user) tránh lạm dụng tài nguyên AI. |
| `utils/amount.parser.ts`, `utils/date.util.ts`, `utils/text.util.ts` | Các hàm tiện ích đọc số tiền tiếng Việt (*50k, 1tr2, nửa củ…*), chuẩn hóa ngày giờ Việt Nam và xử lý văn bản không dấu. |
| `constants/*.ts` (`ai-chat.constant.ts`, `mascot-templates.constant.ts`, `advice-rules.constant.ts`, `category-keywords.constant.ts`) | Cấu hình ngưỡng/giới hạn (TTL 15 phút, max file size, 30 req/min), kho lời thoại 7 Mascot, quy tắc lời khuyên và từ khóa danh mục. |

#### C. Lưu trữ, Dữ liệu & DTO (`entities/`, `repositories/`, `mapper/`, `dto/`, `enums/`, `interfaces/`, `exceptions/`)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `entities/chat-message.entity.ts` | Bảng `chat_messages` lưu lịch sử hội thoại theo ví, vai trò, loại tin, ý định, mascot và `payloadJson`. |
| `entities/pending-action.entity.ts` | Bảng `pending_actions` lưu phiếu nháp chờ duyệt, dữ liệu giao dịch (`toolInput`, `previewPayload`), hạn sử dụng `expiresAt` và `transactionId` sau khi chốt. |
| `repositories/chat-message.repository.ts` & `pending-action.repository.ts` | Truy vấn DB lịch sử chat (phân trang `beforeId`) và khóa hàng an toàn (`withLock`) khi xác nhận `PendingAction`. |
| `mapper/ai-chat.mapper.ts` | Chuyển đổi entity thành DTO phản hồi gọn sạch, tự gán trạng thái `EXPIRED` khi xem phiếu đã quá hạn. |
| `dto/request/*.ts` & `dto/response/*.ts` | Kiểm tra dữ liệu đầu vào (`SendMessageDto`, `SendMediaMessageDto`, `ExecutePendingActionDto`, `ChatHistoryQueryDto`) và định dạng JSON trả về. |
| `enums/*.ts`, `interfaces/ai-chat.types.ts`, `exceptions/ai-chat.exception.ts` | Khai báo enum (`AiIntent`, `ChatMessageType`, `ChatRole`, `PendingActionStatus`), kiểu dữ liệu dùng chung và các lỗi nghiệp vụ AI Chat. |

---

### 5.3. Phía Dịch vụ AI Python (`finora_ai/app/`)

| File | Vai trò dễ hiểu |
| :--- | :--- |
| `main.py` & `api/v1/router.py` | Điểm khởi chạy ứng dụng FastAPI, cấu hình CORS, middleware đo hiệu năng (`AIMetricsMiddleware`) và gắn toàn bộ router API. |
| `api/v1/model_gateway.py` | **Cổng API chính cho `finora_be` gọi sang**: cung cấp `/ocr`, `/stt`, `/intent`, `/category`, `/generate`, `/extract-transaction`, `/extract-transactions`, `/extract-receipt`, `/plan-query`, `/nlu/analyze`. |
| `api/v1/assistant.py`, `api/v1/ocr.py`, `api/v1/voice.py` | Các endpoint độc lập cho Persona Chat (`/assistant/personas`, `/assistant/chat`), bóc tách hóa đơn trực tiếp (`/ocr/receipt`) và voice receipt (`/voice/receipt`). |
| `services/nlp/nlp_service.py` | Bộ xử lý ngôn ngữ tự nhiên Hybrid Local-first (có cache TTL 10 phút trong RAM, luật tiếng Việt nhanh và gọi Gemini khi câu phức tạp). |
| `services/nlp/pii_masker.py` | Bộ lọc bảo mật: tự động che số điện thoại, email, số tài khoản, số thẻ, CCCD trước khi gửi văn bản ra Cloud LLM. |
| `services/ocr/ocr_unified_service.py`, `paddle_service.py`, `parser.py` | Đọc ảnh hóa đơn: ưu tiên Gemini Vision để nhận diện tiếng Việt chuẩn xác, dự phòng bằng **PaddleOCR** chạy cục bộ + bộ phân tích text hóa đơn. |
| `services/speech/stt_service.py` | Chuyển âm thanh thành văn bản: hỗ trợ model **Whisper (`faster-whisper`)** local và dự phòng bằng Gemini Audio. |
| `services/llm/gemini_svc.py`, `persona_service.py`, `prompts.py` | Lớp gọi Google Gemini, quản lý prompt hệ thống theo 7+1 tính cách Mascot, lập kế hoạch query và bóc tách JSON hóa đơn/giao dịch. |
| `schemas/request/*.py` & `schemas/response/*.py` | Định nghĩa cấu trúc dữ liệu Pydantic kiểm soát chặt đầu vào/đầu ra JSON của các API AI. |
| `core/config.py` & `core/metrics.py` | Cấu hình biến môi trường (`finora_ai`) và bộ ghi log metrics AI ra file JSONL. |
