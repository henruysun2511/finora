# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: QUẢN LÝ VÍ & TÀI KHOẢN TÀI CHÍNH (ACCOUNTS & WALLETS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Tinh tế, Trực quan, Bảo mật cao)*
*Căn cứ kỹ thuật: Module `wallets` & `accounts` (`finora_be`), Flutter App (`finora_mb`), UI Sample 3 (Device Preview)*

---

## 1. TỔNG QUAN THIẾT KẾ (DESIGN OVERVIEW) & TRIẾT LÝ UX

Module **Ví & Tài khoản (Accounts & Wallets)** đóng vai trò là **"Trung tâm Quản trị Tài sản & Dòng tiền"** của hệ thống FINORA. Mọi giao dịch thu/chi, chuyển tiền, hay thiết lập ngân sách đều bắt nguồn từ nguồn tiền thuộc module này.

```
                    ┌──────────────────────────────────────────────┐
                    │               FINORA WALLET HUB              │
                    └──────────────────────┬───────────────────────┘
                                           │
                  ┌────────────────────────┴────────────────────────┐
                  ▼                                                 ▼
        ┌───────────────────┐                             ┌───────────────────┐
        │    VÍ CÁ NHÂN     │                             │     VÍ CHUNG      │
        │ (Personal Wallet) │                             │  (Shared Wallet)  │
        └─────────┬─────────┘                             └─────────┬─────────┘
                  │                                                 │
     ┌────────────┼────────────┐                       ┌────────────┼────────────┐
     ▼            ▼            ▼                       ▼            ▼            ▼
  [ Tiền mặt ]  [ VCB ]    [ MoMo ]                 [ Quỹ nhà ]  [ BIDV Chung ] [ ViettelMoney ]
```

### 3 Nguyên tắc trải nghiệm cốt lõi:
1. **Phân cấp 2 tầng rõ ràng (Wallet $\rightarrow$ Accounts):**
   - **Ví (Wallet):** Là một không gian tài chính độc lập (Không gian cá nhân, Quỹ gia đình, Quỹ hội nhóm, Chi tiêu dự án). Ví nắm giữ cài đặt quyền chia sẻ (`isShared`), vai trò thành viên (`OWNER`, `EDITOR`, `VIEWER`), và đồng tiền cơ sở (`defaultCurrency`).
   - **Tài khoản (Account):** Là các nguồn tiền thực tế nằm bên trong một Ví (`cash`, `bank`, `ewallet`, `credit`). Tất cả tài khoản trong cùng một Ví hoạt động đồng nhất với tiền tệ của ví đó.
2. **Nhận diện thương hiệu & phân loại tài chính tức thì:**
   - Hỗ trợ icon thương hiệu/ngân hàng (VCB, TCB, MB, Momo, ZaloPay...) cùng mã màu nhận diện đặc trưng (`#0072d5`, `#10B981`, `#A50064`...).
   - Hiển thị 4 số cuối tài khoản/thẻ (`accountNumberLast4: •••• 6789`) giúp người dùng đối chiếu tức thì mà vẫn đảm bảo an toàn thông tin.
