# 3.6.2. NGHIỆP VỤ NHẬP GIAO DỊCH ĐA KÊNH & XÁC NHẬN, CHỈNH SỬA, LƯU GIAO DỊCH DO AI ĐỀ XUẤT

> **Dự án**: FINORA – Nền tảng Quản lý Tài chính Cá nhân Thông minh kết hợp AI, Gamification & Mạng xã hội  
> **Chuyên mục**: 3.6. Quản lý Giao dịch Tài chính & Trợ lý Thông minh  
> **Phân hệ**: 3.6.2. Nhập giao dịch đa kênh (Ngôn ngữ tự nhiên, Hình ảnh hóa đơn, Giọng nói) & Xác nhận, chỉnh sửa, lưu giao dịch do AI đề xuất  
> **Căn cứ kỹ thuật**:
> - `finora_mb`: `AiChatScreen`, `ChatInputBar`, `AiChatNotifier`, `ConfirmationPromptCard`, `EditTransactionDraftBottomSheet`
> - `finora_be`: `ChatModule`, `TransactionsModule`, `AccountsModule`, `BudgetsModule`, `PendingActionsService`, `TransactionDraftService`
> - `finora_ai`: FastAPI Microservice (PhoWhisper STT, PaddleOCR + Gemini Vision, PhoBERT Intent Classifier, Gemini Transaction Extractor)  
> **Cập nhật lần cuối**: 27/11/2026 – Phiên bản: 2.5 (Chuẩn Production Spec)

---

