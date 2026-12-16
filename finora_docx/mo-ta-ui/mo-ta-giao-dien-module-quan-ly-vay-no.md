# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: QUẢN LÝ SỔ VAY, CHO VAY & MUA TRẢ GÓP (LOANS, DEBTS & INSTALLMENT MANAGEMENT)
*Dự án: FINORA — Trợ lý quản lý tài chính cá nhân & nhóm thông minh*  
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Trực quan, Tách bạch vị thế ròng, Tương tác xã hội 1-chạm & Đồng bộ số dư kép)*  
*Căn cứ kỹ thuật: Module `loans`, `transactions`, `wallets` (`finora_be`), `static-ui/device-preview/screens/loans/`, `finora_mb/lib/features/loans`*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & TRIẾT LÝ NGHIỆP VỤ

Module **Sổ Vay & Nợ (Loans & Debts)** trong FINORA giải quyết triệt để sự "nhạy cảm và phức tạp" trong các mối quan hệ tiền bạc cá nhân, từ nợ bạn bè đồng nghiệp, mượn người thân, cho đến các gói mua sắm trả góp 0% tại các chuỗi bán lẻ.

### 3 Nguyên tắc trải nghiệm cốt lõi:
1. **Nhận thức vị thế ròng tức thì (Net Debt Position Glance)**:
   - Thay vì chỉ nhìn từng khoản nợ riêng lẻ, thẻ Hero tổng quan hiển thị ngay **"Vị thế nợ ròng"**: Tổng tiền cần thu về (Cho vay) trừ đi Tổng tiền phải trả (Đi vay & Trả góp). Người dùng biết ngay mình đang "thặng dư" hay "áp lực nợ" chỉ trong 1 giây.
2. **Đồng bộ số dư kép tự động (Dual-Record & Balance Automation)**:
   - Khi ghi nhận khoản cho vay (`LENT`), tiền trong ví lập tức được trừ đi; khi người vay trả nợ từng phần, số dư ví tự động tăng lên và sinh giao dịch thu hồi nợ minh bạch. Người dùng không bao giờ phải làm 2 lần thao tác thủ công.
