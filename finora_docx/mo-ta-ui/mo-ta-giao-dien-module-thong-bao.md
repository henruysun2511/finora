# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: TRUNG TÂM THÔNG BÁO & CÀI ĐẶT CẢNH BÁO (NOTIFICATION CENTER & PREFERENCES)
*Dự án: FINORA — Trợ lý quản lý tài chính cá nhân & nhóm thông minh*  
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Trực quan, Tương tác theo bối cảnh, Hỗ trợ Đa kênh & Realtime Socket)*  
*Căn cứ kỹ thuật: Module `notifications`, `settings` (`finora_be`), `static-ui/ui-sample-3/screens/notif.html`, `finora_mb/lib/features/notifications`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & NGUYÊN TẮC TRẢI NGHIỆM

Trung tâm thông báo trong Finora đóng vai trò là **"Trạm điều phối thông tin và cảnh báo tài chính tức thời"**, giữ cho người dùng luôn chủ động trước mọi biến động về ngân sách, hạn nợ, dòng tiền nhóm và khuyến nghị từ AI Mascot Nora.

### 3 Nguyên tắc thiết kế cốt lõi:
1. **Phân cấp mức độ khẩn cấp (Urgency-driven Visual Hierarchy)**:
   - Màu sắc icon và badge chấm chưa đọc phản ánh chính xác tính chất thông báo: Đỏ/Cam (Cảnh báo vượt ngân sách, nợ sắp đến hạn), Xanh lá (Tiết kiệm thành công, thăng hạng tài sản), Tím (Hóa đơn định kỳ), Xanh dương (Lời khuyên Nora AI).
2. **Điều hướng theo ngữ cảnh 1-Chạm (Contextual 1-Tap Deep Linking)**:
   - Mỗi thông báo khi bấm vào không chỉ mở trang xem tĩnh mà kích hoạt ngay hành động cần thiết: Mở BottomSheet trả nợ, trang chi tiết ngân sách vượt ngưỡng, hoặc bảng duyệt chia tiền nhóm.
