# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: XÁC THỰC, ONBOARDING, HỒ SƠ & BẢO MẬT (AUTH, ONBOARDING, PROFILE & SECURITY)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Thân thiện, Bảo mật sinh trắc học, Cá nhân hóa sâu)*
*Căn cứ kỹ thuật: Modules `auth`, `users`, `settings`, `notifications` (`finora_be`), `device-preview/screens/auth` & `onboarding`*

---

## 1. TỔNG QUAN THIẾT KẾ & HÀNH TRÌNH KHÁCH HÀNG (ONBOARDING JOURNEY)

Ấn tượng đầu tiên quyết định đến 80% khả năng gắn bó lâu dài của người dùng. FINORA thiết kế luồng Onboarding theo phong cách **Nhẹ nhàng, Không gượng ép**:
1. **Chào đón & Xác thực (Welcome & Auth):** Đăng nhập nhanh qua Google/Apple ID hoặc Email/Mật khẩu.
2. **Chọn bạn đồng hành (Choose AI Mascot):** Cá nhân hóa trải nghiệm ngay từ phút đầu bằng cách chọn linh vật phù hợp với phong cách chi tiêu (Penny, Leo hoặc Aura).
3. **Khởi tạo số dư ban đầu (Quick Wallet Setup):** Tạo không gian ví mặc định và khai báo số dư cơ sở.
4. **Bảo mật sinh trắc học & Mã PIN:** Thiết lập mã PIN 4-6 số và FaceID/Vân tay để bảo vệ các thao tác nhạy cảm (như điều chỉnh số dư hay xóa tài khoản).

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Mở ứng dụng lần đầu] 
         │
         ├──► [Màn hình Welcome / Onboarding Carousel] ──► [Đăng nhập / Đăng ký]
         │                                                      │
         │                                                      ├──► [Chọn Linh vật Mascot]
         │                                                      ├──► [Thiết lập Hồ sơ & Tên gọi]
         │                                                      ├──► [Khai báo Ví & Số dư ban đầu]
         │                                                      └──► [Màn hình Chúc mừng: All Set! 🎉] ──► [Dashboard]
         │