3. **Nhắc nợ 1-Chạm tinh tế & Tương tác xã hội (Polite 1-Click Social Remind)**:
   - Xóa bỏ cảm giác ngại ngùng khi đòi nợ nhờ tính năng liên kết tài khoản bạn bè FINORA (`counterpartyUserId`). Chỉ cần 1 nút bấm "Nhắc nợ", hệ thống sẽ thay mặt gửi thông báo lịch sự qua Push/Socket (có giới hạn chống spam 6 tiếng/lần). Người được tag cũng có quyền tự gỡ liên kết nếu bị tag nhầm.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```text
[Dashboard / Trang chủ] ──► [Widget Sổ Nợ] ──┐
                                             ▼
                        ┌──────────────────────────────────────────────┐
                        │    MÀN HÌNH 1: TỔNG QUAN SỔ VAY & NỢ (LIST)  │
                        │    (Hero Net Card, Tabs Lọc, Danh sách nợ)   │
                        └──────────────────────┬───────────────────────┘
                                               │
          ┌────────────────────────────────────┼────────────────────────────────────┐
          │                                    │                                    │
          ▼                                    ▼                                    ▼
[Nút "+ Thêm khoản mới"]              [Click vào 1 Card nợ]               [Tabs Phân Loại]
          │                                    │                          • 🤝 Cho vay (Lent)
          ▼                                    ▼                          • 💸 Đi vay (Borrowed)
┌──────────────────────────────┐     ┌──────────────────────────────┐     • 🛵 Trả góp (Installment)
│ MÀN HÌNH 2: TẠO MỚI KHOẢN NỢ │     │  MÀN HÌNH 3: CHI TIẾT KHOẢN  │     • ✅ Đã xong (Settled)
│ • Cho vay / Đi vay / Trả góp │     │   (Tiến độ, Hạn trả, Lịch sử)│
│ • Chọn đối tác (tag bạn bè)  │     └──────────────┬───────────────┘
│ • Số tiền & Nguồn ví         │                    │
│ • Lãi suất & Hạn thanh toán  │     ┌──────────────┴──────────────┐
└──────────────────────────────┘     │                             │
                                     ▼                             ▼
                      ┌──────────────────────────────┐ ┌──────────────────────────────┐
                      │ MÀN HÌNH 4: GHI NHẬN TRẢ NỢ  │ │ MÀN HÌNH 5: NHẮC NỢ / BẠN BÈ │
                      │ (BOTTOM SHEET PAYMENT MODAL) │ │ • Nhắc nợ 1-click (Socket)   │
                      │ • Trả hết / Trả từng đợt     │ │ • Gỡ tag bạn bè liên kết     │
                      │ • Nguồn ví nhận/trả tiền     │ └──────────────────────────────┘
                      └──────────────────────────────┘
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### 3.1. MÀN HÌNH 1: TỔNG QUAN SỔ VAY & NỢ (LOANS OVERVIEW & LIST)
*Tham chiếu mockup: `static-ui/device-preview/screens/loans/list.html` & `finora_be/src/modules/loans/loans.controller.ts` (API 1, 2)*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]             SỔ VAY & NỢ             [ + Thêm mới ] │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ VỊ THẾ NỢ RÒNG (NET DEBT POSITION)                         │  │
│  │ + ₫ 14.500.000                                             │  │
│  │                                                            │  │
│  │ Cần thu về:  ₫ 18.200.000 (+)     Phải trả:  ₫ 3.700.000 (-)│  │
│  │ (3 khoản cho vay)                 (1 khoản vay · 1 trả góp)│  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 🤖 [Nora AI]: Hoàng Long còn nợ bạn 2.000.000 ₫ đã quá hạn │  │
│  │    3 ngày. Bạn có muốn gửi thông báo nhắc nợ không? [Nhắc]  │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  [ (🤝 Cho vay) 3 ]  [ 💸 Đi vay (1) ]  [ 🛵 Trả góp (1) ] [ ✅ Xong ]│
├──────────────────────────────────────────────────────────────────┤
│  [🔍 Tìm theo tên người, ghi chú...]       [ ↕ Sắp xếp: Hạn gần ]│
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [👤]  Hoàng Long (Bạn bè FINORA ⭐)              ₫ 2.000.000│  │
│  │       Cho vay cọc nhà trọ                        [ QUÁ HẠN ]│  │
│  │       Đã trả: ₫ 0 / 2.000.000 (0%)                          │  │
│  │       [----------------------------------------]            │  │
│  │       Hạn trả: 25/10/2026 (Quá 3 ngày)        [ 🔔 Nhắc nợ ]│  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [👤]  Trần Ngọc                                  ₫ 4.500.000│  │
│  │       Cho mượn mua laptop                                   │  │
│  │       Đã trả: ₫ 3.000.000 / 4.500.000 (66.7%)  [ Còn 1.5M ]│  │
│  │       [=========================>--------------]            │  │
│  │       Hạn trả: 15/11/2026 (Còn 18 ngày)       [ + Trả nợ ]  │  │
│  └────────────────────────────────────────────────────────────┘  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [🏢]  FE Credit - Trả góp iPhone 16 Pro           ₫ 1.250.000│  │
│  │       Đợt 3/12 · Lãi suất 0%                   [ Đến hạn ]  │  │
│  │       Đã trả: ₫ 2.500.000 / 15.000.000 (16.7%)              │  │
│  │       [====>-----------------------------------]            │  │
│  │       Hạn trả: 05/11/2026 (Còn 8 ngày)        [ Thanh toán ]│  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Các thành phần chính (Màn hình 1):
1. **Thanh Header (App Bar)**:
   - Nút quay lại Dashboard.
   - Tiêu đề: **Sổ Vay & Nợ** (font Inter 16px, weight 900).
   - Nút hành động nổi bật: `[ + Thêm mới ]` (Primary Solarn Blue `#0072D5`, bo tròn pill, đổ bóng glow).
