# TÀI LIỆU ĐẶC TẢ CÁC TÍNH NĂNG TÀI CHÍNH TÍCH HỢP TRONG TIN NHẮN (FINANCIAL COLLABORATION CHAT)

---

## 1. TỔNG QUAN & TẦM NHÌN SẢN PHẨM

### 1.1. Bản chất khác biệt của Tin nhắn trong FINORA
Khác với các ứng dụng nhắn tin thông thường (Messenger, Zalo, Telegram) vốn tập trung vào việc "tán gẫu", **Module Tin nhắn trong FINORA đóng vai trò là Kênh cộng tác tài chính cá nhân & bạn bè (Financial Collaboration Chat)**.

Mọi cuộc trò chuyện trong FINORA đều xoay quanh:
- **Minh bạch hóa dòng tiền**: Nhắc nợ, xác nhận thanh toán, chia hóa đơn ăn uống, đòi tiền lẻ P2P.
- **Tương tác xã hội tài chính**: Phản hồi bài đăng chi tiêu (Feed/Story), phong bao lì xì may mắn, bình chọn ngân sách ăn chơi của nhóm.
- **Hành động nhanh (Quick Action)**: Chuyển khoản qua VietQR 1 chạm, tạo giao dịch thu/chi trực tiếp từ bong bóng chat, ghim quỹ nhóm và tag trợ lý AI `@Nora` giải quyết tranh toán.

---

## 2. CHI TIẾT 10 TÍNH NĂNG TÀI CHÍNH ĐẶC THÙ

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                                FINANCIAL CHAT HUB                                      │
├──────────────────────────────┬─────────────────────────────┬───────────────────────────┤
│ [1. Reply Story]             │ [2. Split Bill Card]        │ [3. Debt Reminder]        │
│  (Ảnh + Giá món)             │  (Trạng thái + Nút xem)     │  (Bong bóng + VietQR)     │
├──────────────────────────────┼─────────────────────────────┼───────────────────────────┤
│ [4. Chat-to-Transaction]     │ [5. Share Bank Account]     │ [6. P2P Request Money]    │
│  (1 chạm lưu thu/chi)        │  (Sao chép STK + Mã QR)     │  (Đòi tiền lẻ + VietQR)   │
├──────────────────────────────┼─────────────────────────────┼───────────────────────────┤
│ [7. Lucky Red Envelope]      │ [8. Budget & Expense Poll]  │ [9. Pinned Mini-Wallet]   │
│  (Bao lì xì nhóm may mắn)    │  (Bình chọn ngân sách nhóm) │  (Ghim tiến độ quỹ nhóm)  │
├──────────────────────────────┴─────────────────────────────┴───────────────────────────┤
│ [10. Inline Nora AI Copilot] (@Nora tra cứu nợ, phân xử tính tiền trực tiếp trong chat)│
└────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### TÍNH NĂNG 1: Phản hồi Khoảnh khắc chi tiêu (Feed & Story Reply)

* **Bối cảnh sử dụng**:
  - Bạn bè đăng một bài chi tiêu công khai lên Bảng tin (ví dụ: *"Cà phê sáng cùng đồng nghiệp - 85.000đ"* kèm ảnh cốc cà phê).
  - Người dùng lướt Feed, bấm vào ô *"Gửi phản hồi..."* dưới bài đăng.
* **Cơ chế hoạt động**:
  - Hệ thống tự động tạo một tin nhắn trực tiếp gửi tới người đăng bài.
  - Tin nhắn được đính kèm `relatedTransactionId`.
  - Trên giao diện khung chat của cả 2 bên, tin nhắn hiển thị một **Thẻ trích dẫn (Card Preview)**:
    - Ảnh thumbnail món chi tiêu (`photoUrl`).
    - Tên món chi tiêu (`name`).
    - Số tiền (nếu tác giả không bật cờ ẩn số tiền).
    - Phía dưới là nội dung tin nhắn phản hồi của bạn bè.
  - Nhấp vào thẻ trích dẫn sẽ mở modal xem chi tiết bài đăng gốc.

---

### TÍNH NĂNG 2: Gửi thẻ Hóa đơn chia tiền (Expense Split Card)

