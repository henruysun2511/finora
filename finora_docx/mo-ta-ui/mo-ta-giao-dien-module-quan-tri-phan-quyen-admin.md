# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: QUẢN TRỊ PHÂN QUYỀN VAI TRÒ & NHẬT KÝ HỆ THỐNG (RBAC ADMIN CONSOLE & AUDIT LOGS)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Finora Modern Web Portal / Desktop Admin (Chuyên nghiệp, Kiểm soát quyền lực, Minh bạch dữ liệu)*
*Căn cứ kỹ thuật: Modules `authorization`, `audit-logs` (`finora_be`)*

---

## 1. TỔNG QUAN THIẾT KẾ & VAI TRÒ HỆ THỐNG

Phân hệ **Quản trị Phân quyền (Authorization & Audit Logs)** là giao diện quản trị (Admin Console / Web Portal) dành cho Quản trị viên hệ thống FINORA để:
1. **Quản lý Ma trận Vai trò & Quyền hạn (Role-Based Access Control - RBAC):** Khởi tạo vai trò (`ADMIN`, `FINANCIAL_ADVISOR`, `PREMIUM_USER`, `STANDARD_USER`) và gán các đặc quyền hệ thống (`TRANSACTIONS_CREATE`, `BUDGETS_UPDATE`, `ACCOUNTS_DELETE`...).
2. **Theo dõi Nhật ký Kiểm toán (Audit Logs):** Truy vết các hành vi nhạy cảm của người dùng và hệ thống (thời gian thay đổi số dư, địa chỉ IP đăng nhập, xóa tài khoản, phân quyền).

---

## 2. CHI TIẾT GIAO DIỆN & WIREFRAME ASCII (ASCII WIREFRAME)

### Màn hình Ma trận Phân quyền & Quản lý Vai trò (Roles & Permissions Matrix)

```text
+-----------------------------------------------------------------------------------+
| FINORA ADMIN PORTAL | [🔍 Tìm kiếm quyền...]              [Quản trị viên: Admin]  |
+-----------------------------------------------------------------------------------+
| [Quản lý User] [• Phân quyền RBAC] [Nhật ký Audit Logs] [Cấu hình Mascot]        |
+-----------------------------------------------------------------------------------+
| MA TRẬN VAI TRÒ & QUYỀN HẠN HỆ THỐNG                                [+ Thêm Role] |
|                                                                                   |
| DANH SÁCH VAI TRÒ:                                                                |
| (•) Quản trị viên (ADMIN)      ( ) Người dùng PRO      ( ) Người dùng Miễn phí   |
|                                                                                   |
| PHÂN QUYỀN CHO VAI TRÒ: [ QUẢN TRỊ VIÊN (ADMIN) ]                                 |
|                                                                                   |
| Nhóm nghiệp vụ          Mã quyền hạn (Permission Key)         Trạng thái kích hoạt|
| --------------------------------------------------------------------------------- |
| [📁 Tài khoản & Ví]     ACCOUNTS_CREATE                       [ ☑ Đã cấp ]        |
|                         ACCOUNTS_DELETE                       [ ☑ Đã cấp ]        |
|                         ACCOUNTS_ADJUST_BALANCE               [ ☑ Đã cấp ]        |
|                                                                                   |
| [💳 Giao dịch]          TRANSACTIONS_CREATE                   [ ☑ Đã cấp ]        |
|                         TRANSACTIONS_UPDATE                   [ ☑ Đã cấp ]        |
|                         TRANSACTIONS_DELETE                   [ ☑ Đã cấp ]        |
|                                                                                   |
| [📊 Ngân sách]          BUDGETS_CREATE                        [ ☑ Đã cấp ]        |
|                         BUDGETS_OVERRIDE_LIMIT                [ ☑ Đã cấp ]        |
|                                                                                   |
| [🔒 Quản trị]           ROLES_MANAGE                          [ ☑ Đã cấp ]        |
|                         AUDIT_LOGS_VIEW                       [ ☑ Đã cấp ]        |
|                                                                                   |
|                                                        [ LƯU THAY ĐỔI MA TRẬN ]   |
+-----------------------------------------------------------------------------------+
```

---

## 3. BẢNG ÁNH XẠ BACKEND APIS (`finora_be/authorization`)

| Thao tác Giao diện | Method | Endpoint Backend | Request Payload | Response DTO |
| :--- | :---: | :--- | :--- | :--- |
| Lấy danh sách Vai trò & Quyền | `GET` | `/api/v1/authorization/roles` | - | `RoleResponseDto[]` |
| Tạo vai trò mới | `POST` | `/api/v1/authorization/roles` | `CreateRoleDto` (`name`, `code`, `description`) | `RoleResponseDto` |
| Gán quyền cho vai trò | `POST` | `/api/v1/authorization/roles/:id/permissions` | `AssignPermissionDto` (`permissionIds: string[]`) | `RoleResponseDto` |
| Danh sách toàn bộ quyền hệ thống | `GET` | `/api/v1/authorization/permissions` | - | `PermissionResponseDto[]` |
| Thu hồi quyền khỏi vai trò | `DELETE`| `/api/v1/authorization/roles/:id/permissions/:permId`| - | Status `200 OK` |
