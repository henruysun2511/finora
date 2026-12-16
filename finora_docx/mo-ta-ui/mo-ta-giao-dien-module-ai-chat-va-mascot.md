# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: TRỢ LÝ TÀI CHÍNH THÔNG MINH FINORA AI & LINH VẬT MASCOT (AI CHAT & MASCOTS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Thấu cảm, Đối thoại tự nhiên, Thẻ hành động 1 chạm)*
*Căn cứ kỹ thuật: Modules `ai-chat`, `mascots` (`finora_be`), `device-preview/screens/chat-ai/chat.html`*

---

## 1. TỔNG QUAN THIẾT KẾ & ĐỊNH HƯỚNG UX ĐỐI THOẠI (CONVERSATIONAL AI)

Khác biệt lớn nhất của FINORA so với các ứng dụng kế toán truyền thống là **không biến việc quản lý tiền thành gánh nặng**. Trợ lý ảo Finora AI kết hợp cùng **Hệ thống Linh vật Mascot** mang đến trải nghiệm:
1. **Ghi chép giao dịch bằng ngôn ngữ tự nhiên:** Thay vì điền form nhiều bước, người dùng chỉ cần chat hoặc nói: *"Trưa nay ăn phở 55k bằng Momo"*.
2. **Hành động chờ duyệt an toàn (Pending Actions):** AI không tự ý sửa số dư mà sinh ra Thẻ xem trước (Action Card) để người dùng bấm `[Xác nhận]` chỉ trong 1 chạm.
3. **Phân tích bối cảnh & Thấu cảm:** Trả lời các câu hỏi tài chính cá nhân (*"Tháng này tôi còn bao nhiêu tiền đi chơi?"*, *"Có nên mua điện thoại mới lúc này không?"*).

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Dashboard / Tab Trợ lý AI]
              │
              └──► [Màn hình 1: Giao diện Hội thoại Trợ lý Finora AI (AI Chat Screen)]
                         │
                         ├──► [Thanh chọn nhanh câu hỏi mẫu (Prompt Chips)]
                         │
                         ├──► [Hộp thoại Chat tin nhắn Text & Voice]
                         │
                         ├──► [Thẻ Hành Động Chờ Duyệt (Pending Action Card)]:
                         │         ├──► [Nút: Xác nhận lưu giao dịch ✓] ──► Gọi API execute
                         │         └──► [Nút: Hủy bỏ ✗]
                         │
                         ├──► [Widget Đổi hình tượng Mascot & Xem Tầng tài sản]
                         │
                         └──► [Nút: Xóa lịch sử hội thoại]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình Hội thoại Trợ lý AI Mascot (AI Chat Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/chat-ai/chat.html`*

```text
+-------------------------------------------------------------+
| [<] Finora AI Advisor                     [🤖 Mascot] [ ⠇ ] |
|     Trợ lý tài chính thông minh • Luôn sẵn sàng             |
+-------------------------------------------------------------+
|                                                             |
|           [Hình tượng Mascot Penny - Đang mỉm cười]         |
|         "Chào Hoàng Long! Hôm nay bạn muốn mình giúp gì?"    |
|                                                             |
| GỢI Ý HỎI NHANH:                                            |
| [ 💬 Hôm nay tôi đã tiêu gì? ] [ 📊 Sức khỏe ngân sách tháng ]|
|                                                             |
| [10:15] Bạn:                                                |
| Trưa nay ăn bún bò 65k trả bằng Vietcombank                 |
|                                                             |
| [10:15] Finora AI:                                          |
| Mình đã hiểu rồi! Bạn hãy kiểm tra lại thông tin nhé:       |
|                                                             |
| +---------------------------------------------------------+ |
| | 🍜 GIAO DỊCH CHI TIÊU ĐỀ XUẤT                           | |
| | Số tiền:    - ₫ 65,000 VND                              | |
| | Danh mục:   Ăn uống & Nhà hàng                          | |
| | Nguồn tiền: Vietcombank Digibank (•••• 6789)            | |
| | Thời gian:  Hôm nay, 10:15                              | |
| |                                                         | |
| |      [ ✗ Hủy bỏ ]            [ ✓ XÁC NHẬN LƯU ]         | |
| +---------------------------------------------------------+ |
|                                                             |
| [10:16] Bạn:                                                |
| Tháng này tôi còn được tiêu bao nhiêu tiền cà phê?          |
|                                                             |
| [10:16] Finora AI:                                          |
| Ngân sách Cà phê tháng 10 của bạn là 1,000,000 VND.         |
| Bạn đã uống hết 720,000 VND (72%).                          |
| 👉 Bạn còn lại **280,000 VND** cho 10 ngày tới (~28k/ngày). |
| Hãy cân nhắc tự pha cà phê tại văn phòng nha! ☕            |
|                                                             |
+-------------------------------------------------------------+
| [ 🎙️ ] [ Nhập câu hỏi hoặc chi tiêu của bạn...      ] [ ➤ ] |
+-------------------------------------------------------------+
```

---

## 4. QUY CHUẨN THỊ GIÁC & HỆ THỐNG LINH VẬT (MASCOT TIERS)

| Tầng tài chính | Linh vật đại diện | Tính cách / Tông giọng | Nhiệm vụ chính |
| :--- | :--- | :--- | :--- |
| **Tier 1: Khởi đầu** | **Penny** (Cú nhỏ tiết kiệm) | Tỉ mỉ, ân cần, hài hước | Khuyến khích ghi chép đều đặn, săn sale thông minh |
| **Tier 2: Tích lũy** | **Leo** (Sư tử kiên định) | Kỷ luật, truyền cảm hứng | Giữ vững mục tiêu ngân sách, không chi tiêu bốc đồng |
| **Tier 3: Tăng trưởng** | **Aura** (Phượng hoàng trí tuệ) | Sâu sắc, chiến lược | Tối ưu hóa thặng dư dòng tiền, gợi ý đầu tư sinh lời |

---

## 5. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be/ai-chat`)

| Tác vụ trên Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Gửi tin nhắn đến AI | `POST` | `/chat/messages` | `SendMessageDto` (`walletId`, `content`, `sourceType: TEXT/VOICE`) | `ChatMessageResponseDto` (Kèm `pendingAction`) |
| Lấy lịch sử hội thoại | `GET` | `/chat/messages` | `ChatHistoryQueryDto` (`walletId`, `limit: 20`, `beforeId`) | `ChatMessageResponseDto[]` |
| Bấm xác nhận thực thi hành động | `POST` | `/chat/pending-actions/:id/execute` | `ExecutePendingActionDto` (`actionId`) | `TransactionResponseDto` |
| Xóa lịch sử trò chuyện | `DELETE`| `/chat/history` | `walletId` (UUID) | Status `200 OK` |