* **Bối cảnh sử dụng**:
  - Sau khi ăn uống, chủ phiên tạo một phiên chia tiền trong module `SplitExpenses`.
  - Ngoài thông báo hệ thống, chủ phiên muốn gửi trực tiếp hóa đơn vào khung chat với bạn bè để nhắc thanh toán.
* **Cơ chế hoạt động**:
  - Tin nhắn mang loại `type = 'TRANSACTION_SHARE'` kèm `relatedTransactionId` hoặc `splitId`.
  - Hiển thị dạng **Thẻ Hóa Đơn Tương Tác**:
    - Tiêu đề: *"Hóa đơn chia tiền bữa tối"*
    - Tổng hóa đơn & Số tiền bạn cần trả (ví dụ: *120.000 VND*).
    - Trạng thái hiện tại: `Chờ bạn xác nhận` / `Đã đồng ý` / `Đã chốt`.
    - Nút bấm nhanh (Action Button): **[Xem & Xác nhận chia tiền]** $\rightarrow$ Mở thẳng modal phản hồi `ACCEPT` / `PROPOSE` của module Split Expenses.

---

### TÍNH NĂNG 3: Nhắc nợ tế nhị kèm Mã VietQR / STK nhận tiền (Gentle Debt Reminder)

* **Bối cảnh sử dụng**:
  - Khoản nợ bạn bè vay (`LoanType.LENT`) đã đến hạn thanh toán nhưng đối phương chưa trả.
  - Đòi nợ bằng lời nói trực tiếp thường gây ngượng ngùng, khó xử.
* **Cơ chế hoạt động**:
  - Trong màn hình chi tiết Khoản nợ (`LoansModule`), chủ nợ bấm nút **[Nhắc nợ qua tin nhắn]**.
  - Hệ thống tự động soạn một bong bóng tin nhắn định dạng tài chính lịch sự gửi vào khung chat:
    > *"Chào bạn, khoản tiền 250.000đ (Tiền phòng khách sạn Đà Lạt) đã đến hạn rồi nhé. Bạn chuyển khoản giúp mình nha!"*
  - **Tự động đính kèm Mã VietQR động**:
    - Hệ thống tự động tạo mã QR VietQR chứa sẵn: Số tài khoản của chủ nợ, tên ngân hàng, số tiền chính xác (250.000) và nội dung chuyển khoản (`FINORA LOAN <loanId>`).
    - Người nợ chỉ cần mở app ngân hàng quét mã QR là hoàn tất thanh toán trong 3 giây.
  - Khi người nợ bấm nút **[Tôi đã chuyển khoản]**, hệ thống tự động cập nhật trạng thái khoản nợ sang chờ xác nhận.

---

### TÍNH NĂNG 4: Ghi nhận giao dịch từ tin nhắn (Chat-to-Transaction)

* **Bối cảnh sử dụng**:
  - Bạn bè nhắn tin: *"Mình vừa gửi bạn 500.000đ tiền quỹ nhé"* hoặc *"Hôm nay mình bao tiền trà sữa 120k rồi đấy"*.
  - Người dùng không muốn phải thoát khung chat, mở màn hình Sổ thu chi rồi gõ lại từng con số từ đầu.
* **Cơ chế hoạt động**:
  - Trên mỗi bong bóng tin nhắn có chứa số tiền, hệ thống (hoặc người dùng bấm giữ tin nhắn) hiển thị menu ngữ cảnh: **[+ Tạo khoản thu]** hoặc **[+ Tạo khoản chi]**.
  - Hệ thống tự động trích xuất:
    - Số tiền được đề cập trong tin nhắn.
    - Gán `chat_message_id = message.id` vào bảng `transactions` để lưu vết nguồn gốc giao dịch xuất phát từ cuộc trò chuyện này.
    - Mở nhanh bottom-sheet chọn Tài khoản và Danh mục để lưu giao dịch.

---

### TÍNH NĂNG 5: Chia sẻ nhanh Thông tin Tài khoản nhận tiền (Account Card Sharing)

* **Bối cảnh sử dụng**:
  - Bạn bè hỏi: *"Cho mình xin số tài khoản để chuyển tiền"*.
  - Người dùng không cần phải nhớ số tài khoản dài dòng hay mở app ngân hàng để copy.