2. **Hero Card: Vị thế nợ ròng (Net Debt Summary Card)**:
   - Gradient nhận diện Solarn: `linear-gradient(135deg, #0064BE 0%, #004D9A 60%, #FA6E1D 100%)`.
   - Dòng tiêu đề nhỏ: `VỊ THẾ NỢ RÒNG` (uppercase, opacity 0.85, 10.5px, weight 800).
   - Con số trung tâm to nổi bật: `+ ₫ 14.500.000` (Font Outfit 24px, weight 900). Màu xanh ngọc sáng nếu dương (tài sản ròng lớn hơn nợ), màu hồng cam nếu âm.
   - Hai cột tóm tắt bên dưới:
     - `Cần thu về (Cho vay)`: Màu xanh lá cây pastel (`#86EFAC`).
     - `Phải trả (Đi vay & Trả góp)`: Màu hồng nhạt (`#FCA5A5`).
3. **Thẻ Nora AI Mascot Companion**:
   - Thẻ gợi ý thông minh từ AI Mascot Nora. Tự động phát hiện các khoản nợ quá hạn (`OVERDUE`) hoặc đợt trả góp sắp tới ngày thanh toán, hiển thị phím tắt hành động nhanh `[ Nhắc nợ ]` hoặc `[ Trả ngay ]`.
4. **Segmented Tabs (Bộ lọc phân loại nợ)**:
   - Gồm 4 tab rõ ràng:
     - `🤝 Cho vay (Lent)`: Các khoản người khác nợ mình.
     - `💸 Đi vay (Borrowed)`: Các khoản mình đang nợ người khác.
     - `🛵 Trả góp (Installment)`: Các hợp đồng mua sắm trả góp định kỳ.
     - `✅ Đã xong (Settled)`: Các khoản nợ đã hoàn tất 100%.
5. **Thẻ khoản nợ (Loan Item Card)**:
   - **Avatar đối tác**: Hình tròn 44px hiển thị ảnh đại diện (nếu là bạn bè trong FINORA) hoặc 2 chữ cái đầu tên người mượn trên nền màu ngẫu nhiên.
   - **Huy hiệu bạn bè FINORA**: Icon ngôi sao xanh ⭐ nếu tài khoản đã liên kết (`counterpartyUserId`).
   - **Thanh tiến độ hoàn trả (Progress Bar)**: Thanh bo tròn 8px, dải màu gradient từ Xanh dương (`#0072D5`) sang Xanh ngọc (`#00A19B`), chuyển sang Xanh lá thuần khi đạt 100%.
   - **Badges trạng thái**:
     - `QUÁ HẠN` (Nền đỏ nhạt, chữ đỏ đậm `#EE343B`).
     - `ĐẾN HẠN` (Nền cam vàng `#FC9F30`).
     - `HOÀN TẤT` (Nền xanh lá `#00B764`).
   - **Nút hành động nhanh bên góc phải**: `[ 🔔 Nhắc nợ ]` đối với cho vay hoặc `[ + Trả nợ ]` đối với đi vay.

---