3. **Tôn trọng sự tập trung & Cá nhân hóa (Respectful Preferences)**:
   - Người dùng có toàn quyền bật/tắt từng nhóm thông báo cụ thể (Ngân sách, Vay nợ, Bạn bè, Mascot, Email) và thiết lập khung giờ yên tĩnh (Quiet Hours) tránh làm phiền ban đêm.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```text
[Bất kỳ màn hình nào / Header] ──► [Icon Chuông 🔔 (Badge số lượng chưa đọc)]
                                                │
                                                ▼
                         ┌──────────────────────────────────────────────┐
                         │   MÀN HÌNH 1: TRUNG TÂM THÔNG BÁO (CENTER)   │
                         └──────────────────────┬───────────────────────┘
                                                │
          ┌─────────────────────────────────────┼─────────────────────────────────────┐
          │                                     │                                     │
          ▼                                     ▼                                     ▼
[Tabs Lọc Thông Báo]                  [Item Thông Báo Cụ Thể]               [Nút ⚙️ Cài Đặt]
• Tất cả (All)                         (Bấm vào để xem & điều hướng)                  │
• Chưa đọc (Unread)                             │                                     ▼
• Tài chính (Finance)                           ▼                        ┌──────────────────────────────┐
• Xã hội & Nhóm (Social)              ┌───────────────────────┐          │ MÀN HÌNH 2: TÙY CHỌN CÀI ĐẶT │
• Hệ thống (System)                   │  DEEP LINKING ROUTE   │          │   (NOTIFICATION SETTINGS)    │
                                      │ • Chi tiết ngân sách  │          └──────────────────────────────┘
                                      │ • Trả nợ khoản vay    │          • Bật/tắt Push / Email
                                      │ • Duyệt chia tiền     │          • Ngân sách / Vay nợ
                                      │ • Chấp nhận kết bạn   │          • Hoạt động AI Nora & Bạn bè
                                      │ • Khung chat bạn bè   │          • Khung giờ yên tĩnh (Do Not Disturb)
                                      └───────────────────────┘
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### 3.1. MÀN HÌNH 1: TRUNG TÂM THÔNG BÁO (NOTIFICATION CENTER)
*Tham chiếu mockup: `static-ui/ui-sample-3/screens/notif.html` (Frame 1) & `finora_be/src/modules/notifications`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]             THÔNG BÁO               [⚙️] [✓ Đã đọc]│
├──────────────────────────────────────────────────────────────────┤
│  [ (Tất cả) 12 ]  [ (Chưa đọc) 4 ]  [ Tài chính ]  [ Nhóm & Bạn ]│
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  HÔM NAY                                                         │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [⚠️]  Ngân sách "Ăn uống" đã tiêu vượt 85%         ● (Vàng)│  │
│  │       Bạn đã chi 4.250.000 ₫ / hạn mức 5.000.000 ₫.        │  │
│  │       08:15 · [ Ngân sách ]                                │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🎉]  Mục tiêu "Quỹ khẩn cấp" đạt cột mốc 70%      ● (Xanh)│  │
│  │       Tuyệt vời! Bạn chỉ còn 3.000.000 ₫ nữa là hoàn thành.│  │
│  │       08:12 · [ Tiết kiệm ]                                │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🤖]  Nora có lời khuyên tài chính cho bạn hôm nay         │  │
│  │       Tốc độ chi tiêu tuần này giảm 12% so với tuần trước. │  │
│  │       07:30 · [ Nora AI ]                                  │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  HÔM QUA                                                         │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [⏰]  Hóa đơn tiền điện sắp đến hạn thanh toán     ● (Vàng)│  │
│  │       Hóa đơn EVN 1.450.000 ₫ đến hạn ngày 30/10/2026.    │  │
│  │       19:45 · [ Hóa đơn ]                                  │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [👥]  Hoàng Long gửi yêu cầu chia tiền "Ăn tối BBQ"        │  │
│  │       Số tiền bạn cần thanh toán: 185.000 ₫               │  │
│  │       18:02 · [ Chia tiền nhóm ]                           │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  CŨ HƠN (TUẦN NÀY)                                               │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [⭐]  Chúc mừng! Bạn đã thăng hạng "Nhà Tích Lũy Vàng"     │  │
│  │       Linh vật Penny đã tiến hóa lên cấp bậc mới.          │  │
│  │       25/10 · [ Cấp bậc tài sản ]                          │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Các thành phần cấu tạo chi tiết (Màn hình 1):
1. **Thanh Header (App Bar)**:
   - **Nút Quay lại (`<`)**: Trở về màn hình trước đó (Dashboard, Chat hoặc Ví).
   - **Tiêu đề**: "Thông báo" (Inter Bold 18px).
   - **Nút "Đánh dấu đã đọc" (`✓ Đã đọc`)**: Gọi API `PATCH /notifications/read-all`, chuyển toàn bộ thông báo sang trạng thái đã đọc và cập nhật badge số lượng về 0 tức thời qua Socket.
   - **Icon Bánh răng Cài đặt (`⚙️`)**: Mở màn hình Cài đặt tùy chọn thông báo.
2. **Thanh Bộ lọc cuộn ngang (Filter Chips Bar)**:
   - `Tất cả`: Hiển thị toàn bộ thông báo theo thứ tự thời gian giảm dần.
   - `Chưa đọc`: Chỉ lọc các thông báo có `isRead == false` (kèm số đếm unread).
   - `Tài chính`: Gom các thông báo về Ngân sách (`BUDGET_*`), Hóa đơn/Giao dịch định kỳ (`RECURRING_*`), Vay nợ (`LOAN_*`).
   - `Nhóm & Bạn bè`: Gom thông báo Lời mời ví (`WALLET_*`), Chia tiền (`SPLIT_*`), Bạn bè (`FRIEND_*`).
   - `Hệ thống`: Thông báo Bảo mật (`SECURITY_ALERT`), Thông báo chung (`SYSTEM_ANNOUNCEMENT`).
3. **Phân nhóm theo ngày (Date Headers)**:
   - `HÔM NAY`, `HÔM QUA`, `TUẦN NÀY`, `CŨ HƠN`. Chữ in hoa xám nhạt (`--text-muted`, 11px, weight 700).
4. **Thẻ thông báo (Notification Item Card)**:
   - **Hộp icon danh mục (Leading Icon Container)**: Kích thước 42x42px, bo tròn 14px, màu nền và màu icon tương ứng theo loại (xem Bảng mã màu mục 5).
   - **Phần thân (Body)**:
     - **Tiêu đề**: Tối đa 2 dòng, font Inter semi-bold 13.5px. Đậm hơn khi chưa đọc.
     - **Nội dung tóm tắt**: Font Inter regular 12px, màu `--text-muted`, hiển thị rõ số tiền format chuẩn VNĐ.
     - **Dòng metadata**: Giờ thông báo (vd: `08:15`) + Thẻ Tag phân loại bo góc tròn nhẹ (`Ngân sách`, `Hóa đơn`, `Nora AI`, `Tiết kiệm`).
   - **Chấm chưa đọc (Unread Dot Indicator)**:
     - Chấm tròn 8px ở mép phải.
     - Màu vàng Solarn Gold (`#FC9F30`) đối với cảnh báo khẩn cấp hoặc xanh Solarn Blue (`#0072D5`) đối với thông báo thường.
   - **Hành động vuốt trên Mobile (Swipe Actions)**:
     - Vuốt sang phải: Đánh dấu đã đọc / chưa đọc.
     - Vuốt sang trái: Hiện nút thùng rác đỏ xóa thông báo (`DELETE /notifications/:id`).

