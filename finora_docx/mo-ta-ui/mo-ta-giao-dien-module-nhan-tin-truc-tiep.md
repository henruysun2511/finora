# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: NHẮN TIN TRỰC TIẾP & CHIA SẺ GIAO DỊCH P2P (DIRECT MESSAGING & P2P FINANCE)
*Dự án: FINORA — Trợ lý quản lý tài chính cá nhân & nhóm thông minh*  
*Phong cách thiết kế: Solarn FinTech Style (Giao tiếp bảo mật, Thẻ giao dịch tương tác 1-chạm, Realtime WebSocket & Emoji Reactions)*  
*Căn cứ kỹ thuật: Module `messages`, `friends`, `transactions` (`finora_be`)*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & NGUYÊN TẮC TRẢI NGHIỆM

Tính năng **Nhắn tin trực tiếp (Direct Messaging)** trong FINORA không chỉ là một ứng dụng chat thông thường mà là **"Kênh tương tác tài chính xã hội P2P giữa hai người bạn"**. Người dùng có thể vừa trò chuyện, vừa gửi đính kèm biên lai hóa đơn, chia sẻ một khoản chi tiêu chung hoặc nhắc nhở thanh toán mà không cần phải chụp màn hình gửi qua ứng dụng thứ ba.

### 3 Nguyên tắc trải nghiệm cốt lõi:
1. **Hội thoại gắn liền ngữ cảnh tài chính (Finance-embedded Chat)**:
   - Ngoài tin nhắn chữ (`TEXT`) và hình ảnh (`IMAGE`), hệ thống hỗ trợ bong bóng tin nhắn chuyên dụng dạng **Thẻ giao dịch (`TRANSACTION_SHARE`)**. Người nhận có thể bấm xem chi tiết, sao chép dữ liệu hoặc bấm *"Ghi vào ví của tôi"* chỉ với 1 lần chạm.
2. **Thời gian thực & Phản hồi cảm xúc (Realtime Socket & Emoji Reactions)**:
   - Tốc độ gửi/nhận tin tức thì qua WebSocket (`/messages` namespace); hiển thị trạng thái đang soạn tin (`typing...`), trạng thái đã đọc (`readAt`) và cho phép thả biểu cảm cảm xúc (❤️, 👍, 😂, 😮, 😢, 😡) trực tiếp lên từng tin nhắn.
