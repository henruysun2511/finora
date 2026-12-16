# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE TRỢ LÝ AI (AI CHATBOT & ROLLY COPILOT)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Tầm nhìn
Module **Trợ lý AI (Rolly Copilot)** biến FINORA thành một **Cố vấn Tài chính Cá nhân Thông minh (Autonomous Financial Assistant)**:
1. **Ghi chép giao dịch bằng đàm thoại tự nhiên (Conversational Logging)**:
   - Người dùng không cần phải bấm qua nhiều bước chọn ví, chọn danh mục, gõ số tiền. Chỉ cần gõ hoặc nói: *"Hôm nay ăn phở Thìn 65k trả bằng Vietcombank"*, hoặc gửi ảnh hóa đơn/biên lai $\rightarrow$ AI tự động trích xuất toàn bộ thực thể (`amount`, `category`, `account`, `note`, `date`).
2. **Cơ chế An toàn Xác nhận Trước (Human-in-the-Loop Confirmation)**:
   - **Tuyệt đối không tự ý ghi tiền vào DB**: Khi AI phân tích thấy ý định tạo giao dịch hoặc chuyển tiền, AI sẽ **KHÔNG** tự ý gọi ghi sổ ngay, mà tạo một bản ghi chờ (`PendingAction`) và hiển thị thẻ xem trước (`TRANSACTION_CONFIRMATION`) trong khung chat.
   - Chỉ khi người dùng bấm nút **"Xác nhận"** $\rightarrow$ Hệ thống mới thực sự ghi nhận giao dịch và trừ tiền tài khoản.
3. **Truy vấn & Trực quan hóa dữ liệu (Function Calling & Data Viz)**:
   - Người dùng hỏi: *"Tháng này tao tiêu bao nhiêu tiền cà phê?"*, *"So sánh thu chi tuần này với tuần trước"* $\rightarrow$ AI tự động gọi các tool truy vấn dữ liệu nội bộ và phản hồi kèm biểu đồ tròn (`CHART`), biểu đồ cột hoặc thẻ thống kê (`STAT_CARD`).
4. **Nhân cách hóa Linh vật (AI Persona & Mascot)**:
   - Trợ lý **Rolly** có nhiều phong cách giao tiếp tùy chỉnh: *Hài hước/Gen Z, Nghiêm khắc/Tiết kiệm cực đoan, Cố vấn tài chính chuyên nghiệp, hoặc Động viên tích cực*.

---

### 1.2. Phân loại Loại Tin nhắn Chatbot (`ChatMessageType`)
Trong bảng `chat_messages`, mỗi tin nhắn phản hồi của AI có thể chứa định dạng trực quan phong phú:
* `TEXT`: Văn bản đàm thoại thông thường.
* `CHART`: Chứa cấu trúc dữ liệu JSON để Frontend vẽ biểu đồ tròn (Pie Chart tỷ trọng chi tiêu) hoặc biểu đồ cột (Bar Chart so sánh).
* `STAT_CARD`: Thẻ tóm tắt tài chính (Tổng tài sản, Số dư, Hạn mức ngân sách còn lại).
* `TRANSACTION_CONFIRMATION`: Thẻ giao dịch chờ xác nhận kèm nút [Xác nhận] / [Hủy bỏ].
* `REPORT`: Bản tóm tắt tài chính tuần/tháng có đánh giá và lời khuyên.

---

### 1.3. Vòng đời Hành động Chờ duyệt (`PendingActionStatus`)
Khi AI đề xuất một hành động có ảnh hưởng đến tiền bạc:
$$\text{PENDING (Chờ người dùng duyệt)} \longrightarrow \begin{cases} \text{CONFIRMED} & \text{(Bấm Đồng ý } \rightarrow \text{ Thực thi tạo Transaction thật)} \\ \text{REJECTED} & \text{(Bấm Hủy } \rightarrow \text{ Hủy bỏ đề xuất)} \\ \text{EXPIRED} & \text{(Sau 15 phút không thao tác } \rightarrow \text{ Tự hết hạn)} \end{cases}$$

---

## 2. DANH SÁCH CHỨC NĂNG (FEATURE LIST)

