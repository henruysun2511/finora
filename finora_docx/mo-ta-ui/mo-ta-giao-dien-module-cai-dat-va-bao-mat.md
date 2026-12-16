# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: CÀI ĐẶT HỆ THỐNG, KHÓA BẢO MẬT & BYOK AI (SETTINGS, APP LOCK & CUSTOM AI CONFIG)
*Dự án: FINORA — Trợ lý quản lý tài chính cá nhân & nhóm thông minh*  
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Bảo mật cao, Cá nhân hóa đa chiều, Hỗ trợ BYOK)*  
*Căn cứ kỹ thuật: Module `settings`, `auth`, `mascots` (`finora_be`), `static-ui/ui-sample-3/screens/settings.html`, `lock.html`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & NGUYÊN TẮC BẢO MẬT

Module **Cài đặt & Bảo mật** là trung tâm kiểm soát toàn bộ trải nghiệm người dùng trong FINORA, từ thẩm mỹ giao diện, bảo vệ dữ liệu tài chính nhạy cảm, đến việc mở rộng năng lực trí tuệ nhân tạo (AI) theo nhu cầu cá nhân.

### 3 Nguyên tắc trải nghiệm cốt lõi:
1. **Bảo mật đa tầng không ma sát (Frictionless Multi-layer Security)**:
   - Cho phép khóa toàn bộ ứng dụng bằng mã PIN 4 số hoặc Sinh trắc học (Face ID / Vân tay). Tùy chọn yêu cầu xác thực riêng khi thực hiện giao dịch lớn hoặc chuyển tiền (`requirePinForTransactions`).
2. **Quyền riêng tư tối đa với BYOK AI (Bring Your Own Key)**:
   - Người dùng có thể sử dụng AI mặc định của FINORA hoặc chủ động kết nối API Key riêng (Google Gemini, OpenAI GPT-4o, Claude) để kiểm soát 100% dữ liệu tài chính và không bị giới hạn hạn mức câu hỏi.