3. **An toàn, riêng tư & Kiểm soát (Privacy & Safety Control)**:
   - Chỉ những người dùng đã là **Bạn bè được chấp nhận** trong FINORA mới có thể nhắn tin cho nhau; hỗ trợ thu hồi tin nhắn (`recall`) và chặn người dùng làm phiền.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```text
[Tab "Bạn bè & Nhóm" / Icon Chat 💬] ──► [MÀN HÌNH 1: HỘP THƯ HỘI THOẠI (CONVERSATIONS)]
                                                      │
                                                      ▼ (Click vào 1 cuộc trò chuyện)
                                 ┌──────────────────────────────────────────────┐
                                 │   MÀN HÌNH 2: KHUNG CHAT TRỰC TIẾP 1-1       │
                                 │   (Bong bóng tin nhắn, Realtime, Input Bar)  │
                                 └──────────────────────┬───────────────────────┘
                                                        │
                   ┌────────────────────────────────────┼────────────────────────────────────┐
                   │                                    │                                    │
                   ▼                                    ▼                                    ▼
       [Nút 📎 Đính kèm giao dịch]             [Giữ lâu trên 1 tin nhắn]           [Click Thẻ Giao dịch]
                   │                                    │                                    │
                   ▼                                    ▼                                    ▼
       ┌───────────────────────────┐        ┌───────────────────────────┐        ┌───────────────────────────┐
       │ BottomSheet Chọn giao dịch│        │ Menu Thả cảm xúc Emoji    │        │ Mở Chi tiết giao dịch gốc │
       │ trong ví cá nhân để chia sẻ│        │ (❤️ 👍 😂 😮 😢) & Thu hồi│        │ hoặc form nạp nhanh vào ví│
       └───────────────────────────┘        └───────────────────────────┘        └───────────────────────────┘
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### 3.1. MÀN HÌNH 1: HỘP THƯ HỘI THOẠI BẠN BÈ (CONVERSATION LIST)
*Tham chiếu: `finora_be/src/modules/messages/messages.controller.ts` (API `GET /messages/conversations`)*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]             TIN NHẮN BẠN BÈ         [ 🔍 ] [ 👥+ ] │
├──────────────────────────────────────────────────────────────────┤
│  [🔍 Tìm kiếm bạn bè hoặc nội dung tin nhắn...                 ] │
│                                                                  │
│  BẠN BÈ ĐANG HOẠT ĐỘNG                                           │
│  (●) Hoàng Long   (●) Trần Ngọc   ( ) Anh Tuấn   (●) Phạm Lan   │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ 👤 (HL) ]  Hoàng Long                             14:32  │  │
│  │     ●        Đã gửi một giao dịch: "Ăn trưa BBQ"    [ (2) ]│  │
│  │              (₫ 185.000)                                   │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [ 👤 (TN) ]  Trần Ngọc                              11:15  │  │
│  │              Tối nay 7h qua quán cafe cũ nhé bro!          │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [ 👤 (AT) ]  Anh Tuấn                              Hôm qua │  │
│  │              ✓ Mình đã chuyển khoản trả nợ rồi nha         │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [ 👤 (PL) ]  Phạm Lan                              25/10   │  │
│  │              📷 [Hình ảnh biên lai chuyển khoản]           │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.2. MÀN HÌNH 2: KHUNG CHAT TRỰC TIẾP 1-1 (DIRECT CHAT ROOM)
*Tham chiếu: `DirectMessage` entity & `DirectMessageType`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]   [ 👤 ] Hoàng Long                 [ 📞 ] [ ⋮ ]  │
│                 ● Đang trực tuyến                                │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│                         HÔM NAY · 14:20                          │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ 👤 ]  Ê bro, trưa nay ăn BBQ hết bao nhiêu để tôi chia?  │  │
│  │         14:22                                              │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│                                ┌──────────────────────────────┐  │
│                                │ Tổng bill hết 370k, chia đôi │  │
│                                │ mỗi người 185k nhé!          │  │
│                                │                        14:25 │  │
│                                └──────────────────────────────┘  │
│                                                                  │
│                                ┌──────────────────────────────┐  │
│                                │ [🧾 GIAO DỊCH CHIA SẺ]       │  │
│                                │ Ăn trưa Buffet Nướng BBQ     │  │
│                                │ Số tiền: - ₫ 370.000         │  │
│                                │ Danh mục: 🍜 Ăn uống         │  │
│                                │ Tài khoản: Vietcombank Digi  │  │
│                                │ [ 📥 Ghi vào ví của tôi ]    │  │
│                                │                        14:26 │  │
│                                └──────────────────────────────┘  │
│                                         ❤️ (Hoàng Long đã thích) │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ 👤 ]  OK bro, tôi vừa bấm ghi vào ví rồi. Tí tôi bắn     │  │
│  │         khoản MoMo qua cho nhé!                            │  │
│  │         14:30                                              │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  Hoàng Long đang soạn tin nhắn...                                │
├──────────────────────────────────────────────────────────────────┤
│  [ 📎 ] [ 📷 ]  [ Nhập tin nhắn cho bạn bè...           ] [ 🚀 ] │
└──────────────────────────────────────────────────────────────────┘
```