* **Cơ chế hoạt động**:
  - Trong khung chat, cạnh ô nhập tin nhắn có icon **[💳 Gửi STK]**.
  - Người dùng chọn 1 tài khoản nhận tiền trong ví của mình (ví dụ: *Vietcombank - 0071...*).
  - Tin nhắn được gửi đi dưới dạng **Thẻ Tài Khoản Ngân Hàng chuyên nghiệp**:
    - Logo ngân hàng, tên ngân hàng, tên chủ tài khoản.
    - Số tài khoản kèm nút **[Sao chép số]** (Copy 1 chạm tiện lợi).
    - Ảnh mã QR tĩnh/động để quét nhanh.

---

### TÍNH NĂNG 6: Thẻ Yêu cầu thanh toán tiền lẻ P2P (P2P Request Money Card)

* **Bối cảnh sử dụng**:
  - Các khoản tiền vặt hàng ngày trong công sở hay đời sống: mua hộ ly trà sữa 35k, gửi xe hộ 10k, ứng trước tiền đổ xăng 50k.
  - Khoản tiền quá nhỏ để tạo thành 1 Sổ Nợ dài hạn, nhưng nếu không đòi ngay sẽ rất dễ quên.
* **Cơ chế hoạt động**:
  - Trong khung chat, nhấn nút tiện ích **[💸 Đòi tiền lẻ / Yêu cầu chuyển tiền]**.
  - Nhập số tiền (`35.000 VND`), lời nhắn (*"Trà sữa Gongcha trưa nay"*), chọn tài khoản nhận tiền.
  - Tin nhắn hiển thị dạng **Thẻ Yêu Cầu Thanh Toán Tương Tác**:
    - Biểu tượng trà sữa/tiền mặt, số tiền nổi bật `35.000 đ`.
    - Phía người nhận có 2 nút hành động:
      - **[Quét VietQR chuyển tiền]**: Hiện mã VietQR động đã nhúng sẵn số tiền và nội dung chuyển.
      - **[Đã trả bằng tiền mặt]**: Đánh dấu đã thanh toán trực tiếp.
    - Phía người đòi có nút: **[Xác nhận đã nhận đủ]** $\rightarrow$ Tự động sinh giao dịch ghi nhận vào ví/tài khoản.

---

### TÍNH NĂNG 7: Bao lì xì / Phong bao may mắn nhóm (Lucky Red Envelope)

* **Bối cảnh sử dụng**:
  - Dịp lễ Tết, sinh nhật thành viên nhóm, hoặc bạn bè khao chầu ăn mừng (trúng thưởng, thăng chức) muốn phát lộc vui vẻ cho cả nhóm chat.
* **Cơ chế hoạt động**:
  - Trong khung chat nhóm, bấm icon **[🧧 Gửi Lì xì]**.
  - Người gửi cấu hình:
    - Tổng số tiền: Ví dụ `200.000 VND`.
    - Số lượng bao: Ví dụ `5 bao`.
    - Lời chúc: *"Năm mới phát tài nhé cả nhóm!"*
    - Cơ chế chia:
      - **Chia đều (Equal)**: Mỗi người mở được đúng 40.000 VND.
      - **Chia may mắn ngẫu nhiên (Random / Gacha)**: Thuật toán sinh ngẫu nhiên số tiền cho từng người (người mở trước có thể nhận 85k, người nhận 15k...).
  - Trong khung chat xuất hiện bong bóng **Bao lì xì đỏ FINORA**:
    - Các thành viên nhấn **[Mở bao]** để nhận lì xì.
    - Hiệu ứng bung pháo hoa, hiển thị bảng danh sách thứ hạng ai mở được nhiều tiền nhất.
    - Số tiền nhận được cộng thẳng vào số dư tài khoản/ví điện tử của thành viên trên FINORA.

---

### TÍNH NĂNG 8: Khảo sát biểu quyết ngân sách & địa điểm chi tiêu (Budget & Expense Poll)

* **Bối cảnh sử dụng**:
  - Nhóm bạn lên kế hoạch đi ăn, cà phê hoặc du lịch cuối tuần nhưng chưa thống nhất địa điểm và mức chi phù hợp với túi tiền của mọi người.
