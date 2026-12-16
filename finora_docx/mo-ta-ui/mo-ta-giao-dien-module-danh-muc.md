# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: QUẢN LÝ DANH MỤC TÀI CHÍNH (CATEGORIES MANAGEMENT)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Hiện đại, Đầy màu sắc, Cây phân cấp trực quan)*
*Căn cứ kỹ thuật: Module `categories` (`finora_be`), Flutter App (`finora_mb`), `device-preview/_shared/icons.js`*

---

## 1. TỔNG QUAN THIẾT KẾ & VAI TRÒ HỆ THỐNG

Danh mục tài chính (Categories) là "xương sống phân loại dữ liệu" của Finora. Mọi dòng tiền thu vào hay chi ra đều được gán nhãn danh mục để:
1. Phục vụ lập kế hoạch và giám sát hạn mức **Ngân sách (Budgets)**.
2. Cung cấp dữ liệu trực quan hóa cho biểu đồ tròn **Cơ cấu chi tiêu (Donut Chart)** trên Dashboard.
3. Huấn luyện **Trợ lý AI** nhận diện thói quen tiêu dùng cá nhân.

```
                         DANH MỤC GỐC (Root)
                                  │
         ┌────────────────────────┴────────────────────────┐
         ▼                                                 ▼
   [ CHI TIÊU (Expense) ]                           [ THU NHẬP (Income) ]
         │                                                 │
   ┌─────┴─────────────────────┐                     ┌─────┴─────────────────────┐
   ▼                           ▼                     ▼                           ▼
[ Ăn uống & Ẩm thực ]    [ Nhà cửa & Tiện ích ]    [ Lương & Thưởng ]     [ Đầu tư & Kinh doanh ]
   ├── Nhà hàng & Cơm trưa     ├── Tiền thuê nhà         ├── Lương chính           ├── Cổ tức chứng khoán
   ├── Cà phê & Đồ uống        ├── Điện & Nước           └── Thưởng dự án          └── Lợi nhuận kinh doanh
   └── Đi chợ & Siêu thị       └── Internet & 4G
```

---

## 2. SƠ ĐỒ ĐIỀU HƯỚNG MÀN HÌNH (NAVIGATION FLOW)

```
[Màn hình Cài đặt / Tab Quản trị]
              │
              └──► [Màn hình 1: Danh sách Danh mục phân cấp (Category Tree Screen)]
                         │
                         ├──► [Segmented Switch: "Chi tiêu (EXPENSE)" | "Thu nhập (INCOME)"]
                         │
                         ├──► [Mở rộng / Thu gọn Danh mục con (Expand/Collapse Accordion)]
                         │
                         ├──► [Nút (+) Thêm Danh mục] ──► [Màn hình 2: Tạo / Chỉnh sửa Danh mục (Form)]
                         │                                       │
                         │                                       ├──► [Chọn Icon từ Bộ icon Solarn]
                         │                                       ├──► [Chọn Mã màu Brand Palette]
                         │                                       └──► [Chọn Danh mục cha (Parent Selector)]
                         │
                         └──► [Vuốt / Menu mục]:
                                   ├──► [Chỉnh sửa thông tin]
                                   └──► [Xóa danh mục (Chặn xóa nếu là Danh mục mặc định hệ thống `isDefault`)]
```

---

## 3. CHI TIẾT CÁC MÀN HÌNH & WIREFRAMES GIAO DIỆN (ASCII WIREFRAMES)

### Màn hình 1: Danh sách Danh mục phân cấp (Category Hierarchy Screen)