### 💬 Nhóm 1: Trò chuyện & Đàm thoại Tài chính (Chat Interface)
* **Gửi tin nhắn văn bản & hình ảnh hóa đơn**: Tiếp nhận câu hỏi, hình ảnh hóa đơn (OCR) hoặc giọng nói chuyển thành văn bản (Speech-to-Text).
* **Quản lý lịch sử hội thoại (Chat History)**: Lưu trữ lịch sử tin nhắn đàm thoại theo từng người dùng và từng ví.
* **Làm mới phiên trò chuyện (Reset / Clear Session)**: Xóa trắng ngữ cảnh để bắt đầu một chủ đề tài chính mới.

### ⚡ Nhóm 2: Nhận diện Ý định & Hành động Chờ (Intent & Pending Actions)
* **Trích xuất thông tin giao dịch tự động**: Tự động nhận diện số tiền, tên món đồ, danh mục tương ứng, tài khoản nguồn.
* **Thẻ xác nhận tương tác 1-Click**: Hiển thị thẻ giao dịch xem trước ngay trong bong bóng chat.
* **Xác nhận thực thi (`Confirm Action`)**: Người dùng bấm Đồng ý $\rightarrow$ Tự động gọi `TransactionsService.createTransaction`.
* **Từ chối đề xuất (`Reject Action`)**: Người dùng bấm Hủy $\rightarrow$ Hủy bỏ đề xuất, AI phản hồi ghi nhận.

### 📊 Nhóm 3: Phân tích & Trả lời bằng Biểu đồ (Smart Insights)
* **Truy vấn số liệu thông minh (Function Calling)**:
  - Hỏi số dư các tài khoản.
  - Hỏi tổng chi tiêu theo danh mục, theo tuần, tháng.
  - Hỏi tiến độ ngân sách và cảnh báo vượt hạn mức.
* **Render biểu đồ trực tiếp trong khung chat**: Trả về dữ liệu cấu trúc để Mobile/Web render biểu đồ tương tác mượt mà.

### 🎭 Nhóm 4: Phong cách Giao tiếp & Cấp bậc Mascot (Persona & Tiers)
* **Tùy chọn phong cách Rolly (AI Persona)**: Chọn phong cách giao tiếp yêu thích (Nghiêm túc, Hài hước, Tiết kiệm gắt gao).
* **Danh hiệu Mascot theo tài sản ròng**: Linh vật Rolly tiến hóa cấp bậc theo mức độ tích lũy tài sản của người dùng.

---

## 3. DANH SÁCH TỔNG QUÁT 7 APIS

```
[Màn hình Khung chat Trợ lý Rolly] ──► 1. POST   /api/v1/chat/messages (Gửi tin nhắn / Gửi ảnh hóa đơn)
  ├── Xem lịch sử trò chuyện ────────► 2. GET    /api/v1/chat/messages (Phân trang lịch sử chat)
  ├── Làm mới / Xóa lịch sử chat ────► 3. DELETE /api/v1/chat/messages (Clear hội thoại)
  │
  ├── Thẻ xác nhận trong chat
  │     ├── Nút "Xác nhận ghi chép" ─► 4. POST   /api/v1/chat/pending-actions/:id/confirm
  │     └── Nút "Hủy bỏ" ────────────► 5. POST   /api/v1/chat/pending-actions/:id/reject
  │
[Màn hình Cài đặt Trợ lý Rolly]
  ├── Xem danh sách phong cách ──────► 6. GET    /api/v1/chat/personas
  └── Đổi phong cách giao tiếp ──────► 7. PATCH  /api/v1/chat/persona
```

---

## 4. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `POST /api/v1/chat/messages` — Gửi tin nhắn đến AI Rolly