## MỤC LỤC
1. [TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ CỐT LÕI](#1-tổng-quan-hệ-thống--nguyên-tắc-nghiệp-vụ-cốt-lõi)
2. [SƠ ĐỒ KIẾN TRÚC & LUỒNG HOẠT ĐỘNG TOÀN DIỆN (MERMAID DIAGRAMS)](#2-sơ-đồ-kiến-trúc--luồng-hoạt-động-toàn-diện-mermaid-diagrams)
3. [ĐẶC TẢ CHI TIẾT 3 KÊNH NHẬP LIỆU ĐẦU VÀO](#3-đặc-tả-chi-tiết-3-kênh-nhập-liệu-đầu-vào)
   - [3.1. Kênh 1: Ngôn ngữ tự nhiên (Natural Language Chat Text)](#31-kênh-1-ngôn-ngữ-tự-nhiên-natural-language-chat-text)
   - [3.2. Kênh 2: Hình ảnh hóa đơn bán lẻ (Receipt Image OCR)](#32-kênh-2-hình-ảnh-hóa-đơn-bán-lẻ-receipt-image-ocr)
   - [3.3. Kênh 3: Giọng nói đàm thoại (Voice Speech-to-Text)](#33-kênh-3-giọng-nói-đàm-thoại-voice-speech-to-text)
4. [CƠ CHẾ KIỂM DUYỆT, CHỈNH SỬA & LƯU GIAO DỊCH (HUMAN-IN-THE-LOOP)](#4-cơ-chế-kiểm-duyệt-chỉnh-sửa--lưu-giao-dịch-human-in-the-loop)
   - [4.1. Bản ghi Pending Action & Vòng đời trạng thái](#41-bản-ghi-pending-action--vòng-đời-trạng-thái)
   - [4.2. Thẻ xem trước tương tác (Confirmation Prompt Card)](#42-thẻ-xem-trước-tương-tác-confirmation-prompt-card)
   - [4.3. Luồng chỉnh sửa thông tin giao dịch nháp (Edit Draft Sheet)](#43-luồng-chỉnh-sửa-thông-tin-giao-dịch-nháp-edit-draft-sheet)
   - [4.4. Quy trình Commit ghi sổ kế toán kép & Hậu xử lý](#44-quy-trình-commit-ghi-sổ-kế-toán-kép--hậu-xử-lý)
5. [ĐẶC TẢ HỆ THỐNG API BACKEND](#5-đặc-tả-hệ-thống-api-backend)
6. [XỬ LÝ NGOẠI LỆ, BIÊN AN TOÀN & CHỊU LỖI (FAULT TOLERANCE)](#6-xử-lý-ngoại-lệ-biên-an-toàn--chịu-lỗi-fault-tolerance)
7. [QUY CHUẨN TRẢI NGHIỆM GIAO DIỆN (UI/UX DESIGN GUIDELINES)](#7-quy-chuẩn-trải-nghiệm-giao-diện-uiux-design-guidelines)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ CỐT LÕI

### 1.1. Bản chất & Tầm nhìn nghiệp vụ
Nghiệp vụ **3.6.2. Nhập giao dịch đa kênh & Xác nhận, chỉnh sửa, lưu giao dịch do AI đề xuất** giải quyết triệt để rào cản lớn nhất của các ứng dụng quản lý chi tiêu truyền thống: **Sự lười biếng và tốn thời gian khi phải bấm qua 5-7 bước điền form thủ công** (chọn ngày, chọn tài khoản, chọn danh mục, gõ số tiền, gõ ghi chú).

Tại FINORA, người dùng có thể ghi nhận giao dịch tài chính thông qua **3 kênh nhập liệu trực giác tự nhiên**:
1. **Gõ câu đàm thoại tự nhiên** (VD: *"Trưa nay ăn bún chả 55k trả tiền mặt"*).
2. **Chụp hoặc tải ảnh hóa đơn, biên lai bán lẻ** (Siêu thị, nhà hàng, cây xăng, nhà thuốc...).
3. **Bấm giữ micro và nói câu chi tiêu** (VD: *"Vừa đổ xăng xe máy 90 nghìn quẹt thẻ Vietcombank"*).

---

### 1.2. Nguyên tắc An toàn Tuyệt đối: Human-in-the-Loop (HITL)
Trong hệ thống tài chính, sự sai lệch dù chỉ một con số $0$ cũng phá hỏng toàn bộ bảng cân đối kế toán và gây mất niềm tin nơi người dùng. Do đó, FINORA áp dụng nghiêm ngặt nguyên tắc:
* **KHÔNG BAO GIỜ tự ý ghi sổ kế toán ngay lập tức**: Khi AI bóc tách được các trường dữ liệu, hệ thống **không** gọi lệnh trừ tiền hay tạo bản ghi `transactions` chính thức ngay.
* **Cơ chế Bản nháp chờ duyệt (`PendingAction`)**: AI tạo một bản ghi chờ trong bảng `pending_actions` có thời hạn hiệu lực **15 phút**.
* **Quyền kiểm soát tối cao thuộc về người dùng**: Người dùng được nhìn thấy thẻ xem trước (Preview Card) với đầy đủ thông tin: Tên khoản chi, số tiền, tài khoản trừ tiền, danh mục, thời gian. Người dùng có toàn quyền:
  - **Xác nhận 1-chạm (`Confirm`)**: Đồng ý lưu nguyên trạng vào sổ cái.
  - **Chỉnh sửa linh hoạt (`Edit Draft`)**: Mở bảng điều khiển để sửa lại bất kỳ thông tin nào AI đoán chưa chuẩn trước khi lưu.
  - **Từ chối / Hủy bỏ (`Reject`)**: Hủy bỏ giao dịch nháp mà không ảnh hưởng đến số dư tài khoản.

---

### 1.3. Máy Trạng Thái Của Giao Dịch Nháp (Pending Action State Machine)

$$\text{User Input (Text / Image / Voice)} \longrightarrow \text{AI Entity Extraction} \longrightarrow \mathbf{PENDING} \begin{cases} \xrightarrow{\text{Bấm [Xác nhận lưu]}} & \mathbf{CONFIRMED} \rightarrow \text{Tạo Transaction thật \& Cập nhật số dư} \\ \xrightarrow{\text{Sửa rồi bấm [Lưu]}} & \mathbf{CONFIRMED} \rightarrow \text{Ghi đè Payload \& Tạo Transaction} \\ \xrightarrow{\text{Bấm [Hủy bỏ]}} & \mathbf{REJECTED} \rightarrow \text{Hủy bản nháp, bảo toàn số dư} \\ \xrightarrow{\text{Quá 15 phút không xử lý}} & \mathbf{EXPIRED} \rightarrow \text{Cron Job tự động hủy hiệu lực} \end{cases}$$

---

## 2. SƠ ĐỒ KIẾN TRÚC & LUỒNG HOẠT ĐỘNG TOÀN DIỆN (MERMAID DIAGRAMS)

### 2.1. Sơ đồ Hoạt động Phân làn (Activity Diagram with Swimlanes)

```mermaid
flowchart TD
    %% Làn 1: Người dùng
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        U1(["Bắt đầu"]) --> U2["Chọn 1 trong 3 phương thức:<br/>1. Gõ text tự nhiên<br/>2. Chụp/Tải ảnh hóa đơn<br/>3. Bấm giữ nói vào Micro"]
        U2 --> U3["Gửi dữ liệu vào khung chat"]
        U4["Nhận Thẻ Xem Trước (Preview Card)"] --> U5{"Hành động trên Thẻ?"}
        U5 -- "1. Đúng thông tin" --> U6["Bấm 'Xác nhận lưu'"]
        U5 -- "2. Muốn sửa lại" --> U7["Bấm 'Chỉnh sửa' (Icon Bút)<br/>-> Sửa số tiền/danh mục/ví<br/>-> Bấm 'Lưu thay đổi'"]
        U5 -- "3. Không muốn ghi" --> U8["Bấm 'Hủy bỏ'"]
        U5 -- "4. Quên tương tác" --> U9["Bỏ qua (> 15 phút)"]
    end

    %% Làn 2: Ứng dụng Di động
    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        U3 --> A1["ChatInputBar đóng gói Payload:<br/>(Text string / Image File / Audio File)"]
        A1 --> A2["Gửi HTTP POST Gateway:<br/>/api/v1/chat/messages hoặc /voice"]
        A3["Hiển thị Chat Bubble User<br/>+ Skeleton Loading 'AI đang phân tích...'"]
        A2 --> A3
        A4["Nhận phản hồi từ Gateway"] --> A5["Render Bubble Mascot<br/>+ ConfirmationPromptCard"]
        A5 --> U4
        U6 --> A6["Gửi POST /chat/pending-actions/:id/confirm"]
        U7 --> A7["Mở EditTransactionDraftBottomSheet<br/>Gửi PATCH /chat/pending-actions/:id<br/>sau đó gọi confirm"]
        U8 --> A8["Gửi POST /chat/pending-actions/:id/reject"]
        A9["Hiển thị Badge 'Đã ghi nhận thành công'<br/>kèm lời khuyên tài chính Mascot"] --> A10(["Kết thúc"])
    end

    %% Làn 3: Backend Gateway
    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        A2 --> B1{"Phân loại kiểu đầu vào?"}
        
        %% Nhánh Voice
        B1 -- "Voice Audio" --> B2["Upload Cloudinary /audio<br/>Gọi AI STT Service"]
        
        %% Nhánh Image
        B1 -- "Receipt Image" --> B3["Upload Cloudinary /receipts<br/>Gọi AI OCR Service"]
        
        %% Nhánh Text
        B1 -- "Text Chat" --> B4["Chuẩn hóa tiếng Việt & chuyển AI"]

        B5["Nhận Text chuẩn hóa"] --> B6["Gọi AI Transaction Extractor"]
        B7["Nhận thực thể từ AI:<br/>amount, category, type, note, date, account"] --> B8{"Số tiền hợp lệ?"}
        
        B8 -- "Thiếu số tiền" --> B9["Mascot tạo câu hỏi bổ sung số tiền"]
        B8 -- "Hợp lệ" --> B10["Đối chiếu tài khoản & danh mục ví"]
        B10 --> B11["Tạo PendingAction (Draft, TTL 15m)"]
        B11 --> B12["Tạo ChatMessage ASSISTANT<br/>Loại CONFIRMATION_PROMPT"]
        B12 --> A4

        %% Xử lý Confirm
        A6 --> B13{"Kiểm tra PendingAction?"}
        B13 -- "Còn hạn PENDING" --> B14["DB Transaction (ACID):<br/>1. Tạo Transaction chính thức<br/>2. Cập nhật số dư Account<br/>3. Đối soát Budget<br/>4. Đổi status = CONFIRMED"]
        B14 --> B15["Sinh phản hồi hoàn tất từ Mascot"]
        B15 --> A9

        %% Xử lý Reject
        A8 --> B16["Cập nhật status = REJECTED"]
        B16 --> A10

        %% Cron quét hết hạn
        B17["Cron Job (Mỗi 5 phút)"] --> B18["Quét bản ghi quá 15 phút<br/>Cập nhật status = EXPIRED"]
    end

    %% Làn 4: AI Microservice
    subgraph Lane_AI ["🤖 LÀN 4: DỊCH VỤ AI (FASTAPI & GEMINI)"]
        B2 --> D1["PhoWhisper / Gemini Audio:<br/>Chuyển giọng nói -> Văn bản"]
        D1 --> B5

        B3 --> D2["PaddleOCR Engine:<br/>Quét text & tọa độ hộp chữ"]
        D2 --> D3["Gemini Flash Vision:<br/>Bóc tách cấu trúc hóa đơn"]
        D3 --> B7

        B6 --> D4["Gemini 2.5 Flash:<br/>Bóc tách thực thể câu tự nhiên"]
        D4 --> B7
    end

    %% Làn 5: Cơ sở dữ liệu
    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        B11 --> E1[("Lưu pending_actions")]
        B12 --> E2[("Lưu chat_messages")]
        B14 --> E3[("Insert transactions<br/>Update accounts balance<br/>Update budget_periods")]
    end
```

---

### 2.2. Sơ đồ Tuần tự Chi tiết (End-to-End Master Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor User as 👤 Người dùng
    participant App as 📱 Mobile App (Flutter)
    participant Gateway as ⚙️ Gateway finora_be
    participant AI as 🤖 Microservice finora_ai
    participant DB as 💾 PostgreSQL DB

    %% Giai đoạn gửi dữ liệu
    User->>App: Gửi Text / Chụp Hóa đơn / Nói vào Micro
    App->>Gateway: POST /api/v1/chat/messages (hoặc /voice)
    
    alt Đầu vào là Giọng nói (Voice)
        Gateway->>AI: Chuyển Audio buffer -> Speech-to-Text
        AI-->>Gateway: Trả về văn bản nhận diện (Transcript)
    else Đầu vào là Hình ảnh (Receipt Image)
        Gateway->>AI: Chuyển Image -> PaddleOCR + Gemini Flash
        AI-->>Gateway: Trả về JSON bóc tách hóa đơn
    else Đầu vào là Văn bản thuần (Chat Text)
        Gateway->>AI: Gửi câu lệnh -> Gemini Extractor
        AI-->>Gateway: Trả về JSON thực thể giao dịch
    end

    %% Giai đoạn tạo Draft PendingAction
    Gateway->>DB: INSERT INTO pending_actions (status: 'PENDING', ttl: 15m)
    Gateway->>DB: INSERT INTO chat_messages (type: 'CONFIRMATION_PROMPT')
    Gateway-->>App: Trả về ChatMessage kèm confirmationCard Payload
    App-->>User: Hiển thị Bong bóng Chat + Thẻ Xem Trước Giao Dịch

    %% Giai đoạn Người dùng kiểm tra & tương tác
    alt Trường hợp 1: Người dùng bấm [Xác nhận lưu]
        User->>App: Chạm nút "Xác nhận lưu"
        App->>Gateway: POST /api/v1/chat/pending-actions/:id/confirm
        Gateway->>DB: Bắt đầu Transaction (Pessimistic Lock)
        Gateway->>DB: INSERT INTO transactions (...)
        Gateway->>DB: UPDATE accounts SET balance = balance - amount
        Gateway->>DB: UPDATE pending_actions SET status = 'CONFIRMED'
        Gateway->>DB: Commit Transaction
        Gateway-->>App: Trả về 200 OK + Transaction ID + Lời khen Mascot
        App-->>User: Hiển thị Thẻ màu xanh 'Đã ghi nhận' + Lời thoại Mascot
    else Trường hợp 2: Người dùng bấm [Chỉnh sửa]
        User->>App: Chạm icon Chỉnh sửa (Bút chì)
        App-->>User: Mở EditTransactionDraftBottomSheet
        User->>App: Sửa số tiền / đổi danh mục / đổi ví -> Bấm "Lưu thay đổi"
        App->>Gateway: PATCH /api/v1/chat/pending-actions/:id (Payload mới)
        Gateway->>DB: UPDATE pending_actions SET tool_input = newPayload
        App->>Gateway: POST /api/v1/chat/pending-actions/:id/confirm
        Gateway->>DB: Thực thi tạo Transaction theo thông tin đã chỉnh sửa
        Gateway-->>App: Trả về 200 OK
        App-->>User: Cập nhật giao diện thành công
    else Trường hợp 3: Người dùng bấm [Hủy bỏ]
        User->>App: Chạm nút "Hủy bỏ"
        App->>Gateway: POST /api/v1/chat/pending-actions/:id/reject
        Gateway->>DB: UPDATE pending_actions SET status = 'REJECTED'
        Gateway-->>App: Trả về 200 OK (Đã hủy)
        App-->>User: Chuyển thẻ sang trạng thái 'Đã hủy đề xuất'
    end
```

---

## 3. ĐẶC TẢ CHI TIẾT 3 KÊNH NHẬP LIỆU ĐẦU VÀO

### 3.1. Kênh 1: Ngôn ngữ tự nhiên (Natural Language Chat Text)

#### 3.1.1. Khả năng nhận diện ngữ cảnh tiếng Việt
Hệ thống sử dụng mô hình ngôn ngữ lớn (Google Gemini 2.5 Flash) kết hợp bộ quy tắc regex cục bộ (Local Rule Matching) để nhận dạng linh hoạt văn phong đời sống của người Việt:
* **Từ lóng và cách viết tắt số tiền**:
  - `50k`, `50 cành`, `50 xu` $\rightarrow 50.000\text{ VND}$.
  - `2 lít`, `2 xị` $\rightarrow 200.000\text{ VND}$.
  - `1 củ`, `1 triệu`, `1tr`, `1M` $\rightarrow 1.000.000\text{ VND}$.
  - `1tr5`, `1 củ rưỡi` $\rightarrow 1.500.000\text{ VND}$.
  - Chữ số viết bằng chữ: *"năm mươi lăm nghìn"*, *"hai triệu ba trăm ngàn"*.
* **Xác định loại giao dịch (`type`)**:
  - `EXPENSE`: "ăn", "uống", "mua", "trả tiền", "đổ xăng", "chi", "đóng tiền điện", "nạp netflix"...
  - `INCOME`: "lương về", "được thưởng", "sếp lì xì", "khách trả tiền dự án", "bán đồ cũ", "nhận chuyển khoản"...
* **Ánh xạ tài khoản nguồn tiền (`account`)**:
  - Nhận diện khi người dùng nhắc tên phương thức: *"qua ví momo"*, *"bằng thẻ vietcombank"*, *"trả tiền mặt"*, *"quẹt techcombank"*.
  - Nếu câu nói **không** nhắc đến tài khoản: Tự động gán vào **Tài khoản mặc định (Default Account)** của ví hiện tại.
* **Thời gian giao dịch (`transaction_date`)**:
  - Nhận diện mốc thời gian tương đối: *"hôm qua"*, *"hồi sáng"*, *"tối thứ 7"*, *"hôm 20 tháng 10"*.
  - Mặc định nếu không nhắc thời gian: Lấy thời điểm hiện tại `now()`.

#### 3.1.2. Ví dụ Prompt Bóc Tách Thực Thể (Few-Shot Prompting)
```json
{
  "user_text": "Sáng nay ăn phở Thìn 65k với uống cà phê Highland 45k thanh toán bằng MoMo",
  "ai_extracted_output": [
    {
      "name": "Ăn phở Thìn & Cà phê Highland",
      "amount": 110000,
      "type": "EXPENSE",
      "category_hint": "Ăn uống & Cà phê",
      "account_hint": "Ví MoMo Pay",
      "date": "2026-11-27T08:00:00Z",
      "confidence": 0.95
    }
  ]
}
```

---

### 3.2. Kênh 2: Hình ảnh hóa đơn bán lẻ (Receipt Image OCR)

#### 3.2.1. Pipeline Hybrid (PaddleOCR + Gemini Flash)
Hóa đơn bán lẻ in nhiệt tại Việt Nam thường mờ, nhăn, đứt nét và bố trí cột không cố định. Hệ thống xử lý qua 4 bước:
1. **Camera HUD Locket (Khung ngắm 1:1)**: Ứng dụng cung cấp giao diện chụp hình vuông với khung căn chỉnh hóa đơn màu xanh thương hiệu `#0072D6`. Ảnh được nén dung lượng vừa phải (JPEG quality 85, độ phân giải tối đa 1920px) trước khi gửi.
2. **PaddleOCR Engine (Nhận diện ký tự & Tọa độ hình học)**:
   - Module `DBNet` phát hiện các vùng chữ (Bounding Boxes).
   - Module `SVTR / CRNN` bóc tách văn bản tiếng Việt có dấu với chi phí token bằng 0.
3. **Gemini Flash Reasoning (Phân tích ngữ nghĩa & Chuẩn hóa JSON)**:
   - Nhận chuỗi ký tự kèm tọa độ từ PaddleOCR.
   - **Xác định Tổng tiền thanh toán thực tế**: Loại bỏ các dòng gây nhiễu như *"Tiền khách đưa: 500.000đ"*, *"Tiền thừa trả lại: 120.000đ"*, chỉ lấy dòng *"TỔNG CỘNG / TOTAL / THANH TOÁN"*.
   - **Trích xuất thực thể**: Tên địa điểm/cửa hàng (`merchant_name`), Ngày giờ in phiếu (`scanned_at`), Chi tiết danh sách món hàng (`items`).
4. **Đối chiếu danh mục người dùng**: Hệ thống tự động so khớp tên cửa hàng/món hàng vào danh mục cá nhân của người dùng (VD: *WinMart* $\rightarrow$ Ăn uống & Mua sắm; *Petrolimex* $\rightarrow$ Di chuyển & Xăng xe; *Pharmacity* $\rightarrow$ Sức khỏe & Y tế).

```
[ Ảnh chụp hóa đơn ] ──► [ PaddleOCR: Bounding Boxes ] ──► [ Gemini Flash: Semantic Extraction ] ──► [ Thẻ Preview Xác Nhận ]
```

---

### 3.3. Kênh 3: Giọng nói đàm thoại (Voice Speech-to-Text)

#### 3.3.1. Luồng tiếp nhận âm thanh trên ứng dụng di động
1. **Thao tác nhấn giữ micro (Hold to Record)**:
   - Người dùng bấm giữ icon Micro trên `ChatInputBar`. Giao diện hiển thị sóng âm động (Audio Waveform Animation) và bộ đếm giây thời gian thực.
   - Khi buông tay: Hệ thống dừng ghi âm, tự động đóng gói file âm thanh `.m4a` hoặc `.wav` (tần số lấy mẫu 16kHz, mono).
   - Nếu thời lượng thu âm $< 0.8$ giây: Hủy ghi âm và hiện tooltip *"Nhấn giữ để nói"*.
   - Nếu trượt tay sang trái: Hủy bỏ ghi âm (Slide to cancel).
2. **Xử lý Chuyển đổi Giọng nói sang Chữ (Speech-to-Text Pipeline)**:
   - File âm thanh được upload an toàn lên Cloudinary thư mục `/audio`.
   - Audio buffer được gửi tới microservice AI chạy mô hình **PhoWhisper / Gemini Audio**.
   - Kết quả trả về chuỗi văn bản tiếng Việt đầy đủ dấu câu và ngữ cảnh (VD: *"Hôm nay đi siêu thị hết bốn trăm năm mươi nghìn quẹt thẻ vietcombank"*).
3. **Chuyển tiếp tự động**: Chuỗi văn bản vừa nhận diện được đưa ngay vào luồng bóc tách giao dịch tự nhiên (Kênh 1) mà không đòi hỏi người dùng phải gõ lại một chữ nào.

---

## 4. CƠ CHẾ KIỂM DUYỆT, CHỈNH SỬA & LƯU GIAO DỊCH (HUMAN-IN-THE-LOOP)

### 4.1. Bản ghi Pending Action & Vòng đời trạng thái

Cấu trúc bản ghi lưu trong bảng `pending_actions`:
```typescript
interface PendingActionEntity {
  id: string;                       // UUID v4
  userId: string;                   // ID người dùng sở hữu
  walletId: string;                 // ID ví nguồn
  chatMessageId?: string;           // ID bong bóng chat chứa thẻ xem trước
  transactionId?: string;           // ID giao dịch chính thức (sau khi confirm)
  toolName: 'create_transaction';   // Loại hành động được đề xuất
  status: 'PENDING' | 'CONFIRMED' | 'REJECTED' | 'EXPIRED';
  expiresAt: Date;                  // Thời điểm hết hạn (now + 15 phút)
  toolInput: {                      // Dữ liệu thô gửi sang Service
    amount: number;
    categoryId: string;
    accountId: string;
    name: string;
    note?: string;
    transactionDate: string;
    receiptImageUrl?: string;
  };
  previewPayload: {                 // Dữ liệu trực quan hóa hiển thị lên Card
    amount: number;
    categoryName: string;
    categoryIcon: string;
    categoryColor: string;
    accountName: string;
    accountType: string;
    date: string;
    prompt: string;
  };
}
```

---

### 4.2. Thẻ xem trước tương tác (Confirmation Prompt Card)

Giao diện thẻ xem trước được nhúng trực tiếp trong bong bóng chat của Mascot (`ConfirmationPromptCard`):
* **Phần đầu (Header)**:
  - Icon tròn bo góc của Danh mục chi tiêu kèm màu sắc đại diện (VD: Màu cam `#F59E0B` cho Ăn uống).
  - Tên giao dịch do AI sinh ra (VD: *"Bún chả Hương Liên"*).
  - Badge nguồn nhập liệu: `[Giọng nói]`, `[Quét hóa đơn OCR]`, `[Nhập chat]`.
* **Phần giữa (Body)**:
  - **Số tiền nổi bật**: Font chữ lớn (`fontSize: 24, fontWeight: FontWeight.w800`), màu sắc rõ ràng (Đỏ nếu là Chi phí, Xanh lá nếu là Thu nhập).
  - Thẻ nguồn tiền: Icon ngân hàng/ví điện tử kèm tên tài khoản (VD: `[VCB] Vietcombank DigiBank`).
  - Ngày giờ giao dịch và ghi chú chi tiết.
* **Phần hành động (Action Buttons)**:
  - **Nút [Xác nhận lưu]**: Nền xanh thương hiệu `AppColors.primary` (`#0072D6`), chữ trắng in đậm, icon checkmark. Bấm vào lập tức kích hoạt luồng lưu.
  - **Nút [Chỉnh sửa] (Icon Cây bút)**: Nền trong suốt hoặc viền xám nhẹ. Bấm vào mở Bottom Sheet chỉnh sửa.
  - **Nút [Hủy bỏ] (Icon Thùng rác / Dấu x)**: Từ chối đề xuất của AI.

---

### 4.3. Luồng chỉnh sửa thông tin giao dịch nháp (Edit Draft Sheet)

Khi người dùng bấm vào icon **Cây bút [Chỉnh sửa]**:
1. Ứng dụng hiển thị `EditTransactionDraftBottomSheet` trượt từ đáy màn hình lên.
2. Các trường dữ liệu hiện tại của bản nháp được điền sẵn vào Form:
   - **Số tiền**: Bàn phím số tài chính cho phép sửa đổi nhanh.
   - **Tên khoản chi & Ghi chú**: TextField văn bản.
   - **Bộ chọn Danh mục (Category Picker)**: Dạng lưới icon các danh mục khả dụng trong ví.
   - **Bộ chọn Tài khoản nguồn (Account Picker)**: Danh sách thẻ ngân hàng, ví MoMo, tiền mặt kèm số dư hiện tại.
   - **Bộ chọn Ngày giờ (DateTime Picker)**: Lịch chọn ngày thực hiện giao dịch.
3. Khi người dùng bấm **"Lưu thay đổi & Xác nhận"**:
   - Ứng dụng gọi API `PATCH /api/v1/chat/pending-actions/:id` để ghi đè `toolInput` mới.
   - Ngay sau đó gọi tiếp API `POST /api/v1/chat/pending-actions/:id/confirm` để hoàn tất ghi nhận.
   - Thẻ xem trước trong khung chat tự động cập nhật lại các thông số mới và chuyển sang trạng thái xanh **"Đã ghi nhận thành công"**.

---

### 4.4. Quy trình Commit ghi sổ kế toán kép & Hậu xử lý

Khi API Confirm được kích hoạt, Backend NestJS thực thi tuần tự trong **1 Database ACID Transaction** có khóa bi quan (`Pessimistic Write Lock`):
1. **Kiểm tra trạng thái bản nháp**:
   - Truy vấn `SELECT * FROM pending_actions WHERE id = :id FOR UPDATE`.
   - Nếu `status !== 'PENDING'` hoặc `expiresAt < now()`: Bắn lỗi `InvalidActionStatusException` (Ngăn chặn tình trạng bấm xác nhận 2 lần hoặc xác nhận bản nháp đã hủy).
2. **Khởi tạo bản ghi giao dịch chính thức (`transactions`)**:
   - Ghi nhận `amount`, `accountId`, `categoryId`, `created_by`, `type`, `source` (`VOICE` / `RECEIPT_SCAN` / `CHAT_TEXT`), `status = 'CONFIRMED'`.
3. **Cập nhật số dư tài khoản (`accounts`)**:
   - Nếu `type == 'EXPENSE'`: $\text{Balance} = \text{Balance} - \text{Amount}$.
   - Nếu `type == 'INCOME'`: $\text{Balance} = \text{Balance} + \text{Amount}$.
4. **Đối soát & Cập nhật tiến độ ngân sách (`budget_periods`)**:
   - Tìm kiếm ngân sách tháng đang hoạt động tương ứng với `categoryId` của ví.
   - Cộng dồn $\text{spent\_amount} = \text{spent\_amount} + \text{amount}$.
   - **Kiểm tra ngưỡng cảnh báo**:
     - Nếu $\text{spent\_amount} \ge 80\% \text{ limit}$: Bắn thông báo `BUDGET_WARNING`.
     - Nếu $\text{spent\_amount} \ge 100\% \text{ limit}$: Bắn thông báo `BUDGET_EXCEEDED`.
5. **Cập nhật trạng thái bản nháp**:
   - Gán `pending_actions.status = 'CONFIRMED'`.
   - Gán `pending_actions.transaction_id = newTransaction.id`.
6. **Kích hoạt phản hồi cá nhân hóa từ Linh vật (Mascot Persona Advice)**:
   - Tùy theo hạn mức ngân sách và tình hình tài sản, Mascot hiện tại của người dùng (Penny, Nora, Rolly, Jade, Midas...) sẽ phát một câu thoại chúc mừng hoặc nhắc nhở chi tiêu tiết chế (VD: *"Mình đã ghi nhận khoản chi 55k rồi nhé! Ngân sách ăn uống tháng này của bạn còn 2.800.000đ, vẫn rất an toàn!"*).

---

## 5. ĐẶC TẢ HỆ THỐNG API BACKEND

### 5.1. Bảng Tổng hợp 6 Endpoints Nghiệp vụ
| STT | Phương thức | Đường dẫn API | Mô tả nghiệp vụ |
| :---: | :---: | :--- | :--- |
| **1** | `POST` | `/api/v1/chat/messages` | Tiếp nhận tin nhắn văn bản hoặc link ảnh hóa đơn, gọi AI trích xuất và tạo bản nháp `PendingAction`. |
| **2** | `POST` | `/api/v1/chat/voice` | Tiếp nhận file âm thanh (`multipart/form-data`), chạy STT và tự động chuyển sang luồng tạo bản nháp. |
| **3** | `GET` | `/api/v1/chat/pending-actions/:id` | Truy vấn thông tin chi tiết của một bản nháp giao dịch chờ duyệt. |
| **4** | `PATCH` | `/api/v1/chat/pending-actions/:id` | Chỉnh sửa nội dung bản nháp (số tiền, danh mục, tài khoản, ghi chú) trước khi xác nhận. |
| **5** | `POST` | `/api/v1/chat/pending-actions/:id/confirm` | **Xác nhận chính thức ghi sổ kế toán**: trừ tiền tài khoản, cập nhật ngân sách, sinh giao dịch thật. |
| **6** | `POST` | `/api/v1/chat/pending-actions/:id/reject` | Người dùng từ chối / hủy bỏ bản nháp đề xuất. |

---

### 5.2. Đặc tả Chi tiết API Confirm: `POST /api/v1/chat/pending-actions/:id/confirm`

#### Header
* `Authorization`: `Bearer <Access_Token>`
* `Content-Type`: `application/json`

#### Response Thành công (`200 OK`)
```json
{
  "statusCode": 200,
  "message": "Xác nhận và ghi nhận giao dịch thành công",
  "data": {
    "actionId": "e2a1b4c3-1111-4222-a333-555555555555",
    "status": "CONFIRMED",
    "transaction": {
      "id": "7f8a9b0c-1234-4567-89ab-cdef01234567",
      "name": "Ăn trưa bún chả Hương Liên",
      "amount": 55000,
      "type": "EXPENSE",
      "currency": "VND",
      "source": "VOICE",
      "status": "CONFIRMED",
      "account": {
        "id": "c1111111-1111-4111-a111-111111111111",
        "name": "Tiền Mặt Sẵn Có",
        "newBalance": 7945000
      },
      "category": {
        "id": "d1000000-0000-4000-a000-000000000001",
        "name": "Ăn uống & Cà phê"
      },
      "transactionDate": "2026-11-27T12:30:00Z"
    },
    "budgetImpact": {
      "budgetId": "b1111111-2222-3333-4444-555555555555",
      "limitAmount": 7000000,
      "spentAmount": 4255000,
      "remainingAmount": 2745000,
      "percentageSpent": 60.78,
      "warningLevel": "NORMAL"
    },
    "mascotFeedback": {
      "mascotId": "jade",
      "mascotName": "Jade",
      "avatarUrl": "assets/mascots/jade.png",
      "message": "Mình đã ghi nhận bữa ăn 55.000 ₫ vào sổ tiền mặt. Ngân sách ăn uống tháng này của bạn vẫn còn 2.745.000 ₫, phong độ tài chính rất ổn định!"
    }
  }
}
```

---

## 6. XỬ LÝ NGOẠI LỆ, BIÊN AN TOÀN & CHỊU LỖI (FAULT TOLERANCE)

1. **Kiểm soát Ngưỡng Số tiền Bất thường (Anomaly Thresholds)**:
   - **Số tiền quá nhỏ**: Nếu $\text{Amount} < 1.000\text{ VND} \rightarrow$ AI từ chối bóc tách và phản hồi câu hỏi lại (tránh nhiễu số lượng món ăn hoặc số thứ tự bàn ăn).
   - **Số tiền quá lớn**: Nếu $\text{Amount} > 100.000.000.000\text{ VND}$ (Một trăm tỷ) $\rightarrow$ Hệ thống cảnh báo đỏ yêu cầu người dùng xác nhận đặc biệt.
2. **Xử lý Hóa đơn Mờ / Thiếu Nội dung (Low Quality OCR)**:
   - Nếu PaddleOCR phát hiện ít hơn 3 từ có nghĩa trên ảnh $\rightarrow$ Ném lỗi `UnreadableReceiptException`. AI gửi tin nhắn: *"Ảnh hóa đơn bị mờ hoặc không có chữ. Bạn vui lòng chụp lại rõ nét hơn hoặc nhập nhanh bằng văn bản giúp mình nhé!"*.
3. **Cơ chế Chống Spam & Giới hạn Tần suất (Rate Limiting)**:
   - Áp dụng `ThrottlerGuard` cho kênh AI: Tối đa **15 yêu cầu / phút** đối với Text và **5 yêu cầu / phút** đối với Voice/Ảnh nhằm tránh lạm dụng chi phí token API Gemini.
4. **Cơ chế Idempotency Key (Chống bấm đúp tạo 2 giao dịch trùng)**:
   - Khi người dùng bấm nút "Xác nhận", ứng dụng mobile lập tức vô hiệu hóa nút bấm (`disabled state`) và hiển thị Spinner vòng xoay.
   - Bản ghi `pending_actions` dùng cờ khóa trạng thái tức thì, ngăn ngừa race-condition nếu có 2 request gửi tới server cùng một tích tắc.
5. **Cơ chế Quét Tự Động Hết Hạn (Auto-Expire Cron Job)**:
   - Định kỳ mỗi 5 phút, NestJS Schedule quét các bản ghi `pending_actions` có `status == 'PENDING'` và `expiresAt < now()`.
   - Cập nhật trạng thái thành `'EXPIRED'`. Nếu người dùng mở lại khung chat cũ sau vài ngày và bấm nút, giao diện hiển thị: *"Đề xuất giao dịch này đã hết hạn sau 15 phút, vui lòng nhập lại"*.

---

## 7. QUY CHUẨN TRẢI NGHIỆM GIAO DIỆN (UI/UX DESIGN GUIDELINES)

Theo quy định thiết kế hệ thống FINORA ([`GEMINI.md`](file:///f:/Project/FINORA/GEMINI.md)):
1. **Màu sắc & Nhận diện thương hiệu**:
   - Màu chủ đạo hành động (CTA Primary): `#0072D6` (`AppColors.primary`).
   - Màu chi tiêu (`EXPENSE`): Đỏ cam cảnh báo `#EF4444`.
   - Màu thu nhập (`INCOME`): Xanh lục tích cực `#10B981`.
   - Hỗ trợ hoàn hảo cả 2 chế độ **Light Mode** và **Dark Mode**.
2. **Bo góc & Đóng gói Thẻ**:
   - Thẻ `ConfirmationPromptCard` sử dụng bo góc **16px - 18px** theo chuẩn FinTech hiện đại.
   - Viền thẻ sử dụng `AppColors.lightBorder` / `AppColors.darkBorder`.
3. **Đồng bộ Linh vật (Mascot Synchronicity)**:
   - Toàn bộ câu chào, câu hỏi xác nhận và lời khuyên trên thẻ đều phải mang danh xưng và hình ảnh đại diện của **Linh vật hiện tại của người dùng** (Penny, Nora, Rolly, Jade, Midas...).
   - Không được hardcode tên linh vật Nora khi tài sản ròng của người dùng đang thuộc cấp bậc Penny hoặc Jade.
4. **Tối ưu thao tác người dùng (Zero-Friction)**:
   - Nút **[Xác nhận lưu]** luôn được đặt ở vị trí thuận tiện nhất cho ngón tay cái (bên phải hoặc full-width ở đáy thẻ).
   - Icon chỉnh sửa luôn đi kèm tooltip rõ ràng, chuyển tiếp mượt mà vào `BottomSheet` mà không làm mất nội dung đang đàm thoại trong khung chat.