---

### 3.2. MÀN HÌNH 2: TÙY CHỌN CÀI ĐẶT THÔNG BÁO (NOTIFICATION PREFERENCES)
*Tham chiếu mockup: `static-ui/ui-sample-3/screens/notif.html` (Frame 2) & `finora_be/src/modules/settings/dto/request/update-notification-preferences.dto.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]         TÙY CHỌN THÔNG BÁO          [Mặc định]     │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  KÊNH NHẬN TIN                                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [📱]  Thông báo đẩy trên thiết bị (Push)            [ ON  ] │  │
│  │       Nhận thông báo tức thì khi có biến động              │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [✉️]  Email tổng kết tuần & tháng                   [ ON  ] │  │
│  │       Báo cáo dòng tiền gửi về email mỗi sáng thứ Hai      │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  CẢNH BÁO TÀI CHÍNH QUAN TRỌNG                                   │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [📊]  Cảnh báo vượt hạn mức ngân sách (>80%)        [ ON  ] │  │
│  │       Nhắc nhở trước khi bạn chi tiêu quá giới hạn         │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [⏰]  Nhắc hạn hóa đơn & khoản vay/nợ               [ ON  ] │  │
│  │       Báo trước 1 ngày và ngày đến hạn thanh toán          │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [🔄]  Giao dịch định kỳ tự động                     [ ON  ] │  │
│  │       Thông báo khi hệ thống tự động ghi sổ khoản chi phí  │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ĐỒNG HÀNH AI & BẠN BÈ                                           │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🤖]  Tiến hóa linh vật & Lời khuyên Nora AI        [ ON  ] │  │
│  │       Thông báo khi Mascot thăng hạng hoặc có mẹo chi tiêu │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [👥]  Hoạt động bạn bè & Chia tiền nhóm             [ ON  ] │  │
│  │       Yêu cầu chia tiền, chấp nhận bạn bè, tin nhắn nhóm   │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  KHUNG GIỜ YÊN TĨNH (DO NOT DISTURB)                             │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🌙]  Không làm phiền ban đêm                       [ ON  ] │  │
│  │       Tắt âm thanh thông báo từ 22:00 đến 07:00 sáng hôm sau│  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Các trường cấu hình tương ứng Backend (`finora_be`):
| Mục trên giao diện | Trường trong DTO / DB | Ý nghĩa & Hành vi |
| :--- | :--- | :--- |
| **Thông báo đẩy (Push)** | `pushNotifications: boolean` | Master switch: nếu `false`, chặn toàn bộ socket/push ngoại trừ cảnh báo bảo mật khẩn cấp. |
| **Email tổng kết** | `emailNotifications: boolean` | Bật/tắt gửi email báo cáo tài chính hàng tuần. |
| **Cảnh báo ngân sách** | `budgetAlerts: boolean` | Bật/tắt các thông báo loại `BUDGET_WARNING` và `BUDGET_EXCEEDED`. |
| **Nhắc hạn vay nợ & hóa đơn**| `loanReminders: boolean` | Bật/tắt các thông báo loại `LOAN_DUE` và `LOAN_PAYMENT_RECEIVED`. |
| **Giao dịch định kỳ** | `recurringReminders: boolean` | Bật/tắt thông báo khi cron job tạo giao dịch lặp lại `RECURRING_EXECUTED`. |
| **Tiến hóa linh vật** | `mascotEvolutionAlerts: boolean`| Bật/tắt thông báo `ASSET_TIER_UP`, `ASSET_TIER_DOWN`, `SAVINGS_GOAL_*`. |
| **Bạn bè & Chia tiền** | `friendActivityAlerts: boolean`| Bật/tắt thông báo kết bạn, bài đăng bảng tin và chia bill nhóm `SPLIT_*`. |
| **Tin nhắn trực tiếp** | `directMessages: boolean` | Bật/tắt thông báo tin nhắn riêng tư `NEW_DIRECT_MESSAGE`. |

---

## 4. MA TRẬN PHÂN LOẠI THÔNG BÁO & ĐIỀU HƯỚNG THEO NGỮ CẢNH (DEEP LINK MATRIX)

Hệ thống FINORA phân bổ 19 loại thông báo theo 8 nhóm chức năng, liên kết chặt chẽ giữa Backend, Socket Realtime và Điều hướng ứng dụng Mobile:

| STT | Mã NotificationType (`finora_be`) | Nhóm nghiệp vụ | Màu sắc & Icon Solarn | Tiêu đề mẫu trên UI | Hành động khi click (Deep Link Route) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | `BUDGET_WARNING` | Ngân sách | ⚠️ Vàng cam (`#FC9F30`) | Ngân sách [Tên danh mục] đã chạm 80% | `/budgets/:relatedEntityId` (Mở chi tiết ngân sách) |
| **2** | `BUDGET_EXCEEDED` | Ngân sách | 🚨 Đỏ rực (`#EE343B`) | Cảnh báo: Ngân sách [Tên] đã bị bội chi! | `/budgets/:relatedEntityId` (Khuyến nghị cắt giảm từ AI) |
| **3** | `RECURRING_EXECUTED` | Định kỳ | 🔄 Tím Solarn (`#6B55DF`) | Tự động ghi nhận giao dịch định kỳ | `/transactions/:relatedEntityId` (Chi tiết giao dịch) |
| **4** | `LOAN_DUE` | Vay nợ | ⏰ Đỏ cam (`#FA6E1D`) | Khoản vay/nợ đến hạn thanh toán | `/loans/:relatedEntityId` (Mở form trả nợ nhanh) |
| **5** | `LOAN_PAYMENT_RECEIVED` | Vay nợ | 💵 Xanh lá (`#00B764`) | Bạn đã nhận thanh toán khoản nợ | `/loans/:relatedEntityId` (Xem lịch sử trả nợ) |
| **6** | `SAVINGS_GOAL_COMPLETED` | Tiết kiệm | 🏆 Vàng kim (`#E6AD00`) | Chúc mừng! Mục tiêu tiết kiệm đã hoàn thành | `/savings/:relatedEntityId` (Hiệu ứng pháo hoa ăn mừng) |
| **7** | `SAVINGS_GOAL_MILESTONE` | Tiết kiệm | 🎯 Xanh ngọc (`#00A19B`) | Cột mốc mới: Đạt [X]% mục tiêu tiết kiệm | `/savings/:relatedEntityId` (Tiến độ tích lũy) |
| **8** | `ASSET_TIER_UP` | Linh vật | ⭐ Vàng kim (`#E6AD00`) | Thăng hạng: Bạn đã đạt cấp [Tên Tier]! | `/profile/mascot` (Xem linh vật mới tiến hóa) |
| **9** | `ASSET_TIER_DOWN` | Linh vật | 📉 Xám xanh (`#76828B`) | Cảnh báo: Tài sản giảm xuống cấp [Tên Tier] | `/profile/mascot` (Xem phân tích tài sản từ Nora) |
| **10**| `WALLET_INVITE` | Ví chung | 🤝 Xanh dương (`#0072D5`) | [Người gửi] mời bạn tham gia ví [Tên Ví] | BottomSheet: Chấp nhận / Từ chối lời mời ví |
| **11**| `WALLET_MEMBER_CHANGED` | Ví chung | 👥 Xanh dương (`#0072D5`) | Thành viên ví chung có sự thay đổi | `/wallets/:relatedEntityId` (Xem danh sách thành viên) |
| **12**| `FRIEND_REQUEST` | Bạn bè | 👤 Tím Solarn (`#6B55DF`) | [Tên] đã gửi cho bạn lời mời kết bạn | Dialog: Đồng ý / Bỏ qua lời mời |
| **13**| `FRIEND_ACCEPTED` | Bạn bè | ✨ Xanh lá (`#00B764`) | [Tên] đã chấp nhận lời mời kết bạn | `/friends/:relatedEntityId` (Xem trang cá nhân bạn bè) |
| **14**| `FRIEND_TRANSACTION_POSTED`| Bảng tin | 📰 Xanh ngọc (`#00A19B`) | [Tên bạn] vừa chia sẻ một giao dịch mới | `/feeds#post-:relatedEntityId` (Cuộn tới bài đăng) |
| **15**| `POST_REACTED` | Bảng tin | ❤️ Hồng phấn (`#DF4B9D`) | [Tên bạn] đã thả cảm xúc vào bài viết của bạn| `/feeds#post-:relatedEntityId` (Xem lượt tương tác) |
| **16**| `NEW_DIRECT_MESSAGE` | Tin nhắn | 💬 Xanh dương (`#0072D5`) | Tin nhắn mới từ [Tên người gửi] | `/chat/direct/:relatedEntityId` (Mở phòng chat) |
| **17**| `SPLIT_REQUEST` | Chia tiền | 🧾 Cam Solarn (`#FA6E1D`) | Bạn có yêu cầu chia tiền trong [Tên Nhóm] | `/split-expenses/:relatedEntityId` (Bảng phân chia tiền) |
| **18**| `SPLIT_CONFIRMED` | Chia tiền | ✅ Xanh lá (`#00B764`) | Khoản chia tiền [Tên bill] đã được chốt | `/split-expenses/:relatedEntityId` (Xác nhận trả bill) |
| **19**| `SECURITY_ALERT` | Hệ thống | 🛡️ Đỏ rực (`#EE343B`) | Cảnh báo đăng nhập mới từ thiết bị lạ | `/settings/security` (Đổi mật khẩu / Khóa tài khoản) |