* **Mô tả nghiệp vụ**: Nhận tin nhắn văn bản (hoặc text từ voice / OCR hóa đơn) từ người dùng, gọi LLM (Google Gemini / OpenAI) với System Prompt kèm Persona của người dùng và các Tools nội bộ (Function Calling). Trả về câu trả lời của AI kèm định dạng trực quan (text, chart, hoặc confirmation card).
* **Ngữ cảnh sử dụng trên UI**: Khung chat chính với trợ lý AI Rolly.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`).

#### Input Specification (`SendChatMessageDto`)
```json
{
  "walletId": "3fa85f64-5717-4562-b3fc-2c963f66afa6",
  "message": "Trưa nay ăn bún chả 55k thanh toán bằng ví MoMo",
  "receiptImageUrl": null
}
```

#### Logic xử lý Step-by-Step
1. Lưu tin nhắn của người dùng vào bảng `chat_messages` với `role = 'USER'`, `messageType = 'TEXT'`.
2. Lấy ngữ cảnh hội thoại:
   - 10 tin nhắn gần nhất trong phiên chat của user.
   - Persona hiện tại của user (ví dụ: *Nghiêm khắc, Tiết kiệm*).
   - Danh sách tài khoản và danh mục hiện có trong ví để làm danh mục ánh xạ chuẩn (Context Prompt).
3. Gọi LLM với Function Calling:
   - **Nếu ý định là Ghi chép giao dịch (Log Expense)**:
     - AI trích xuất: `name: "Ăn bún chả"`, `amount: 55000`, `category: "Ăn uống"`, `account: "MoMo"`.
     - Tạo 1 bản ghi trong bảng `pending_actions`:
       - `toolName`: `'CREATE_TRANSACTION'`.
       - `toolInput`: `{ name, amount, categoryId, accountId, type: 'EXPENSE' }`.
       - `previewPayload`: `{ title: "Ăn bún chả", amountFormatted: "55.000₫", accountName: "Ví MoMo", categoryName: "Ăn uống" }`.
       - `expiresAt`: `NOW() + 15 phút`.
       - `status`: `'PENDING'`.
     - Lưu tin nhắn AI với `role = 'ASSISTANT'`, `messageType = 'TRANSACTION_CONFIRMATION'`, `payloadJson = { pendingActionId: pendingAction.id, preview: ... }`.
   - **Nếu ý định là Truy vấn số liệu (Query Stats/Chart)**:
     - AI gọi tool nội bộ lấy tổng chi tiêu và tỷ trọng.
     - Lưu tin nhắn AI với `messageType = 'CHART'`, `payloadJson` chứa dữ liệu vẽ biểu đồ tròn/cột.
   - **Nếu là Tán gẫu / Lời khuyên tài chính thông thường**:
     - Lưu tin nhắn AI với `messageType = 'TEXT'`.
4. Trả về `ChatMessageResponseDto` cho Client.

#### Output Specification (HTTP 200 OK - Trường hợp đề xuất giao dịch)
```json
{
  "id": "msg-ai-001",
  "role": "ASSISTANT",
  "messageType": "TRANSACTION_CONFIRMATION",
  "textContent": "Mình đã ghi nhận khoản ăn bún chả 55.000₫ của bạn. Bạn hãy kiểm tra lại và bấm xác nhận nhé!",
  "payloadJson": {
    "pendingActionId": "pa-999-uuid",
    "preview": {
      "name": "Ăn bún chả",
      "amount": 55000,
      "amountFormatted": "55.000₫",
      "categoryName": "Ăn uống",
      "accountName": "Ví MoMo",
      "type": "EXPENSE"
    },
    "expiresAt": "2026-10-18T18:35:00.000Z"
  },
  "createdAt": "2026-10-18T18:20:00.000Z"
}
```

---

### API 2: `GET /api/v1/chat/messages` — Lấy lịch sử trò chuyện với AI

* **Mô tả nghiệp vụ**: Lấy danh sách các tin nhắn đã trò chuyện với AI Rolly trong ví hiện tại, sắp xếp theo thời gian để hiển thị khung chat.
* **Input Specification**: `walletId` (UUID), `page` (Number, mặc định 1), `limit` (Number, mặc định 30).
* **Output Specification (HTTP 200 OK)**: Danh sách phân trang các `ChatMessageResponseDto`.

---

### API 3: `DELETE /api/v1/chat/messages` — Làm mới phiên trò chuyện (Clear Chat)

* **Mô tả nghiệp vụ**: Xóa toàn bộ lịch sử chat cũ để bắt đầu một phiên đàm thoại mới hoàn toàn sạch sẽ.
* **Logic xử lý**:
  - Xóa mềm toàn bộ bản ghi trong `chat_messages` của `currentUserId` trên `walletId`.
  - Hủy các `pending_actions` đang ở trạng thái `PENDING`.
  - Trả về `{ "success": true, "message": "Đã làm mới phiên trò chuyện với Rolly" }`.

---

### API 4: `POST /api/v1/chat/pending-actions/:id/confirm` — Xác nhận thực thi hành động AI

* **Mô tả nghiệp vụ**: Người dùng bấm nút **"Xác nhận ghi chép"** trên thẻ giao dịch mà AI đã chuẩn bị.
* **Ngữ cảnh sử dụng trên UI**: Nút bấm màu xanh trên thẻ xác nhận trong khung chat.
* **Xác thực & Quyền**: Chỉ người sở hữu `pendingAction.userId === currentUserId` mới có quyền duyệt.

#### Logic xử lý Step-by-Step (Bắt buộc trong 1 DB Transaction ACID)
1. Tìm `pending_action` theo `id`. Nếu không thấy $\rightarrow$ Ném `PendingActionNotFoundException` (404).
2. Kiểm tra trạng thái:
   - Nếu `status !== 'PENDING'` $\rightarrow$ Ném lỗi `PendingActionAlreadyHandledException` (400): *"Hành động này đã được xử lý hoặc đã bị hủy"*.
   - Nếu `expiresAt < CURRENT_TIMESTAMP` $\rightarrow$ Đổi `status = 'EXPIRED'`, ném lỗi `PendingActionExpiredException` (400): *"Yêu cầu xác nhận đã hết hạn (quá 15 phút)"*.
3. Dựa vào `toolName`, thực thi hành động nghiệp vụ tương ứng:
   - Nếu `toolName === 'CREATE_TRANSACTION'`:
     - Gọi [TransactionsService.createTransaction](file:///f:/Project/FINORA/finora_be/src/modules/transactions/transactions.service.ts#L43): tạo giao dịch thật và cập nhật số dư tài khoản an toàn (Pessimistic Lock).
     - Gắn `chatMessageId` vào giao dịch để liên kết nguồn gốc từ chat.
4. Cập nhật `pendingAction.status = 'CONFIRMED'`.
5. Tạo 1 tin nhắn phản hồi tiếp theo của AI: *"Tuyệt vời! Giao dịch đã được lưu thành công vào ví của bạn."*.
6. Trả về kết quả giao dịch vừa tạo thành công (HTTP 200 OK).

---

### API 5: `POST /api/v1/chat/pending-actions/:id/reject` — Hủy bỏ hành động AI đề xuất

* **Mô tả nghiệp vụ**: Người dùng bấm nút **"Hủy bỏ"** trên thẻ đề xuất giao dịch nếu AI nhận diện sai hoặc đổi ý không muốn ghi nữa.
* **Logic xử lý**:
  1. Kiểm tra tồn tại và quyền sở hữu.
  2. Cập nhật `pendingAction.status = 'REJECTED'`.
  3. Trả về `{ "success": true, "message": "Đã hủy bỏ hành động" }`.

---

### API 6: `GET /api/v1/chat/personas` — Danh sách phong cách giao tiếp của Rolly

* **Mô tả nghiệp vụ**: Lấy danh sách các nhân cách / phong cách giao tiếp có sẵn để người dùng lựa chọn:
  1. **Nghiêm khắc & Tiết kiệm (Frugal Coach)**: *"Bạn lại chi tiền ăn ngoài à? Tuần này đã vượt 80% ngân sách rồi đấy!"*.
  2. **Hài hước & Động viên (Gen Z Cheerleader)**: *"Cháy phố quá bạn ơi, nhưng nhớ để dành tiền đóng tiền trọ nhé!"*.
  3. **Chuyên nghiệp & Điềm tĩnh (Financial Advisor)**: Phân tích khách quan theo nguyên lý kế toán tài chính.
* **Output Specification (HTTP 200 OK)**:
```json
[
  {
    "id": "persona-strict",
    "name": "Nghiêm khắc & Tiết kiệm",
    "description": "Nhắc nhở quyết liệt mỗi khi bạn chi tiêu lãng phí, giúp đạt mục tiêu tài chính nhanh nhất.",
    "avatar": "https://cdn.finora.app/mascot/rolly_strict.png"
  },
  {
    "id": "persona-friendly",
    "name": "Hài hước & Bạn bè",
    "description": "Nói chuyện vui vẻ, gần gũi, sử dụng văn phong Gen Z tạo cảm giác thoải mái khi ghi chép.",
    "avatar": "https://cdn.finora.app/mascot/rolly_friendly.png"
  }
]
```

---

### API 7: `PATCH /api/v1/chat/persona` — Đổi phong cách giao tiếp

* **Mô tả nghiệp vụ**: Người dùng chọn một phong cách giao tiếp mới. Các tin nhắn tiếp theo của Rolly sẽ thay đổi giọng văn tương ứng.
* **Payload**: `{ "personaId": "persona-strict" }`.
* **Hành động**: Cập nhật vào bảng `ai_personas` hoặc `user_settings`.

---

## 5. BẢNG TỔNG HỢP CÁC NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Tên Exception Class | Mã HTTP | Thông báo hiển thị (Message) | Khi nào kích hoạt |
| :--- | :---: | :--- | :--- |
| `PendingActionNotFoundException` | 404 | *"Không tìm thấy yêu cầu xác nhận hành động"* | `id` không tồn tại |
| `PendingActionAlreadyHandledException` | 400 | *"Yêu cầu này đã được xác nhận hoặc đã bị từ chối trước đó"* | Bấm xác nhận 2 lần |
| `PendingActionExpiredException` | 400 | *"Yêu cầu xác nhận đã hết hạn (quá 15 phút). Vui lòng yêu cầu lại."* | Xác nhận sau 15 phút |
| `AiServiceUnavailableException` | 503 | *"Dịch vụ trợ lý ảo AI đang bận. Vui lòng thử lại sau giây lát."* | Lỗi kết nối LLM ngoài |

---

## 6. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### 📋 Giai đoạn 1: Chuẩn hóa Schema & Migration
- [ ] Chuẩn hóa Enum `ChatRole` (`USER`, `ASSISTANT`) và `ChatMessageType` (`TEXT`, `CHART`, `TRANSACTION_CONFIRMATION`, `REPORT`) dạng **UPPERCASE** khớp 100% với PostgreSQL migration.
- [ ] Tạo Migration tạo bảng `pending_actions` (`user_id`, `wallet_id`, `tool_name`, `tool_input`, `preview_payload`, `status`, `expires_at`).
- [ ] Tạo DTOs và Exceptions đã đặc tả ở Mục 4 và Mục 5.

### 📋 Giai đoạn 2: LLM Engine & Function Calling Integration
- [ ] Tạo module kết nối LLM Service (Google Gemini SDK `@google/genai` hoặc OpenAI SDK).
- [ ] Xây dựng System Prompt động kết hợp thông tin Persona của người dùng.
- [ ] Định nghĩa các Function Calling Tools:
  - `log_expense(amount, name, category, account)`.
  - `get_spending_summary(timeRange, category)`.
  - `check_budget_status()`.

### 📋 Giai đoạn 3: Service Layer & Xử lý Xác nhận (Pending Actions)
- [ ] Triển khai `ChatService`:
  - `sendMessage`: Tiếp nhận tin nhắn, gọi LLM, lưu `chat_messages`, tạo `pending_actions` nếu có tool.
  - `getHistory`: Lấy danh sách tin nhắn.
  - `clearHistory`: Xóa lịch sử phiên chat.
  - `confirmPendingAction`: Mở transaction, gọi `TransactionsService` tạo giao dịch thực, cập nhật trạng thái `CONFIRMED`.
  - `rejectPendingAction`: Đổi trạng thái `REJECTED`.

### 📋 Giai đoạn 4: Controller & Kiểm thử (Unit Tests)
- [ ] Tạo `ChatController` với 7 endpoints đầy đủ Swagger.
- [ ] Viết bộ Unit Test mock LLM response, kiểm tra luồng confirm/reject action đạt độ phủ $> 90\%$.
- [ ] Chạy `npm run build` và `npm test` đạt 100% PASS.