3. **Bảo mật & minh bạch số dư:**
   - Chế độ ẩn/hiện số dư tài sản (`•••••••• VND`) bằng 1 chạm tiện dụng khi thao tác ở nơi công cộng.
   - Thao tác điều chỉnh số dư thực tế (`Adjust Balance`) bắt buộc nhập lý do đối soát và mã PIN bảo mật.

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Tab "Tài khoản" / Dashboard Tổng]
              │
              ├──► [Màn hình 1: Tổng quan Ví & Tài khoản (Wallets Overview)]
              │          │
              │          ├──► [Chuyển đổi Tab: "Tất cả" | "Cá nhân" | "Ví chung"]
              │          │
              │          ├──► [Nút (+) Nhanh] ──► [BottomSheet: Chọn Tạo Ví mới / Thêm Tài khoản]
              │          │                             │
              │          │                             ├──► [Màn hình 3A: Tạo Không gian Ví mới]
              │          │                             └──► [Màn hình 3B: Thêm Tài khoản nguồn tiền]
              │          │
              │          └──► [Chọn một Thẻ Ví] 
              │                     │
              │                     ▼
              │        [Màn hình 2: Chi tiết Ví & Danh sách Nguồn tiền]
              │                     │
              │                     ├──► [Tab Danh sách Tài khoản] ──► [Màn hình 4: Chi tiết Tài khoản]
              │                     │                                         │
              │                     │                                         ├──► [Lịch sử giao dịch tài khoản]
              │                     │                                         ├──► [Chỉnh sửa thông tin / Mã màu]
              │                     │                                         ├──► [Modal Điều chỉnh số dư]
              │                     │                                         └──► [Lưu trữ / Xóa tài khoản]
              │                     │
              │                     ├──► [Tab Thành viên & Phân quyền] (Nếu `isShared = true`)
              │                     │         │
              │                     │         ├──► [Modal Mời thành viên qua Email/Username]
              │                     │         └──► [Menu Đổi quyền: EDITOR / VIEWER / Rời ví]
              │                     │
              │                     └──► [Cài đặt Ví: Sửa tên, Đổi Icon, Lưu trữ hoặc Xóa ví]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Tổng quan Ví & Tài khoản (Wallets Overview Screen)
*Đường dẫn: `lib/features/wallets/presentation/screens/wallets_overview_screen.dart`*

```text
+-------------------------------------------------------------+
| [Avatar]  Ví & Tài khoản                          [Eye] [🔔] |
+-------------------------------------------------------------+
|                                                             |
| +---------------------------------------------------------+ |
| |  TỔNG TÀI SẢN KHẢ DỤNG                     [ 👁 Ẩn số ] | |
| |  ₫ 85,420,000 VND                                       | |
| |  -----------------------------------------------------  | |
| |  ↗ Tiền mặt & Thẻ: ₫ 75.420.000  | 💳 Tín dụng: -₫ 10M  | |
| +---------------------------------------------------------+ |
|                                                             |
|   (•) Tất cả (3)      ( ) Cá nhân (2)      ( ) Ví chung (1) |
|                                                             |
| DANH SÁCH KHÔNG GIAN VÍ                     [ + Thêm ví ]   |
|                                                             |
| +---------------------------------------------------------+ |
| | 💼 CHI TIÊU CÁ NHÂN                        [Chủ sở hữu] | |
| | Số dư: ₫ 45,200,000 VND                2 Tài khoản >    | |
| | ------------------------------------------------------- | |
| | [🏛 Vietcombank ••••1234]              ₫ 35,000,000     | |
| | [💵 Tiền mặt ví da]                    ₫ 10,200,000     | |
| +---------------------------------------------------------+ |
|                                                             |
| +---------------------------------------------------------+ |
| | 🏠 QUỸ GIA ĐÌNH FINORA              👥 3 Thành viên     | |
| | Số dư: ₫ 40,220,000 VND [Shared]       2 Tài khoản >    | |
| | ------------------------------------------------------- | |
| | [🏛 BIDV Gia Đình ••••8888]             ₫ 38,000,000     | |
| | [📱 Ví MoMo Family]                    ₫  2,220,000     | |
| +---------------------------------------------------------+ |
|                                                             |
|                                     [ (+) THÊM NGUỒN TIỀN ] |
+-------------------------------------------------------------+
| [Home]       [Budgets]       (*) [Wallets]       [Profile]  |
+-------------------------------------------------------------+
```

#### Thành phần UI chi tiết:
- **Header Card (Tổng tài sản ròng):** Tính toán tổng số dư thực tế quy đổi theo tiền tệ mặc định, có nút icon mắt để Toggle ẩn/hiện số dư (`••••••••`).
- **Segmented Filter Tabs:** Lọc nhanh: Tất cả, Ví cá nhân (`isShared = false`), Ví gia đình/nhóm (`isShared = true`).
- **Wallet Container Card:**
  - Tiêu đề ví, icon cảm xúc/công việc (`icon: "💼" | "🏠"`).
  - Badge vai trò của user hiện tại (`OWNER`, `EDITOR`, `VIEWER`).
  - Badge ví chia sẻ (`👥 3 TV`).
  - Danh sách rút gọn 2-3 tài khoản tiêu biểu kèm số dư từng tài khoản.