### 3.2. MÀN HÌNH 2: TẠO MỚI KHOẢN VAY / NỢ / TRẢ GÓP (CREATE LOAN)
*Tham chiếu mockup: `static-ui/device-preview/screens/loans/add.html` & `finora_be/src/modules/loans/dto/request/create-loan.dto.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Hủy]              THÊM KHOẢN VAY / NỢ                        │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  [ 🤝 Cho vay (Lent) ]    [ 💸 Đi vay (Borrowed) ]    [ 🛵 Trả góp ] │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ 👤 NGƯỜI VAY / ĐỐI TÁC                                     │  │
│  │ [ Hoàng Long                           ] [👥 Chọn bạn bè] │  │
│  │ SĐT / Thông tin liên hệ: 0987.654.321                      │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ 💵 SỐ TIỀN GỐC (VND)                                       │  │
│  │ ₫ 5.000.000                                                │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ 🏦 TÀI KHOẢN TRÍCH TIỀN / NHẬN TIỀN                        │  │
│  │ [ 💵 Ví Tiền mặt (Số dư: ₫ 8.250.000)                   ▾] │  │
│  │ [x] Tự động trừ tiền khỏi ví này khi tạo khoản cho vay    │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ 📅 HẠN HOÀN TRẢ CUỐI CÙNG                                  │  │
│  │ [ 30/11/2026                                            📅] │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ % LÃI SUẤT (TÙY CHỌN)                                      │  │
│  │ [ (●) Không tính lãi (0%)   ( ) Có tính lãi ]              │  │
│  │ Mức lãi: [ 0.8 ] % mỗi [ Tháng ▾ ]                         │  │
│  ├────────────────────────────────────────────────────────────┤  │
│  │ 📝 GHI CHÚ / MỤC ĐÍCH                                      │  │
│  │ Cho vay tiền cọc thuê nhà trọ đầu tháng                    │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ 🤝 TẠO VÀ LƯU VÀO SỔ NỢ ]                                │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Quy tắc nghiệp vụ khi tạo khoản nợ:
- **Tùy chọn `affectsBalance` (Tác động số dư)**:
  - Mặc định chọn `true`. Khi tạo khoản **Cho vay (`LENT`)**, hệ thống sẽ tự động trừ `5.000.000 ₫` từ tài khoản nguồn đã chọn và sinh 1 bản ghi giao dịch chi phí `LOAN_GIVEN`.
  - Nếu người dùng đã đưa tiền mặt từ trước đó mà chỉ muốn ghi sổ theo dõi thì bỏ tick chọn `affectsBalance`.
- **Liên kết bạn bè (`counterpartyUserId`)**:
  - Bấm `[ 👥 Chọn bạn bè ]` mở danh bạ bạn bè trong FINORA. Nếu chọn một người dùng có trong hệ thống, họ sẽ nhận được thông báo *"Bạn vừa được gắn thẻ vào một khoản nợ"* và khoản nợ sẽ xuất hiện đối ứng trong tab *Đi vay* của người đó.
- **Tùy chọn Trả góp (`INSTALLMENT`)**:
  - Khi chuyển sang tab `Trả góp`, giao diện hiện thêm mục chọn: *Số kỳ trả góp* (3, 6, 12, 24 tháng), hệ thống tự động tính số tiền phải thanh toán dự kiến mỗi tháng: `Số tiền gốc / Số kỳ`.

---

### 3.3. MÀN HÌNH 3: CHI TIẾT KHOẢN VAY & DÒNG THỜI GIAN (LOAN DETAIL)
*Tham chiếu mockup: `static-ui/device-preview/screens/loans/detail.html` & `finora_be/src/modules/loans/dto/response/loan-detail-response.dto.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│  9:41                             ● ● ●                      5G  │
├──────────────────────────────────────────────────────────────────┤
│  [< Quay lại]             CHI TIẾT KHOẢN NỢ       [ ✎ Sửa ] [ 🗑️ ]│
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │                     [ 👤 Avatar (HL) ]                     │  │
│  │                 Hoàng Long (Bạn bè FINORA)                 │  │
│  │                        ₫ 1.500.000                         │  │
│  │                Số nợ còn lại (Đã trả 66.7%)                │  │
│  │                                                            │  │
│  │           [ ⏰ Hạn trả: 15/11/2026 (Còn 18 ngày) ]         │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  THAO TÁC NHANH                                                  │
│  ┌──────────────────────────────┐┌───────────────────────────┐  │
│  │      [ + Ghi nhận trả nợ ]   ││       [ 🔔 Nhắc nợ ]      │  │
│  │        (Thu hồi nợ)          ││    (Gửi tin nhắn/Socket)  │  │
│  └──────────────────────────────┘└───────────────────────────┘  │
│                                                                  │
│  THÔNG TIN KHOẢN NỢ                                              │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ Loại giao dịch:                     🤝 Cho vay (Lent)      │  │
│  │ Số tiền gốc ban đầu:                ₫ 4.500.000            │  │
│  │ Đã thanh toán:                      ₫ 3.000.000            │  │
│  │ Tài khoản nguồn ban đầu:            Ví Tiền mặt            │  │
│  │ Ngày tạo khoản vay:                 01/10/2026             │  │
│  │ Lãi suất:                           Không tính lãi (0%)    │  │
│  │ Ghi chú:                            Cho mượn mua laptop cũ │  │
│  └────────────────────────────────────────────────────────────┘  │
│                                                                  │
│  LỊCH SỬ CÁC ĐỢT THANH TOÁN (TIMELINE)                           │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │  ●  Đợt 2: Trả chuyển khoản Vietcombank       + ₫ 1.500.000 │  │
│  │  │  20/10/2026 · 14:30 · Đã cộng vào tài khoản VCB         │  │
│  │  │                                                         │  │
│  │  ●  Đợt 1: Trả tiền mặt                       + ₫ 1.500.000 │  │
│  │     10/10/2026 · 09:15 · Đã cộng vào ví Tiền mặt           │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Các phím chức năng trên màn hình Chi tiết:
- **`[ + Ghi nhận trả nợ ]`**: Mở Bottom Sheet ghi nhận đợt thanh toán mới (xem Màn hình 4).
- **`[ 🔔 Nhắc nợ ]` (API `POST /loans/:id/remind`)**:
  - Gửi thông báo đẩy và socket tới người vay.
  - Sau khi bấm, nút chuyển sang trạng thái disabled đếm ngược 6 tiếng (`REMINDER_RATE_LIMIT_HOURS`) để tránh làm phiền đối tác.
