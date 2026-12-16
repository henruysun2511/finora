# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: BẢNG TIN TÀI CHÍNH XÃ HỘI, BẠN BÈ & TIN NHẮN (SOCIAL FINANCE FEED, FRIENDS & CHAT)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Truyền cảm hứng, Tích cực, Kết nối cộng đồng văn minh)*
*Căn cứ kỹ thuật: Modules `feeds`, `friends`, `messages` (`finora_be`), `device-preview/screens/social`*

---

## 1. TỔNG QUAN THIẾT KẾ & TRIẾT LÝ SOCIAL FINANCE

Quản lý tiền bạc một mình thường rất cô độc và dễ từ bỏ. FINORA tiên phong đưa vào khái niệm **Social Finance (Tài chính Xã hội)**:
1. **Không khoe khoang số tiền tuyệt đối:** Bảng tin không hiển thị số dư thực tế nhằm bảo mật tài sản, mà tập trung tôn vinh **Cột mốc & Nỗ lực** (Ví dụ: *"Hoàng Long đã đạt 50% mục tiêu mua MacBook"*, *"Thanh Thảo đã hoàn thành thử thách 30 ngày nấu ăn tại nhà"*).
2. **Tương tác tích cực (Positive Reinforcement):** Bạn bè có thể thả tim, vỗ tay hoặc gửi linh vật Mascot chúc mừng.
3. **Kênh Chat thảo luận chi tiêu:** Nhắn tin trực tiếp hoặc nhóm để bàn luận về kế hoạch đi du lịch, chia tiền ăn uống.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Dashboard / Tab Cộng đồng]
              │
              ├──► [Màn hình 1: Bảng tin Chi tiêu Bạn bè (Social Feed Screen)]
              │          │
              │          ├──► [Tab: Bảng tin Bạn bè (Friends Feed) | Khám phá (Explore)]
              │          ├──► [Thả Reaction: Tim, Vỗ tay, Icon Mascot]
              │          ├──► [Mở Hộp thoại Bình luận (Comments BottomSheet)]
              │          └──► [Nút Đăng bài chia sẻ Cột mốc Tiết kiệm]
              │
              ├──► [Màn hình 2: Quản lý Bạn bè (Friends List Screen)]
              │          │
              │          ├──► [Tìm kiếm bạn bè theo Email / SĐT]
              │          └──► [Gửi / Chấp nhận lời mời kết bạn]
              │
              └──► [Màn hình 3: Hội thoại Trò chuyện (Chat Screen)]
                         │
                         ├──► [Chat 1-1 với bạn bè]
                         └──► [Chat nhóm ví chung / Thảo luận hóa đơn chia tiền]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Bảng tin Chi tiêu Bạn bè (Social Feed Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/social/feed.html`*

```text
+-------------------------------------------------------------+
| [Avatar] Bảng tin Cộng đồng                    [👥 Bạn bè] [🔔]|
+-------------------------------------------------------------+
|             (•) Bạn bè (Friends)          ( ) Khám phá       |
+-------------------------------------------------------------+
|                                                             |
| +---------------------------------------------------------+ |
| | [Avatar] Trần Thị B  •  2 giờ trước                     | |
| | ⭐ ĐẠT CỘT MỐC TIẾT KIỆM MỚI                            | |
| | "Cuối cùng cũng gom đủ 50% quỹ Chuyến đi Tokyo mùa hoa  | |
| |  anh đào năm sau cùng hội bạn! 🌸 Cố gắng tiếp nào!"     | |
| |                                                         | |
| | [🎯 Tiến độ: 50% Hoàn thành | ✈️ Quỹ Du Lịch Nhật Bản]  | |
| | ------------------------------------------------------- | |
| | ❤️ 15 Thả tim   👏 8 Vỗ tay   🤖 3 Mascot cổ vũ         | |
| | [💬 4 Bình luận: "Quá đỉnh", "Cho mình ké vali với"]     | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | [Avatar] Lê Hoàng C  •  5 giờ trước                     | |
| | 🏆 HOÀN THÀNH THỬ THÁCH TÀI CHÍNH                       | |
| | "Đã vượt qua thử thách 7 ngày không trà sữa, tiết kiệm  | |
| |  được một khoản kha khá cho hũ khẩn cấp! 🧋🚫"           | |
| | ------------------------------------------------------- | |
| | ❤️ 24 Thích    💬 7 Bình luận                           | |
| +---------------------------------------------------------+ |
|                                                             |
|                  [ ✏️ Chia sẻ cột mốc của bạn ]             |
+-------------------------------------------------------------+
```

---

### Màn hình 2: Danh sách & Kết nối Bạn bè (Friends Management)
*File nguồn mẫu: `static-ui/device-preview/screens/social/friends.html`*

```text
+-------------------------------------------------------------+
| [<] Bạn bè & Kết nối                                 [+ Thêm]|
+-------------------------------------------------------------+
| [🔍 Tìm bạn qua email hoặc số điện thoại...               ] |
|                                                             |
| LỜI MỜI KẾT BẠN ĐANG CHỜ (1):                               |
| [Avatar] Phạm Quốc D (phamquocd@gmail.com)                  |
|          [ Chấp nhận ✓ ]              [ Từ chối ✗ ]         |
|                                                             |
| DANH SÁCH BẠN BÈ (12):                                      |
| +---------------------------------------------------------+ |
| | [Avatar] Trần Thị B                     [ 💬 Nhắn tin ] | |
| |          Đang cùng trong Ví: Quỹ Gia Đình               | |
| |                                                         | |
| | [Avatar] Lê Hoàng C                     [ 💬 Nhắn tin ] | |
| |          Khoản nợ gần nhất: Đã tất toán                 | |
| |                                                         | |
| | [Avatar] Hoàng Minh                     [ 💬 Nhắn tin ] | |
| |          Đang nợ bạn: ₫ 4,000,000                       | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

## 4. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be`)

* **Bảng tin feeds:** `GET /api/v1/feeds` (`page`, `type: FRIENDS | GLOBAL`).
* **Đăng bài viết cột mốc:** `POST /api/v1/feeds` (`content`, `milestoneId`, `goalType`).
* **Thả cảm xúc:** `POST /api/v1/feeds/:id/reactions` (`reactionType: HEART | CLAP | MASCOT_CHEER`).
* **Danh sách bạn bè:** `GET /api/v1/friends` (`status: ACCEPTED`).
* **Gửi lời mời kết bạn:** `POST /api/v1/friends/invite` (`emailOrPhone`).