---

## 5. CÁC TRẠNG THÁI GIAO DIỆN ĐẶC THÙ (UI STATES & REALTIME INTERACTIONS)

### 5.1. Trạng thái Trống (Empty State)
Khi người dùng đã đọc hết thông báo hoặc tài khoản mới tạo chưa có phát sinh cảnh báo:
- Hình minh họa: Linh vật Nora đeo kính mát đang thư thái nằm nghỉ ngơi trên chiếc võng.
- Tiêu đề: **"Hộp thư của bạn hoàn toàn trống!"**
- Phụ đề: *"Tất cả ngân sách và hóa đơn đều đang trong tầm kiểm soát an toàn. Tiếp tục duy trì phong độ nhé!"*
- Nút bấm gợi ý: `[ Xem Báo cáo tuần ]` hoặc `[ Trò chuyện với Nora AI ]`.

### 5.2. Thông báo thời gian thực (In-App Realtime Toast / Banner)
Khi người dùng đang mở ứng dụng và Backend phát sự kiện `notification:received` qua WebSocket (`/notifications` namespace):
- Một **Dynamic Island Banner** trượt nhẹ từ đỉnh màn hình xuống (Slide down trong 300ms, độ trễ hiển thị 4 giây).
- Chứa icon phân loại màu, tiêu đề thông báo ngắn gọn và âm thanh thông báo nhẹ nhàng (haptic feedback nhẹ).
- Người dùng có thể chạm vào để mở trực tiếp deep link hoặc vuốt ngược lên trên để ẩn nhanh.