- **`[ ✎ Sửa ]` (API `PUT /loans/:id`)**:
  - Cho phép sửa hạn trả nợ, đối tác, ghi chú. Nếu khoản nợ đã có đợt thanh toán thì khóa trường số tiền gốc để đảm bảo toàn vẹn dữ liệu kế toán (`CANNOT_EDIT_PRINCIPAL_WITH_PAYMENTS`).
- **`[ 🗑️ Xóa ]` (API `DELETE /loans/:id`)**:
  - Chỉ cho phép xóa khi chưa có đợt thanh toán nào (`CANNOT_DELETE_WITH_PAYMENTS`). Nếu `affectsBalance = true`, hệ thống tự động hoàn tiền lại vào ví nguồn ban đầu.

---

### 3.4. MÀN HÌNH 4: BOTTOM SHEET GHI NHẬN ĐỢT THANH TOÁN (RECORD PAYMENT)
*Tham chiếu: `finora_be/src/modules/loans/dto/request/create-loan-payment.dto.ts`*

```text
┌──────────────────────────────────────────────────────────────────┐
│                          [── Handle ──]                          │
│  GHI NHẬN ĐỢT THANH TOÁN NỢ                             [ ✕ Đóng ]│
├──────────────────────────────────────────────────────────────────┤
│  Số tiền còn nợ: ₫ 1.500.000                                     │
│                                                                  │
│  SỐ TIỀN THANH TOÁN LẦN NÀY                                      │
│  [ ₫ 1.500.000                                                ]  │
│  [ (Trả hết toàn bộ) ]   [ (Trả một nửa: 750k) ]   [ (500k) ]    │
│                                                                  │
│  TÀI KHOẢN NHẬN TIỀN THU NỢ                                      │
│  [ 🏦 Vietcombank Digi (Số dư: ₫ 24.500.000)                  ▾] │
│                                                                  │
│  NGÀY THANH TOÁN                                                 │
│  [ Hôm nay, 28/10/2026                                        📅] │
│                                                                  │
│  [x] Tự động cộng số tiền này vào tài khoản Vietcombank          │
│                                                                  │
│  GHI CHÚ ĐỢT THANH TOÁN                                          │
│  [ Chuyển khoản nốt số nợ còn lại qua VCB                     ]  │
│                                                                  │
│  ┌────────────────────────────────────────────────────────────┐  │
│  │ [ ✓ XÁC NHẬN THANH TOÁN (TẤT TOÁN KHOẢN NỢ) ]              │  │
│  └────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────┘
```

#### Xử lý tự động khi thanh toán:
1. **Kiểm tra số tiền**: Không cho phép nhập số tiền thanh toán lớn hơn số nợ còn lại (`LOAN_PAYMENT_EXCEEDS_REMAINING`).
2. **Tự động đổi trạng thái (Auto-Settled)**:
   - Nếu `remainingAmount - amount == 0`: Khoản nợ lập tức chuyển sang trạng thái **`SETTLED` (Đã tất toán)**, kèm hiệu ứng confetti chúc mừng trên giao diện.