- **Floating Action Button (FAB):** Bấm mở BottomSheet lựa chọn tạo ví hoặc thêm tài khoản mới.

---

### Màn hình 2: Chi tiết Ví & Nguồn tiền (Wallet Detail Screen)
*Đường dẫn: `lib/features/wallets/presentation/screens/wallet_detail_screen.dart`*

```text
+-------------------------------------------------------------+
| [<] Chi tiết ví                       [Share 👥] [⚙ Cài đặt] |
+-------------------------------------------------------------+
|                     [ 💼 Biểu tượng ví ]                    |
|                      CHI TIÊU CÁ NHÂN                       |
|           Loại: Ví cá nhân • Tiền tệ: VND (₫)                |
|                                                             |
|                     ₫ 45,200,000 VND                        |
|                     Tổng số dư khả dụng                     |
|                                                             |
|     [ + Thêm tài khoản ]             [ ⇄ Điều chuyển tiền ] |
+-------------------------------------------------------------+
|  [ Tài khoản (2) ]               [ Thành viên (1) ]         |
+-------------------------------------------------------------+
|                                                             |
|  DANH SÁCH NGUỒN TIỀN TRONG VÍ                              |
|                                                             |
|  +-------------------------------------------------------+  |
|  | [🏛] Vietcombank Digibank                   ••• 1234  |  |
|  |     Ngân hàng • VND                                   |  |
|  |     ₫ 35,000,000 VND                    [ ⚙ Quản lý ] |  |
|  +-------------------------------------------------------+  |
|                                                             |
|  +-------------------------------------------------------+  |
|  | [💵] Tiền mặt mang theo                               |  |
|  |     Tiền mặt ví da • VND                              |  |
|  |     ₫ 10,200,000 VND                    [ ⚙ Quản lý ] |  |
|  +-------------------------------------------------------+  |
|                                                             |
|  + - - - - - - - - - - - - - - - - - - - - - - - - - - - +  |
|  | [ + ] Liên kết thêm Ngân hàng / Ví điện tử mới       |  |
|  + - - - - - - - - - - - - - - - - - - - - - - - - - - - +  |
|                                                             |
|  [📂 Xem 1 tài khoản đã lưu trữ]                            |
+-------------------------------------------------------------+
```

#### Nếu chuyển sang Tab `[ Thành viên (3) ]` (Đối với Ví dùng chung):
```text
+-------------------------------------------------------------+
| THÀNH VIÊN VÍ GIA ĐÌNH (3)                   [ + Mời bạn ]   |
|                                                             |
| [Avatar] Bạn (nguyenvana@gmail.com)                         |
|          👑 Chủ sở hữu (Owner)                              |
|                                                             |
| [Avatar] Trần Thị B (tranthib@gmail.com)                    |
|          ✏️ Biên tập viên (Editor)               [ ⠇ Menu ] |
|                                                             |
| [Avatar] Lê Hoàng C (lehoangc@gmail.com)                    |
|          👁 Người xem (Viewer)                   [ ⠇ Menu ] |
|                                                             |
| * Chú thích quyền hạn:                                      |
| - Owner: Toàn quyền thêm/xóa thành viên, xóa ví.            |
| - Editor: Được ghi chép giao dịch, thêm tài khoản.          |
| - Viewer: Chỉ được xem báo cáo & số dư.                     |
+-------------------------------------------------------------+
```

---

### Màn hình 3: Thêm / Chỉnh sửa Tài khoản (Create/Edit Account Modal)
*Đường dẫn: `lib/features/accounts/presentation/screens/create_account_sheet.dart`*