#### Các thành phần cấu tạo đặc biệt của Khung Chat:
1. **Bong bóng chia sẻ giao dịch (`TRANSACTION_SHARE` Bubble)**:
   - Khi bấm icon `[ 📎 ]`, người dùng chọn một giao dịch từ ví của mình để chia sẻ vào chat.
   - Hiển thị card đẹp mắt gồm: Icon danh mục, Tên giao dịch, Số tiền format VNĐ, Tên ví thanh toán.
   - Kèm nút hành động thông minh: `[ 📥 Ghi vào ví của tôi ]` giúp người nhận tự động tạo giao dịch tương ứng mà không phải gõ tay lại.
2. **Thả biểu cảm tin nhắn (Reactions Bar)**:
   - Giữ lâu (Long press) vào bất kỳ bong bóng nào để hiển thị thanh Emoji nhanh: ❤️, 👍, 😂, 😮, 😢, 😡.
   - Thống kê icon cảm xúc hiển thị nhỏ ở góc dưới bong bóng tin nhắn.
3. **Thanh nhập liệu (Chat Input Bar)**:
   - `[ 📎 ]`: Mở menu đính kèm Giao dịch cá nhân hoặc Yêu cầu thanh toán.
   - `[ 📷 ]`: Chụp ảnh biên lai hoặc gửi ảnh từ thư viện.
   - Ô nhập text hỗ trợ emoji và gửi bằng nút `[ 🚀 ]`.

---

## 4. MA TRẬN API BACKEND & SỰ KIỆN WEBSOCKET (`finora_be/src/modules/messages`)

### 4.1. REST API:
| Phương thức & Endpoint | DTO Request / Response | Ý nghĩa nghiệp vụ |
| :--- | :--- | :--- |
| `GET /api/v1/messages/conversations` | ➔ `ConversationResponseDto[]` | Lấy danh sách hội thoại gần đây kèm tin nhắn mới nhất và số unread. |
| `GET /api/v1/messages/:friendId` | `page, limit` ➔ `DirectMessageResponseDto[]`| Lấy lịch sử tin nhắn với một người bạn cụ thể (phân trang). |
| `POST /api/v1/messages` | `CreateDirectMessageDto` ➔ `DirectMessageResponseDto` | Gửi tin nhắn mới (`TEXT`, `IMAGE`, `TRANSACTION_SHARE`). |
| `POST /api/v1/messages/:id/reactions`| `ToggleReactionDto { emoji }` ➔ `ReactionDto`| Thả cảm xúc hoặc đổi cảm xúc trên một tin nhắn. |
| `PATCH /api/v1/messages/:friendId/read`| ➔ `{ affected: number }` | Đánh dấu toàn bộ tin nhắn từ bạn bè là đã đọc. |
| `DELETE /api/v1/messages/:id` | ➔ `void` | Thu hồi tin nhắn đã gửi. |

### 4.2. WebSocket Realtime Events (`/messages` namespace):
- `message:sent`: Phát khi user gửi tin thành công.
- `message:received`: Nhận tin nhắn mới tức thời từ bạn bè vào phòng chat.
- `message:reacted`: Đồng bộ cảm xúc emoji real-time.
- `typing:start` & `typing:stop`: Hiển thị trạng thái "đang soạn tin...".

---

## 5. BẢNG MÃ MÀU VÀ TOKENS THIẾT KẾ SOLAR FINTECH

- **Bong bóng tin nhắn của mình (Me)**: Gradient xanh Solarn `linear-gradient(135deg, #0072D5 0%, #005BB5 100%)`, chữ trắng `#FFFFFF`.
- **Bong bóng tin nhắn của bạn bè (Friend)**: Nền trắng `#FFFFFF` (Light) hoặc `#0E2232` (Dark), viền `--border`, chữ `--text-main`.
- **Thẻ giao dịch đính kèm**: Nền `#F1F5F9` (Light) / `#132D42` (Dark), viền bo 16px, icon danh mục nổi bật.
- **Nút "Ghi vào ví"**: Màu xanh ngọc Solarn Teal `#00A19B` hoặc Primary `#0072D5`.