* **Cơ chế hoạt động**:
  - Người khởi xướng tạo **Thẻ Khảo sát Tài chính**:
    - *Tiêu đề*: *"Tối nay đi ăn gì cả nhóm ơi?"*
    - *Lựa chọn 1*: Lẩu Haidilao (~450k / người)
    - *Lựa chọn 2*: Nướng vỉa hè (~180k / người)
    - *Lựa chọn 3*: Tự nấu lẩu tại nhà trọ (~90k / người)
  - Các thành viên bấm vote trực tiếp trên thẻ trong chat.
  - **Điểm đột phá tài chính**: Hệ thống tự động tính toán và hiển thị **Tổng ngân sách dự toán thời gian thực** (Realtime Estimated Total Budget) tương ứng với số lượng thành viên đang vote mỗi mục.
  - Khi biểu quyết kết thúc, chủ nhóm có nút **[+ Tạo sự kiện chia tiền ngay]** $\rightarrow$ Hệ thống tự điền sẵn danh sách người tham gia và số tiền dự toán từ poll.

---

### TÍNH NĂNG 9: Ghim tiến độ Quỹ nhóm đầu khung chat (Pinned Chat Mini-Wallet)

* **Bối cảnh sử dụng**:
  - Các nhóm bạn thân, nhóm bạn cùng phòng trọ, hoặc đội bóng sinh hoạt hàng tuần/hàng tháng đều có quỹ nhóm chung (`SharedWallet`).
  - Thành viên thường xuyên hỏi *"Quỹ còn bao nhiêu tiền?"*, *"Tháng này ai chưa đóng quỹ?"*.
* **Cơ chế hoạt động**:
  - Cuộc trò chuyện nhóm được liên kết với một Quỹ chia sẻ (`SharedWallet`).
  - Đầu khung chat luôn được ghim thanh **Header Quỹ Nhóm**:
    - Hiển thị số dư quỹ hiện tại (ví dụ: *Quỹ trọ T11: 3.450.000 VND*).
    - Tiến độ thu quỹ tháng: `3/4 thành viên đã đóng`.
  - Bấm vào thanh ghim mở nhanh bảng kê thu chi quỹ và nút **[Nộp quỹ qua VietQR]**.
  - Mỗi khi thủ quỹ rút tiền chi trả (tiền sân bóng, tiền điện nước) hoặc có người nộp quỹ, một **Tin nhắn hệ thống tự động** được bắn vào dòng thời gian chat:
    > *"📢 Hoàng đã trích quỹ 450.000đ thanh toán Tiền nước tháng 11 (Kèm hóa đơn)."*

---

### TÍNH NĂNG 10: Tag Nora AI làm trọng tài & tính toán tài chính (`@Nora` Inline Copilot)

* **Bối cảnh sử dụng**:
  - Người dùng đang trò chuyện cần tra cứu thông tin tài chính cá nhân với người kia mà không muốn thoát màn hình.
  - Nhóm bạn tranh luận chia tiền theo các điều kiện phức tạp (người đến muộn, người không uống bia).
* **Cơ chế hoạt động**:
  - Gõ `@Nora` trực tiếp vào khung chat (1-1 hoặc Nhóm):
    - **Tra cứu công nợ 1-1**:
      - Gõ: `@Nora tổng kết tiền nợ của Tuấn với mình`
      - Nora AI phản hồi bong bóng riêng: *"Hiện tại Tuấn còn nợ bạn 2 khoản tổng cộng 350.000đ (Tiền vé xem phim 150k và Tiền xăng 200k). Bấm vào đây để xem chi tiết hoặc gửi nhắc nợ."*
    - **Tính toán hóa đơn phức tạp trong nhóm chat**:
      - Gõ: `@Nora tính chia hóa đơn 1.350.000đ cho 5 người, riêng Linh không uống bia nên trừ 150k tiền bia ra giúp mình`
      - Nora AI phân tích cú pháp NLP, đưa ra bảng tính chi tiết ngay trong chat:
        > *"Nora đã tính xong:*
        > *- Linh: 240.000đ*
        > *- 4 bạn còn lại: 277.500đ / người*
        > *[Tạo phiên chia tiền ngay theo tỷ lệ này]"*

---

## 3. MA TRẬN PHÂN BỔ KIẾN TRÚC THEO MODULE (DDD)

Để giữ code backend sạch sẽ, không vi phạm nguyên tắc Single Responsibility (SRP):