3. **Cá nhân hóa Solarn FinTech toàn diện (Total FinTech Personalization)**:
   - Chuyển đổi linh hoạt Theme Sáng / Tối / Tự động theo hệ thống; tùy chỉnh tiền tệ hiển thị (VND, USD, EUR...); tùy biến tính cách và độ nhạy của Mascot Nora (Nghiêm khắc, Cân bằng, Hài hước).

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```text
[Tab "Cá nhân / Hồ sơ" / Icon ⚙️] ──► [MÀN HÌNH 1: TRUNG TÂM CÀI ĐẶT (SETTINGS HUB)]
                                              │
          ┌───────────────────────────────────┼───────────────────────────────────┐
          │                                   │                                   │
          ▼                                   ▼                                   ▼
┌───────────────────────────┐       ┌───────────────────────────┐       ┌───────────────────────────┐
│ MÀN HÌNH 2: KHÓA BẢO MẬT  │       │ MÀN HÌNH 3: CẤU HÌNH      │       │ MÀN HÌNH 4: TÙY CHỌN      │
│ (APP LOCK & PIN/BIOMETRIC)│       │ BYOK AI & LINH VẬT NORA   │       │ HIỂN THỊ & XUẤT DỮ LIỆU   │
├───────────────────────────┤       ├───────────────────────────┤       ├───────────────────────────┤
│ • Bật/tắt App Lock        │       │ • Chọn nhà cung cấp AI    │       │ • Chế độ Sáng / Tối       │
│ • Thiết lập / Đổi mã PIN  │       │ • Nhập Google Gemini Key  │       │ • Tiền tệ mặc định        │
│ • Bật Face ID / Vân tay   │       │ • Nhập OpenAI Key         │       │ • Ngôn ngữ (VI / EN)      │
│ • Khóa khi chuyển tiền    │       │ • Độ nhạy & Giọng điệu    │       │ • Xuất PDF / Excel / CSV  │
└───────────────────────────┘       └───────────────────────────┘       └───────────────────────────┘
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### 3.1. MÀN HÌNH 1: TRUNG TÂM CÀI ĐẶT (SETTINGS HUB)
*Tham chiếu: `static-ui/ui-sample-3/screens/settings.html` & `finora_be/src/modules/settings/settings.controller.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]             CÀI ĐẶT HỆ THỐNG                       │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  HỒ SƠ TÀI KHOẢN                                                 │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ 👤 Avatar ]  Hoàng Long                                   │  │
│  │                hoanglong.finora@gmail.com                   │  │
│  │                Tầng: Nhà Tích Lũy Vàng ⭐ (Penny)          │  │
│  │                [ ✎ Chỉnh sửa hồ sơ cá nhân ]                │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  AN NINH & BẢO MẬT                                               │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🔒]  Khóa ứng dụng (Mã PIN & Face ID)            [ ĐANG BẬT ]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [🔑]  Đổi mã PIN bảo mật                            [ > ]   │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [🛡️]  Yêu cầu PIN khi xác nhận giao dịch         [  ON   ] │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [👁️]  Mặc định ẩn số dư tài sản trên Dashboard     [  ON   ] │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  TRÍ TUỆ NHÂN TẠO (AI & MASCOT)                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🤖]  Cấu hình AI riêng (BYOK API Key)         [ Gemini 2.5 ]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [🎭]  Tính cách linh vật Nora                   [ Cân bằng ▾]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [⚡]  Độ nhạy cảnh báo chi tiêu               [ Chỉ bất thường▾]│
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  GIAO DIỆN & TÙY CHỌN CHUNG                                      │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🌓]  Chế độ giao diện (Theme)                 [ Tự động ▾ ]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [💵]  Tiền tệ chính mặc định                        [ VND ▾ ]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [🌐]  Ngôn ngữ (Language)                      [ Tiếng Việt▾]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [📂]  Quản lý danh mục thu chi                      [ 12 DM ]│  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ [📥]  Xuất dữ liệu sao kê tài chính           [ Excel / PDF ]│  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  [ 🚪 ĐĂNG XUẤT TÀI KHOẢN ]       Phiên bản ứng dụng: v2.4.0     │
└──────────────────────────────────────────────────────────────────┘
```

---

### 3.2. MÀN HÌNH 2: MÀN HÌNH KHÓA BẢO MẬT PIN & SINH TRẮC HỌC (APP LOCK & BIOMETRIC)
*Tham chiếu: `static-ui/ui-sample-3/screens/lock.html` & `finora_be/src/modules/settings/dto/request/setup-pin.dto.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│                             [ 🛡️ ]                               │
│                             FINORA                               │
│                     Nhập mã PIN để mở khóa                       │
│                                                                  │
│                          ●   ●   ●   ○                           │
│                     (3/4 số đã được nhập)                        │
│                                                                  │
│                      ┌───┐   ┌───┐   ┌───┐                       │
│                      │ 1 │   │ 2 │   │ 3 │                       │
│                      └───┘   └───┘   └───┘                       │
│                      ┌───┐   ┌───┐   ┌───┐                       │
│                      │ 4 │   │ 5 │   │ 6 │                       │
│                      └───┘   └───┘   └───┘                       │
│                      ┌───┐   ┌───┐   ┌───┐                       │
│                      │ 7 │   │ 8 │   │ 9 │                       │
│                      └───┘   └───┘   └───┘                       │
│                      ┌───┐   ┌───┐   ┌───┐                       │
│                      │ 🔍│   │ 0 │   │ ⌫ │                       │
│                      └───┘   └───┘   └───┘                       │
│                                                                  │
│            [ 🧬 Chạm vân tay / Sử dụng Face ID ]                 │
│                                                                  │
│                      Quên mã PIN bảo mật?                        │
└──────────────────────────────────────────────────────────────────┘
```

#### Quy tắc tương tác Khóa bảo vệ:
- **Bàn phím số an toàn (Scrambled PIN Numpad - Tùy chọn)**: Hỗ trợ xáo trộn vị trí các số 0-9 ngẫu nhiên để chống nhìn trộm khi thao tác nơi công cộng.
- **Hạn mức thử sai (Rate Limit)**: Sai quá 5 lần liên tiếp ➔ Khóa tạm thời 5 phút; gửi thông báo bảo mật `SECURITY_ALERT` đến email đăng ký.
- **Tự động kích hoạt Face ID / Vân tay**: Khi mở app, modal sinh trắc học hệ thống tự động bật lên; nếu người dùng hủy mới hiển thị bàn phím nhập PIN.

---

### 3.3. MÀN HÌNH 3: CẤU HÌNH BYOK AI & LINH VẬT NORA (AI PROVIDER & BYOK MODAL)
*Tham chiếu: `finora_be/src/modules/settings/dto/request/update-ai-settings.dto.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│                          [── Handle ──]                          │
│  CẤU HÌNH TRÍ TUỆ NHÂN TẠO (BYOK AI)                    [ ✕ Đóng ]│
├──────────────────────────────────────────────────────────────────┤
│  FINORA hỗ trợ cơ chế BYOK (Bring Your Own Key) giúp bạn dùng    │
│  chính API Key của mình, bảo mật 100% dữ liệu tài chính riêng tư.│
│                                                                  │
│  NHÀ CUNG CẤP MÔ HÌNH AI                                         │
│  [ (●) Google Gemini (Khuyên dùng) ]  [ ( ) OpenAI ChatGPT ]     │
│                                                                  │
│  MÔ HÌNH SỬ DỤNG (MODEL)                                         │
│  [ Gemini 2.5 Flash (Nhanh & Tiết kiệm)                       ▾] │
│                                                                  │
│  API KEY CỦA BẠN (GOOGLE AI STUDIO)                              │
│  [ AIzaSyD7k90qL2mX...                                    👁️ ]  │
│  🔒 Key được mã hóa AES-256 an toàn trong cơ sở dữ liệu backend. │
│  [ Nhận API Key miễn phí tại aistudio.google.com ↗ ]             │
│                                                                  │
│  GIỌNG ĐIỆU PHẢN HỒI CỦA NORA (TONE)                             │
│  [ ( ) Nghiêm khắc ]      [ (●) Cân bằng ]      [ ( ) Hài hước ] │
│                                                                  │
│  ĐỘ NHẠY CẢNH BÁO CHI TIÊU (SENSITIVITY)                         │
│  [ ( ) Mọi khoản chi ]    [ (●) Chỉ chi tiêu bất thường ]        │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ ✓ LƯU VÀ KIỂM TRA KẾT NỐI API ]                          │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