```text
+-------------------------------------------------------------+
| [x]                 Thêm tài khoản mới                      |
+-------------------------------------------------------------+
| Chọn ví chứa tài khoản:                                     |
| [ 💼 Chi tiêu cá nhân                                  ▼ ]  |
|                                                             |
| Loại tài khoản (*):                                         |
| [ (•) Ngân hàng ]  [ ( ) Ví điện tử ]  [ ( ) Tiền mặt ] ... |
|                                                             |
| Đơn vị phát hành / Tên tài khoản (*):                       |
| [ Vietcombank Digibank                                   ]  |
|                                                             |
| 4 số cuối số thẻ/tài khoản (Tùy chọn):                      |
| [ 6789                                                   ]  |
|                                                             |
| Số dư ban đầu (*):                                          |
| [ ₫  5,000,000                                           ]  |
| (Số dư tại thời điểm bắt đầu theo dõi trên Finora)          |
|                                                             |
| Đơn vị tiền tệ:                                             |
| [ VND - Đồng Việt Nam                                  ▼ ]  |
|                                                             |
| Chọn biểu tượng & Mã màu hiển thị:                          |
| [ 🏛 ] [ 💳 ] [ 📱 ] [ 💵 ] [ 🪙 ] [ 🏦 ]                   |
| ( ) #0072d5   (•) #10B981   ( ) #A50064   ( ) #F59E0B       |
|                                                             |
| +---------------------------------------------------------+ |
| |                    [ TẠO TÀI KHOẢN ]                    | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

### Màn hình 4: Điều chỉnh số dư & Quản lý Tài khoản (Adjust Balance & Detail)
*Đường dẫn: `lib/features/accounts/presentation/screens/account_detail_screen.dart`*

```text
+-------------------------------------------------------------+
| [<] Vietcombank Digibank (•••• 6789)             [ ⚙ Menu ] |
+-------------------------------------------------------------+
|                      SỐ DƯ HIỆN TẠI                         |
|                     ₫ 35,000,000 VND                        |
|            Ban đầu: ₫ 10,000,000 • Tiền tệ: VND             |
|                                                             |
|      [ ⚖️ Điều chỉnh số dư ]        [ 📊 Lịch sử biến động ]|
+-------------------------------------------------------------+
| GIAO DỊCH GẦN ĐÂY CỦA TÀI KHOẢN             [Xem tất cả >]  |
|                                                             |
| [🛒] Siêu thị WinMart                      - ₫   520,000    |
|      Hôm nay, 10:30 • Mua sắm nhu yếu phẩm                  |
|                                                             |
| [💵] Lương tháng 10                        + ₫ 25,000,000   |
|      Hôm qua, 17:00 • Thu nhập chính                        |
|                                                             |
| [⚖️] Điều chỉnh khớp sao kê ngân hàng       - ₫    50,000    |
|      15/10/2026 • Lệ phí SMS Banking                        |
+-------------------------------------------------------------+
| THAO TÁC NÂNG CAO:                                          |
| [ 📦 Lưu trữ tài khoản này ]  (Tạm ẩn, giữ nguyên lịch sử)  |
| [ 🗑️ Xóa tài khoản ]          (Chỉ khả dụng khi chưa có GD) |
+-------------------------------------------------------------+
```

#### Modal Phụ: Cân chỉnh số dư thực tế (`AdjustBalanceDto`):
```text
+-------------------------------------------------------------+
| [x]             Điều chỉnh số dư tài khoản                  |
+-------------------------------------------------------------+
| Số dư ghi nhận hiện tại: ₫ 35,000,000 VND                   |
|                                                             |
| Hướng điều chỉnh (*):                                       |
| [ (•) TĂNG SỐ DƯ (INCREASE) ]  [ ( ) GIẢM SỐ DƯ (DECREASE) ]|
|                                                             |
| Số tiền chênh lệch cần điều chỉnh (*):                      |
| [ ₫ 150,000                                              ]  |
|                                                             |
| Lý do điều chỉnh (* Bắt buộc):                              |
| [ Đối chiếu số dư thực tế với Internet Banking           ]  |
|                                                             |
| Nhập mã PIN bảo mật:                                        |
| [ • • • •                                                ]  |
|                                                             |
| [ XÁC NHẬN CẬP NHẬT ]                                       |
+-------------------------------------------------------------+
```

---

## 4. PHÂN LOẠI TÀI KHOẢN & QUY CHUẨN THỊ GIÁC (VISUAL STANDARDS & BADGES)

### 4.1. Phân loại tài khoản (`AccountType` Enum)

| `AccountType` | Tên hiển thị tiếng Việt | Icon mặc định | Mã màu khuyến nghị | Ý nghĩa thực tế |
| :--- | :--- | :---: | :---: | :--- |
| `cash` | **Tiền mặt** | `💵` / `payments_outlined` | `#10B981` (Xanh ngọc) | Tiền mặt trong ví, ống heo tiết kiệm, tiền lẻ dự phòng. |
| `bank` | **Tài khoản Ngân hàng** | `🏛` / `account_balance` | `#0072D5` (Xanh Finora) | Tài khoản thanh toán VCB, Techcombank, BIDV, MB Bank... |
| `ewallet` | **Ví điện tử** | `📱` / `account_balance_wallet` | `#A50064` (Tím hồng) | MoMo, ZaloPay, ShopeePay, Viettel Money... |
| `credit` | **Thẻ tín dụng** | `💳` / `credit_card` | `#F59E0B` (Vàng cam) | Thẻ Visa/Mastercard hạn mức tín dụng (tiêu trước trả sau). |