```text
+-------------------------------------------------------------+
| [<]                    Quản lý danh mục              [+ Thêm]|
+-------------------------------------------------------------+
|                                                             |
|           [ (•) CHI TIÊU (EXPENSE) ]    [ ( ) THU NHẬP ]    |
|                                                             |
| [🔍 Tìm kiếm tên danh mục...                              ] |
|                                                             |
| CÁC DANH MỤC CHI TIÊU HIỆN CÓ:                              |
|                                                             |
| ▾ [ 🍜 ] Ăn uống & Ẩm thực (3 danh mục con)      [ ⚙ ]      |
|   |  Màu: #FF5733 • Hệ thống                                |
|   +-------------------------------------------------------+ |
|   |   ├─ [ 🍚 ] Cơm trưa & Nhà hàng                       | |
|   |   ├─ [ ☕ ] Cà phê & Trà sữa                          | |
|   |   └─ [ 🛒 ] Đi chợ & Siêu thị                         | |
|   +-------------------------------------------------------+ |
|                                                             |
| ▾ [ 🚗 ] Di chuyển & Đi lại (2 danh mục con)      [ ⚙ ]      |
|   |  Màu: #3B82F6 • Hệ thống                                |
|   +-------------------------------------------------------+ |
|   |   ├─ [ ⛽ ] Xăng xe & Nạp điện                        | |
|   |   └─ [ 🚕 ] Taxi / Xe công nghệ (Grab, Be)            | |
|   +-------------------------------------------------------+ |
|                                                             |
| ▸ [ 🏠 ] Nhà cửa & Sinh hoạt (4 con)              [ ⚙ ]      |
| ▸ [ 🛍️ ] Mua sắm & Giải trí (2 con)              [ ⚙ ]      |
| ▸ [ 💊 ] Y tế & Sức khỏe (1 con)                  [ ⚙ ]      |
|                                                             |
| + - - - - - - - - - - - - - - - - - - - - - - - - - - - - + |
| | [ + ] Thêm Danh mục Mới cho nhóm Chi tiêu               | |
| + - - - - - - - - - - - - - - - - - - - - - - - - - - - - + |
+-------------------------------------------------------------+
```

---

### Màn hình 2: Thêm / Sửa Danh mục (Create/Edit Category Modal)

```text
+-------------------------------------------------------------+
| [x Hủy]                 Tạo danh mục mới            [Lưu ✓] |
+-------------------------------------------------------------+
| Loại danh mục (*):                                          |
| [ (•) Chi tiêu (EXPENSE) ]      [ ( ) Thu nhập (INCOME) ]   |
|                                                             |
| Tên danh mục (* Bắt buộc):                                  |
| [ Cà phê & Đồ uống                                       ]  |
|                                                             |
| Danh mục cấp cha (Tùy chọn):                                |
| [ 🍜 Ăn uống & Ẩm thực                                  ▼ ] |
| (Nếu để trống, danh mục này sẽ là Danh mục Gốc độc lập)     |
|                                                             |
| Biểu tượng nhận diện (Icon):                                |
| +-------+ +-------+ +-------+ +-------+ +-------+ +-------+ |
| |  [☕]  | |  [🍜]  | |  [🍕]  | |  [🍔]  | |  [🍹]  | | [...] | |
| +-------+ +-------+ +-------+ +-------+ +-------+ +-------+ |
|                                                             |
| Màu sắc hiển thị (Color Palette):                           |
| (•) #FF5733 (Cam đào)       ( ) #3B82F6 (Xanh dương)        |
| ( ) #10B981 (Xanh lục)      ( ) #8B5CF6 (Tím lavender)      |
| ( ) #EC4899 (Hồng pastel)   ( ) #F59E0B (Vàng hổ phách)     |
|                                                             |
| XEM TRƯỚC HIỂN THỊ (PREVIEW):                               |
| +---------------------------------------------------------+ |
| | [☕ Cà phê & Đồ uống] • Thuộc nhóm: Ăn uống             | |
| +---------------------------------------------------------+ |
|                                                             |
|                     [ TẠO DANH MỤC ]                        |
+-------------------------------------------------------------+
```

---

## 4. QUY CHUẨN KỸ THUẬT & MAPPING BACKEND APIS (`finora_be/categories`)

| Tác vụ trên Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Lấy cây danh mục phân cấp | `GET` | `/categories` | `CategoryQueryDto` (`type`, `tree=true`) | `CategoryResponseDto[]` (Kèm mảng `children[]`) |
| Tạo danh mục mới | `POST` | `/categories` | `CreateCategoryDto` (`name`, `type`, `icon`, `color`, `parentId`) | `CategoryResponseDto` (201 Created) |
| Cập nhật danh mục | `PATCH` | `/categories/:id` | `UpdateCategoryDto` (`name`, `icon`, `color`, `parentId`) | `CategoryResponseDto` |
| Xóa danh mục tùy chỉnh | `DELETE`| `/categories/:id` | `id` (UUID) | Status `204 No Content` |

> [!IMPORTANT]
> **Ràng buộc an toàn dữ liệu danh mục:**
> 1. Các danh mục có cờ `isDefault: true` là danh mục hệ thống tạo sẵn, giao diện khóa nút xóa và chỉ cho phép tùy biến icon/màu sắc.
> 2. Khi xóa danh mục cha có chứa danh mục con hoặc giao dịch phát sinh, hệ thống hiển thị hộp thoại cảnh báo: Chuyển toàn bộ giao dịch sang một danh mục khác trước khi hoàn tất xóa.