---

## 4. MA TRẬN API BACKEND & ĐẶC TẢ KỸ THUẬT (`finora_be/src/modules/settings`)

| STT | Phương thức & Endpoint | DTO Request / Response | Ý nghĩa nghiệp vụ trên giao diện |
| :---: | :--- | :--- | :--- |
| **1** | `GET /api/v1/settings` | ➔ `UserSettingsResponseDto` | Lấy toàn bộ cấu hình cài đặt của user (theme, pin, appLock, aiProvider, mascot). |
| **2** | `PUT /api/v1/settings` | `UpdateSettingsDto` ➔ `UserSettingsResponseDto` | Cập nhật tiền tệ, theme, ngôn ngữ, quyền riêng tư mặc định. |
| **3** | `POST /api/v1/settings/pin/setup` | `SetupPinDto { pin: "1234" }` ➔ `void` | Thiết lập mã PIN lần đầu; băm mật mã bằng `bcrypt`. |
| **4** | `POST /api/v1/settings/pin/verify` | `VerifyPinDto { pin: "1234" }` ➔ `{ valid: true }` | Xác thực PIN khi mở app hoặc khi thực hiện giao dịch lớn. |
| **5** | `POST /api/v1/settings/pin/change` | `ChangePinDto { oldPin, newPin }` ➔ `void` | Đổi mã PIN bảo mật mới. |
| **6** | `DELETE /api/v1/settings/pin` | `VerifyPinDto { pin }` ➔ `void` | Tắt mã PIN & tắt tính năng App Lock. |
| **7** | `PATCH /api/v1/settings/ai` | `UpdateAiSettingsDto { aiProvider, aiApiKey, aiModel }` ➔ `UserSettingsResponseDto` | Cập nhật API Key cá nhân BYOK và Model lựa chọn. |
| **8** | `GET /api/v1/settings/export` | `format: 'excel' \| 'pdf' \| 'csv'` ➔ Binary Stream | Xuất toàn bộ sao kê sổ thu chi của người dùng ra file tải về. |

---

## 5. BẢNG MÃ MÀU & TOKENS SOLAR FINTECH THEME CHO MODULE SETTINGS

Áp dụng chuẩn `AppColors` từ `finora_mb/lib/app/theme/app_colors.dart`:
- **Nền màn hình khóa Dark Mode**: `#040B11` với logo Nora nổi bật ở giữa.
- **Phím số PIN tròn**: Đường kính 72px, nền `rgba(255, 255, 255, 0.08)`, text trắng `#FFFFFF`, hiệu ứng gợn sóng khi nhấn.
- **Chấm PIN Dots**: Chấm chưa nhập viền xám mờ; chấm đã nhập màu xanh Solarn `#0072D5` hoặc xanh ngọc sáng `#00B764`.
- **Card nhóm cài đặt**: Bo tròn 20px, viền mảnh `--border`, các hàng phân cách bằng đường line viền mờ 1px.