### 4.2. Trạng thái và Phân quyền (`WalletMemberRole` & `Status`)

| Vai trò / Trạng thái | Tên hiển thị UI | Màu sắc Badge | Quyền hạn giao diện |
| :--- | :--- | :---: | :--- |
| `owner` | **Chủ sở hữu** | `#6366F1` (Tím) | Toàn quyền: Chỉnh sửa ví, thêm/xóa thành viên, xóa ví, tạo tài khoản. |
| `editor` | **Biên tập viên** | `#10B981` (Xanh lá) | Được tạo/chỉnh sửa tài khoản trong ví, thêm thu chi, không được xóa ví. |
| `viewer` | **Người xem** | `#64748B` (Xám) | Chỉ xem số dư và lịch sử giao dịch, ẩn toàn bộ nút chỉnh sửa/thêm mới. |
| `isArchived: true` | **Đã lưu trữ** | `#94A3B8` (Ghi nhạt) | Tài khoản tạm ngưng sử dụng, không tính vào tổng tài sản khả dụng. |

---

## 5. BẢNG ÁNH XẠ DỮ LIỆU GIAO DIỆN SANG BACKEND APIS (`finora_be`)

### 5.1. Nhóm API Ví (`/api/v1/wallets`)

| Tác vụ trên Giao diện | Phương thức | Endpoint Backend | Request DTO / Payload | Response DTO xử lý |
| :--- | :---: | :--- | :--- | :--- |
| Tải danh sách ví & tổng tài sản | `GET` | `/wallets` | `WalletQueryDto` (`page`, `limit`) | `WalletResponseDto[]` |
| Lấy tổng tài sản theo ví | `GET` | `/wallets/:id/balance` | `walletId` (UUID) | `WalletBalanceResponseDto` |
| Xem danh sách tài khoản thuộc ví | `GET` | `/wallets/:id/accounts`| `walletId` (UUID) | `WalletAccountResponseDto[]` |
| Tạo không gian ví mới | `POST` | `/wallets` | `CreateWalletDto` (`name`, `icon`, `defaultCurrency`, `isShared`) | `WalletResponseDto` |
| Cập nhật tên/biểu tượng ví | `PATCH` | `/wallets/:id` | `UpdateWalletDto` (`name`, `icon`, `description`) | `WalletResponseDto` |
| Xóa ví rỗng | `DELETE`| `/wallets/:id` | `walletId` (UUID) | Status `204 No Content` |

### 5.2. Nhóm API Tài khoản nguồn tiền (`/api/v1/accounts`)