| Tính năng | Module chủ quản API | Module phối hợp | Giao tiếp giữa các Module |
| :--- | :--- | :--- | :--- |
| **1. Feed Reply** | `src/modules/messages` | `src/modules/transactions` | `MessagesService` kiểm tra bài đăng qua `TransactionRepository` và nhúng quan hệ `relatedTransaction`. |
| **2. Split Bill Card** | `src/modules/messages` | `src/modules/split-expenses` | Tin nhắn mang `type: TRANSACTION_SHARE`. Frontend tái sử dụng API `GET /api/v1/splits/:id`. |
| **3. Debt Reminder** | `src/modules/loans` | `src/modules/messages`, `src/modules/accounts` | `LoansService` gọi `MessagesService.sendMessage(...)` để bắn câu nhắc nợ + VietQR vào khung chat. |
| **4. Chat-to-Transaction**| `src/modules/transactions` | `src/modules/messages` | `CreateTransactionDto` nhận thêm `chatMessageId`. Lưu vào cột `chat_message_id` của bảng `transactions`. |
| **5. Account Sharing** | `src/modules/messages` | `src/modules/accounts` | `MessagesService` lấy thông tin tài khoản qua `AccountsService` để format thành thẻ gửi tin nhắn. |
| **6. P2P Request Money**| `src/modules/messages` | `src/modules/accounts`, `src/modules/transactions` | `MessagesService` quản lý trạng thái thẻ yêu cầu (`PENDING`, `PAID`, `CONFIRMED`) và tạo giao dịch khi chốt. |
| **7. Lucky Red Envelope**| `src/modules/lucky-money` (hoặc `messages`) | `src/modules/accounts` | Quản lý ví lì xì, giải thuật phân bổ tiền ngẫu nhiên atomicity (tránh race condition khi mở đồng thời). |
| **8. Budget & Expense Poll** | `src/modules/messages` | `src/modules/split-expenses` | Lưu trữ cấu trúc Poll, ghi nhận phiếu vote qua Socket và chuyển đổi thành phiên chia tiền khi chốt. |
| **9. Pinned Mini-Wallet** | `src/modules/wallets` | `src/modules/messages` | `WalletsService` gửi event socket cập nhật banner header ghim trên room chat khi có biến động quỹ. |
| **10. Inline Nora AI** | `src/modules/ai-chat` | `src/modules/messages`, `src/modules/loans` | Phát hiện tiền tố `@Nora` trong tin nhắn, chuyển sang LLM xử lý context tài chính và trả response dạng rich card. |

---

## 4. CẤU TRÚC DỮ LIỆU & DTO PAYLOAD MẪU

### 4.1. Payload Tin nhắn phản hồi bài Feed (`MessageResponseDto`)
```json
{
  "id": "b3c4d5e6-f7a8-9012-bcde-f12345678901",
  "senderId": "user-a-uuid",
  "receiverId": "user-b-uuid",
  "type": "TEXT",
  "content": "Quán này ở đâu thế bạn ơi?",
  "relatedTransaction": {
    "id": "tx-coffee-uuid",
    "name": "Cà phê sáng Hồ Gươm",
    "photoUrl": "https://cdn.finora.app/moments/coffee.jpg",
    "amount": 85000,
    "currency": "VND"
  },
  "isRead": true,
  "createdAt": "2026-10-19T08:30:00.000Z"
}
```

### 4.2. Payload Nhắc nợ qua tin nhắn (`SendDebtReminderDto`)
```json
{
  "loanId": "loan-uuid-123",
  "receiverId": "user-debtor-uuid",
  "accountId": "account-receiving-uuid",
  "note": "Bạn nhớ chuyển khoản trước thứ 6 nhé!"
}
```
*Tin nhắn được sinh ra trong chat:*
```json
{
  "id": "msg-debt-reminder-uuid",
  "type": "TRANSACTION_SHARE",
  "content": "Chào bạn, khoản tiền 250.000 VND (Tiền phòng khách sạn) đã đến hạn thanh toán.",
  "metadata": {
    "loanId": "loan-uuid-123",
    "amount": 250000,
    "currency": "VND",
    "vietQrUrl": "https://img.vietqr.io/image/VCB-0071000123456-compact2.png?amount=250000&addInfo=FINORA%20LOAN"
  }
}
```