3. **Cập nhật số dư & Phát sự kiện**:
   - Tài khoản nhận tiền được cộng thêm tiền, phát sự kiện Socket `EVENT_WALLET_BALANCE_UPDATED` để đồng bộ tất cả thiết bị của người dùng.

---

## 4. MA TRẬN API BACKEND & ĐẶC TẢ DỮ LIỆU LIÊN KẾT (`finora_be`)

Module Loans trên Backend cung cấp đầy đủ 10 REST API chuẩn RESTful:

| STT | Phương thức & Endpoint | Tên DTO Request / Response | Ý nghĩa nghiệp vụ trên giao diện |
| :---: | :--- | :--- | :--- |
| **1** | `GET /api/v1/loans` | `LoanQueryDto` ➔ `PaginatedResponse<LoanResponseDto>` | Lấy danh sách khoản nợ có phân trang, lọc theo type (`LENT`, `BORROWED`, `INSTALLMENT`), status (`ACTIVE`, `OVERDUE`, `SETTLED`). |
| **2** | `GET /api/v1/loans/summary` | `walletId?` ➔ `LoanSummaryResponseDto` | Lấy số liệu tính toán Hero Card: `totalLent`, `totalBorrowed`, `netPosition`, `overdueCount`. |
| **3** | `POST /api/v1/loans` | `CreateLoanDto` ➔ `LoanResponseDto` | Tạo khoản vay/nợ mới; tự động trừ/cộng tiền ví và đồng bộ giao dịch. |
| **4** | `GET /api/v1/loans/:id` | UUID ➔ `LoanDetailResponseDto` | Lấy chi tiết khoản nợ, tỷ lệ hoàn trả và 5 đợt thanh toán gần nhất. |
| **5** | `PUT /api/v1/loans/:id` | `UpdateLoanDto` ➔ `LoanResponseDto` | Chỉnh sửa khoản nợ (chặn đổi số tiền gốc nếu đã có đợt thanh toán). |
| **6** | `DELETE /api/v1/loans/:id`| UUID ➔ `void` | Xóa khoản nợ tạo nhầm (chặn nếu đã có thanh toán; hoàn tác số dư ví). |
| **7** | `POST /api/v1/loans/:id/remind` | UUID ➔ `{ success, message }` | Nhắc nợ bạn bè 1-click qua Push/Socket (rate limit 6 tiếng). |
| **8** | `DELETE /api/v1/loans/:id/counterparty` | UUID ➔ `{ success, message }` | Cho phép người bị tag nhầm tự gỡ liên kết khỏi khoản nợ. |
| **9** | `POST /api/v1/loans/:id/payments` | `CreateLoanPaymentDto` ➔ `LoanPaymentResponseDto` | Ghi nhận đợt trả nợ, tự động chuyển `SETTLED` khi trả đủ 100%. |
| **10**| `GET /api/v1/loans/:id/payments` | UUID ➔ `LoanPaymentResponseDto[]` | Lấy toàn bộ lịch sử các đợt trả nợ theo dòng thời gian timeline. |

---

## 5. THIẾT KẾ TRẢI NGHIỆM ĐẶC THÙ (EDGE CASES & EMPTY STATES)

### 5.1. Trạng thái Trống (Empty State) theo từng Tab:
- **Tab Cho vay trống**: Hình ảnh minh họa ví tiền an tâm cùng câu slogan: *"Bạn không có khoản nợ nào cần thu hồi. Tiền bạc phân minh, an tâm tích lũy!"*. Kèm nút `[ + Cho ai đó vay ]`.
- **Tab Đi vay trống**: Checkmark xanh lớn: *"Tuyệt vời! Bạn không có bất kỳ khoản nợ nào cần trả. Tự do tài chính tuyệt đối!"*.
- **Tab Trả góp trống**: Biểu tượng giỏ hàng & 0%: *"Không có khoản mua sắm trả góp nào đang kích hoạt"*.

### 5.2. Cảnh báo nợ quá hạn (Overdue Status Banner):
- Khi một khoản vay có `dueDate < Hôm nay` và `status != SETTLED`:
  - Thẻ khoản nợ đổi viền sang đỏ cam (`border: 1.5px solid #EE343B`).
  - Badge đổi thành `QUÁ HẠN X NGÀY`.
  - Nora Mascot ở Dashboard và màn hình Loans sẽ ưu tiên đưa ra lời nhắc khẩn cấp để xử lý dứt điểm.