| Tác vụ trên Giao diện | Phương thức | Endpoint Backend | Request DTO / Payload | Response DTO xử lý |
| :--- | :---: | :--- | :--- | :--- |
| Tạo tài khoản ngân hàng / ví | `POST` | `/accounts` | `CreateAccountDto` (`walletId`, `name`, `type`, `currency`, `initialBalance`, `accountNumberLast4`, `icon`, `color`) | `AccountDetailDto` (Status 201) |
| Xem chi tiết tài khoản | `GET` | `/accounts/:id` | `id` (UUID) | `AccountDetailDto` |
| Cập nhật tên, icon, màu sắc | `PATCH` | `/accounts/:id` | `UpdateAccountDto` (`name`, `type`, `icon`, `color`, `accountNumberLast4`) | `AccountDetailDto` |
| Điều chỉnh số dư thực tế | `POST` | `/accounts/:id/balance-adjustments` | `AdjustBalanceDto` (`direction`, `amount`, `reason`, `pin`) + Header `Idempotency-Key` | `BalanceAdjustmentResponseDto` |
| Lưu trữ tài khoản | `POST` | `/accounts/:id/archive` | `id` (UUID) | `AccountDetailDto` (`isArchived: true`) |
| Bỏ lưu trữ | `POST` | `/accounts/:id/unarchive` | `id` (UUID) | `AccountDetailDto` (`isArchived: false`) |
| Xóa mềm tài khoản chưa có GD | `DELETE`| `/accounts/:id` | `id` (UUID) | Status `204 No Content` |

---

## 6. CÁC KỊCH BẢN TƯƠNG TÁC THỰC TẾ (REAL-WORLD USER SCENARIOS)

### Kịch bản 1: Mở Không gian "Quỹ Tiết Kiệm Mua Nhà" và Chia sẻ cho Bạn đời
1. **Bước 1:** Tại màn hình *Wallets Overview*, người dùng nhấn nút `[+ Thêm ví]`.
2. **Bước 2:** Nhập tên: *"Quỹ Mua Nhà"*, Icon: `🏠`, Bật toggle *"Ví dùng chung (Shared Wallet)"*.
3. **Bước 3:** Hệ thống gọi `POST /api/v1/wallets`. Sau khi thành công, ứng dụng mở màn hình *Chi tiết ví*.
4. **Bước 4:** Chọn Tab `Thành viên` $\rightarrow$ Nhấn `[+ Mời bạn]`, nhập email của vợ/chồng với quyền `Biên tập viên (EDITOR)`.
5. **Bước 5:** Thêm tài khoản ngân hàng số đẹp *"BIDV Tiết kiệm"* với số dư ban đầu 100.000.000 VND. Hai vợ chồng cùng theo dõi biến động số dư tức thì.

### Kịch bản 2: Đối soát số dư định kỳ hàng tháng (Cân chỉnh lệch tiền lẻ)
1. **Bước 1:** Người dùng mở ứng dụng và phát hiện số dư tài khoản *"Tiền mặt ví da"* trên app báo 1.250.000 VND, nhưng thực tế trong bóp chỉ còn 1.200.000 VND (do đi chợ trả tiền lẻ không kịp ghi chép).
2. **Bước 2:** Vào chi tiết tài khoản Tiền mặt $\rightarrow$ Bấm nút `[ ⚖️ Điều chỉnh số dư ]`.
3. **Bước 3:** Chọn chiều `GIẢM SỐ DƯ (DECREASE)`, nhập số tiền: `50,000 VND`.
4. **Bước 4:** Nhập lý do: *"Lệch tiền lẻ ăn sáng & gửi xe chưa kịp lưu"*. Nhập mã PIN cá nhân và bấm xác nhận.
5. **Bước 5:** Backend tạo một bản ghi điều chỉnh số dư trong Transaction an toàn, cập nhật số dư ví còn đúng 1.200.000 VND và lưu lại lịch sử đối soát minh bạch.

---
*Tài liệu được chuẩn hóa và đồng bộ trực tiếp với hệ sinh thái FINORA (finora_be & finora_mb).*