### 4.3. Payload Yêu cầu trả tiền lẻ P2P (`RequestMoneyDto`)
```json
{
  "id": "msg-req-money-uuid",
  "type": "REQUEST_MONEY",
  "senderId": "user-a-uuid",
  "receiverId": "user-b-uuid",
  "content": "Tiền ly trà sữa trưa nay",
  "metadata": {
    "amount": 35000,
    "currency": "VND",
    "status": "PENDING", // PENDING | PAID | CONFIRMED | REJECTED
    "receivingAccountId": "account-uuid-vcb",
    "vietQrUrl": "https://img.vietqr.io/image/VCB-0071000123456-compact2.png?amount=35000&addInfo=TRA%20SUA"
  }
}
```

### 4.4. Payload Bao lì xì nhóm (`SendLuckyMoneyDto`)
```json
{
  "id": "msg-lucky-envelope-uuid",
  "type": "LUCKY_MONEY",
  "groupId": "group-chat-uuid",
  "senderId": "user-boss-uuid",
  "content": "Chúc mừng năm mới cả nhóm!",
  "metadata": {
    "totalAmount": 200000,
    "totalQuantity": 5,
    "remainingQuantity": 3,
    "mode": "RANDOM", // EQUAL | RANDOM
    "envelopeStatus": "ACTIVE" // ACTIVE | EXHAUSTED | EXPIRED
  }
}
```

### 4.5. Payload Khảo sát biểu quyết ngân sách (`BudgetPollDto`)
```json
{
  "id": "msg-budget-poll-uuid",
  "type": "EXPENSE_POLL",
  "groupId": "group-chat-uuid",
  "senderId": "user-leader-uuid",
  "content": "Kèo ăn tối thứ 7 tuần này",
  "metadata": {
    "options": [
      { "id": "opt-1", "title": "Lẩu Haidilao", "estimatedCost": 450000, "votes": ["user-1", "user-2"] },
      { "id": "opt-2", "title": "Nướng vỉa hè", "estimatedCost": 180000, "votes": ["user-3"] }
    ],
    "isClosed": false
  }
}
```

---

## 5. LỘ TRÌNH TRIỂN KHAI KỸ THUẬT (ROADMAP)

### Giai đoạn 1: Nền tảng cốt lõi & Tiện ích cá nhân 1-1 (Core P2P Financial Chat)
- [ ] **Bước 1**: Hoàn thiện CRUD cơ bản của `MessagesModule` (Gửi/nhận tin nhắn, hộp thư, phân trang lịch sử).
- [ ] **Bước 2**: Tích hợp `relatedTransaction` vào `MessagesService` & `MessageMapper` (Kích hoạt tính năng Story Reply).
- [ ] **Bước 3**: Bổ sung endpoint `POST /api/v1/loans/:id/remind` trong `LoansModule` để kích hoạt tính năng nhắc nợ VietQR vào khung chat.
- [ ] **Bước 4**: Thẻ yêu cầu thanh toán tiền lẻ P2P (`REQUEST_MONEY`) và chia sẻ thông tin tài khoản ngân hàng VietQR.
- [ ] **Bước 5**: Bổ sung trường `chatMessageId` vào `CreateTransactionDto` trong `TransactionsModule` (Chat-to-Transaction).

### Giai đoạn 2: Tương tác nhóm & Xã hội hóa tài chính (Group Financial Collaboration)
- [ ] **Bước 6**: Ghim thanh tiến độ Quỹ nhóm (`Pinned Mini-Wallet`) đồng bộ với `SharedWallets`.
- [ ] **Bước 7**: Khảo sát biểu quyết ngân sách & chi tiêu nhóm (`EXPENSE_POLL`).
- [ ] **Bước 8**: Tính năng Bao lì xì may mắn nhóm (`LUCKY_MONEY`) với cơ chế giải thuật phân bổ tiền ngẫu nhiên an toàn dữ liệu.

### Giai đoạn 3: Trí tuệ nhân tạo tương tác (`@Nora` Copilot)
- [ ] **Bước 9**: Tích hợp trigger `@Nora` trong luồng chat socket để tự động phân tích câu hỏi tài chính và sinh widget tương tác thông minh trực tiếp trong hội thoại.
- [ ] **Bước 10**: Kiểm thử tích hợp luồng chéo toàn diện giữa Chat $\leftrightarrow$ Feed $\leftrightarrow$ Loans $\leftrightarrow$ Split $\leftrightarrow$ Wallets.