### 5.3. Xử lý khi bị Tag nhầm bạn bè:
- Nếu User A tạo khoản nợ và gắn thẻ User B, User B sẽ nhận thông báo. Khi mở xem chi tiết, User B nhìn thấy banner:
  - *"Bạn được gắn thẻ vào khoản nợ này bởi [User A]. Nếu thông tin này không chính xác, bạn có thể [ Gỡ liên kết của tôi ]"*.
  - Bấm vào sẽ gọi API `DELETE /loans/:id/counterparty` để bảo vệ quyền riêng tư cá nhân.

---

## 6. QUY CHUẨN MÀU SẮC & TOKENS THIẾT KẾ SOLAR FINTECH

Áp dụng đồng bộ các Design Tokens từ `finora_mb/lib/app/theme/app_colors.dart`:

```css
/* Tokens thiết kế Solarn FinTech cho Module Vay Nợ */
:root {
  /* Vị thế nợ Hero Card */
  --hero-net-start: #0064BE;
  --hero-net-mid: #004D9A;
  --hero-net-end: #FA6E1D;

  /* Màu phân loại nghiệp vụ nợ */
  --loan-lent-color: #0072D5;        /* Cho vay (Xanh Solarn) */
  --loan-borrow-color: #FA6E1D;      /* Đi vay (Cam Solarn) */
  --loan-installment-color: #6B55DF; /* Mua trả góp (Tím Solarn) */
  --loan-settled-color: #00B764;     /* Đã tất toán (Xanh lá thành công) */
  --loan-overdue-color: #EE343B;     /* Quá hạn khẩn cấp (Đỏ rực) */

  /* Bề mặt & Nền */
  --loan-bg-light: #EFF6FB;
  --loan-card-light: #FFFFFF;
  --loan-bg-dark: #07141E;
  --loan-card-dark: #0E2232;
  --loan-border-light: #DFE6EB;
  --loan-border-dark: #1B3549;
}
```

---

## 7. CHECKLIST KIỂM THỬ GIAO DIỆN & NGHIỆP VỤ (QA ACCEPTANCE CRITERIA)

- [ ] **Tính toán vị thế ròng**: Số tiền `netPosition` trên Hero Card luôn bằng chính xác `totalLent - (totalBorrowed + totalInstallment)`.
- [ ] **Tự động trừ/cộng tiền ví**:
  - Tạo khoản `LENT` với `affectsBalance = true` ➔ Số dư ví nguồn lập tức bị trừ tiền.
  - Ghi nhận thanh toán trả nợ ➔ Số dư ví nhận tiền lập tức được cộng tiền.
- [ ] **Giới hạn số tiền thanh toán**: Nhập số tiền trả nợ lớn hơn `remainingAmount` ➔ Báo lỗi chặn ngay trên form.
- [ ] **Tự động chuyển trạng thái `SETTLED`**: Khi trả đủ 100% nợ ➔ Thẻ nợ tự động chuyển sang tab *Đã xong*, hiển thị hiệu ứng chúc mừng.
- [ ] **Khóa sửa số tiền gốc**: Khi khoản nợ đã có ít nhất 1 đợt trả nợ ➔ Màn hình Chỉnh sửa phải disabled ô nhập tiền gốc để chống gian lận kế toán.
- [ ] **Chặn xóa nợ đã thanh toán**: Khoản nợ đã có lịch sử trả nợ ➔ Nút xóa bị ẩn hoặc chặn kèm thông báo giải thích rõ ràng.
- [ ] **Giới hạn nhắc nợ (Anti-Spam)**: Sau khi bấm "Nhắc nợ" ➔ Nút chuyển sang trạng thái đếm ngược 6 tiếng, ngăn chặn gửi liên tục làm phiền người vay.
- [ ] **Hỗ trợ đầy đủ Light/Dark Theme**: Màu sắc tương phản cao, thẻ hero gradient giữ nguyên vẻ sang trọng ở cả hai chế độ giao diện.