### 5.3. Trạng thái Đang tải (Loading Skeleton)
- Hiển thị 5 khung xương xám bo tròn shimmer mô phỏng các thẻ thông báo: 1 vòng tròn icon 42x42px, 2 vạch chữ tiêu đề và 1 vạch metadata thời gian ngắn.

---

## 6. QUY CHUẨN THIẾT KẾ & BẢNG MÃ MÀU CHUẨN SOLAR FINTECH

Áp dụng đồng bộ các Design Tokens đã quy định trong `finora_mb/lib/app/theme/app_colors.dart` và `static-ui/ui-sample-3/styles.css`:

```css
/* Bảng màu Solarn FinTech cho Module Thông Báo */
:root {
  /* Nền và Bề mặt */
  --notif-bg-light: #EFF6FB;        /* Nền tổng thể Dashboard */
  --notif-card-light: #FFFFFF;      /* Thẻ thông báo sáng */
  --notif-bg-dark: #07141E;         /* Nền tối sâu */
  --notif-card-dark: #0E2232;       /* Thẻ thông báo nền tối */
  --notif-border-light: #DFE6EB;
  --notif-border-dark: #1B3549;

  /* Điểm nhấn & Trạng thái phân loại */
  --notif-accent-blue: #0072D5;     /* Nora AI, Tin nhắn, Ví chung */
  --notif-accent-orange: #FA6E1D;   /* Chia tiền nhóm, Nợ đến hạn */
  --notif-accent-gold: #FC9F30;     /* Cảnh báo ngân sách, Cấp bậc tài sản */
  --notif-accent-green: #00B764;    /* Tiết kiệm đạt mốc, Trả nợ thành công */
  --notif-accent-red: #EE343B;      /* Vượt ngân sách khẩn cấp, Bảo mật */
  --notif-accent-violet: #6B55DF;   /* Hóa đơn định kỳ, Bạn bè */
  --notif-accent-teal: #00A19B;     /* Bảng tin, Cột mốc tiết kiệm */

  /* Chấm Unread Indicator */
  --unread-dot-gold: #FC9F30;       /* Chấm vàng Solarn cho cảnh báo tài chính */
  --unread-dot-blue: #0072D5;       /* Chấm xanh Solarn cho tin thông thường */
}
```