[Tab Hồ sơ (Profile) trên Dashboard]
         │
         ├──► [Màn hình Quản lý Hồ sơ & Tầng tài sản]
         │
         ├──► [Cài đặt Bảo mật: Đổi mã PIN, Bật/Tắt FaceID / Vân tay]
         │
         ├──► [Cài đặt Thông báo: Cảnh báo ngân sách, Lịch nhắc nợ, Tổng kết tuần]
         │
         └──► [Trung tâm Thông báo (Notification Center)]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Đăng nhập & Xác thực (Login Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/auth/login.html`*

```text
+-------------------------------------------------------------+
|                                                             |
|                         [ LOGO FINORA ]                     |
|                         FINORA FINTECH                      |
|                 Trợ lý tài chính thông minh của bạn         |
|                                                             |
| Đăng nhập tài khoản:                                        |
| [ Email: nguyenvana@gmail.com                             ] |
| [ Mật khẩu: ••••••••••••                            [👁] ] |
|                                                             |
|              [ Ghi nhớ đăng nhập ]      [ Quên mật khẩu? ]  |
|                                                             |
| +---------------------------------------------------------+ |
| |                       [ ĐĂNG NHẬP ]                     | |
| +---------------------------------------------------------+ |
|                                                             |
|                       ─ Hoặc tiếp tục với ─                 |
|                                                             |
| [ 🌐 Đăng nhập bằng Google ]   [ 🍎 Đăng nhập bằng Apple ]   |
|                                                             |
| Chưa có tài khoản? [ Đăng ký ngay miễn phí ]                |
+-------------------------------------------------------------+
```

---

### Màn hình 2: Chọn bạn đồng hành (Choose Mascot Screen)
*File nguồn mẫu: `static-ui/device-preview/screens/onboarding/choose-mascot.html`*

```text
+-------------------------------------------------------------+
| [Bước 2/4]                                        [Bỏ qua]  |
+-------------------------------------------------------------+
|               CHỌN BẠN ĐỒNG HÀNH TÀI CHÍNH                   |
|       Mỗi linh vật sở hữu một phong cách hỗ trợ riêng       |
|                                                             |
| +---------------------------------------------------------+ |
| |  [🤖 Hình tượng Cú nhỏ Penny]        (•) Đang chọn      | |
| |  PENNY - KẾ TOÁN SĂN SALE                               | |
| |  "Tỉ mỉ, hài hước, nhắc bạn tiết kiệm từng đồng lẻ!"    | |
| |  Phong cách: Chi tiêu thông minh • Săn voucher          | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| |  [🦁 Hình tượng Sư tử Leo]           ( ) Chọn           | |
| |  LEO - THUYỀN TRƯỞNG KỶ LUẬT                            | |
| |  "Nghiêm khắc, kiên định, giúp bạn giữ vững ngân sách!" | |
| |  Phong cách: Kỷ luật thép • Không bội chi               | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| |                 [ TIẾP TỤC: THIẾT LẬP VÍ ]              | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

### Màn hình 3: Thiết lập ví ban đầu (Setup Initial Wallet)
*File nguồn mẫu: `static-ui/device-preview/screens/onboarding/setup-wallet.html`*

```text
+-------------------------------------------------------------+
| [Bước 3/4]                                                  |
+-------------------------------------------------------------+
|               KHỞI TẠO KHÔNG GIAN VÍ ĐẦU TIÊN               |
|                                                             |
| Tên ví chính của bạn:                                       |
| [ 💼 Chi tiêu sinh hoạt hàng ngày                        ]  |
|                                                             |
| Loại tiền tệ mặc định:                                      |
| [ VND - Đồng Việt Nam (₫)                                ▼ ]|
|                                                             |
| Nguồn tiền khởi điểm của bạn (*):                            |
| [ (•) Tài khoản ngân hàng ]   [ ( ) Tiền mặt ví da ]        |
|                                                             |
| Ngân hàng phát hành:                                        |
| [ Vietcombank Digibank (VCB)                             ▼ ]|
|                                                             |
| Số dư khả dụng hiện tại:                                    |
| [ ₫ 10,000,000                                           ]  |
|                                                             |
| +---------------------------------------------------------+ |
| |                    [ HOÀN TẤT THIẾT LẬP ]               | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

### Màn hình 4: Hồ sơ & Trung tâm Bảo mật (Profile & Security)
*File nguồn mẫu: `static-ui/device-preview/screens/profile/profile.html`*

```text
+-------------------------------------------------------------+
| Hồ sơ cá nhân                                    [⚙ Cài đặt]|
+-------------------------------------------------------------+
|                                                             |
|                     [Avatar Người dùng]                     |
|                      NGUYỄN HOÀNG LONG                      |
|                    nguyenhoanglong@fsi.vn                   |
|                                                             |
|                Tầng: ⭐ Nhà Tích Lũy Vàng                   |
|                Linh vật đồng hành: Penny                    |
+-------------------------------------------------------------+
| CÀI ĐẶT BẢO MẬT & TÀI KHOẢN:                                |
| [ 🔒 Khóa ứng dụng bằng Sinh trắc học (FaceID)    [ BẬT ] ] |
| [ 🔢 Đổi mã PIN xác thực giao dịch                 >      ] |
| [ 💱 Loại tiền tệ chính: VND (Đồng Việt Nam)      >      ] |
|                                                             |
| CÀI ĐẶT THÔNG BÁO:                                          |
| [ 🔔 Cảnh báo khi ngân sách vượt quá 80%          [ BẬT ] ] |
| [ ⏰ Báo cáo dòng tiền tổng kết mỗi tối Chủ nhật   [ BẬT ] ] |
|                                                             |
| [ 🚪 ĐĂNG XUẤT TÀI KHOẢN ]                                  |
+-------------------------------------------------------------+
```

---

## 4. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be`)

| Tác vụ trên Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Đăng nhập Email/Mật khẩu | `POST` | `/auth/login` | `LoginDto` (`email`, `password`) | `AuthTokenResponseDto` (`accessToken`, `refreshToken`, `user`) |
| Đăng ký tài khoản mới | `POST` | `/auth/register` | `RegisterDto` (`fullName`, `email`, `password`) | `AuthTokenResponseDto` |
| Đổi Mascot đồng hành | `PATCH`| `/users/mascot` | `UpdateMascotDto` (`mascotId: "PENNY" | "LEO" | "AURA"`) | `UserResponseDto` |
| Bật / Tắt Mã PIN xác thực | `POST` | `/users/security/pin` | `SetupPinDto` (`pin`, `confirmPin`) | Status `200 OK` |
| Lấy danh sách thông báo | `GET` | `/notifications` | `NotificationQueryDto` (`unreadOnly`, `page`) | `NotificationResponseDto[]` |
| Đánh dấu đã đọc thông báo | `PATCH`| `/notifications/:id/read` | `id` (UUID) | Status `200 OK` |