---

## 7. CHECKLIST NGHIỆP VỤ & KIỂM THỬ GIAO DIỆN (QA / ACCEPTANCE CRITERIA)

- [ ] **Badge số lượng chưa đọc**: Icon chuông trên Header luôn phản ánh đúng `unreadCount` từ API `GET /notifications/unread-count` và tự động cập nhật không cần reload khi có sự kiện `notification:unread_count` qua Socket.
- [ ] **Đánh dấu đã đọc**: Nhấp vào từng thông báo đổi `isRead = true` tức thì; bấm nút `"✓ Đánh dấu tất cả"` xóa sạch toàn bộ chấm unread trên danh sách.
- [ ] **Lọc danh mục (Tabs)**: Chuyển đổi mượt mà giữa các tab `Tất cả`, `Chưa đọc`, `Tài chính`, `Nhóm & Bạn bè` mà không bị giật trang.
- [ ] **Deep Link chuẩn xác**: 100% các thẻ thông báo khi nhấn đều mở đúng màn hình và nạp đúng ID đối tượng tương ứng (`relatedEntityType`, `relatedEntityId`).
- [ ] **Tôn trọng cài đặt cá nhân**: Khi người dùng tắt `budgetAlerts` hoặc `friendActivityAlerts` trong Cài đặt thông báo, backend và app tuyệt đối không phát sinh thông báo thuộc nhóm đó.
- [ ] **Tương thích giao diện kép (Light / Dark Mode)**: Mọi chữ, icon, đường viền và thẻ nền hiển thị sắc nét, không bị chói hoặc tương phản kém ở cả hai chế độ sáng/tối.
