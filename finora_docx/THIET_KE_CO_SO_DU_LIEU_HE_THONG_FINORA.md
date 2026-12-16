# TÀI LIỆU THIẾT KẾ CƠ SỞ DỮ LIỆU TỔNG THỂ HỆ THỐNG FINORA

Tài liệu này đặc tả chi tiết kiến trúc và thiết kế Cơ sở dữ liệu (Database Schema) của nền tảng quản lý tài chính cá nhân & hội nhóm **FINORA**, được trích xuất và đồng bộ hóa trực tiếp từ tầng thực thể Backend TypeORM (`finora_be/src/**/*.entity.ts`).

---

## PHẦN 1. LƯỢC ĐỒ CƠ SỞ DỮ LIỆU TỔNG THỂ (ENTITY RELATIONSHIP DIAGRAM)

Dưới đây là lược đồ quan hệ thực thể (ERD) mô tả mối liên kết logic giữa 31 bảng trong hệ thống FINORA:

```mermaid
erDiagram
    %% ==========================================
    %% 1. NHÓM NGƯỜI DÙNG, BẢO MẬT & PHÂN QUYỀN
    %% ==========================================
    users ||--|| user_settings : "cấu hình 1-1"
    users ||--o{ tokens : "sở hữu phiên đăng nhập"
    users ||--o{ user_roles : "được gán"
    roles ||--o{ user_roles : "áp dụng cho"
    roles ||--o{ role_permissions : "chứa các quyền"
    permissions ||--o{ role_permissions : "gán cho vai trò"

    %% ==========================================
    %% 2. NHÓM VÍ & TÀI KHOẢN NGUỒN TIỀN
    %% ==========================================
    users ||--o{ wallets : "chủ sở hữu (owner)"
    users ||--o{ wallet_members : "tham gia thành viên"
    wallets ||--o{ wallet_members : "danh sách thành viên"
    wallets ||--o{ accounts : "chứa các tài khoản"
    users ||--o{ accounts : "tạo bởi (created_by)"
    accounts ||--o{ account_balance_adjustments : "lịch sử kiểm kê"
    users ||--o{ account_balance_adjustments : "thực hiện bởi"

    %% ==========================================
    %% 3. NHÓM THU CHI, DANH MỤC & CHUYỂN TIỀN
    %% ==========================================
    wallets ||--o{ categories : "danh mục riêng của ví"
    categories ||--o{ categories : "danh mục cha - con"
    accounts ||--o{ transactions : "phát sinh giao dịch"
    categories ||--o{ transactions : "phân loại"
    users ||--o{ transactions : "người tạo"
    accounts ||--o{ receipts : "hóa đơn liên kết"
    receipts ||--o{ transactions : "đính kèm"
    accounts ||--o{ transfers : "tài khoản nguồn (from)"
    accounts ||--o{ transfers : "tài khoản đích (to)"
    accounts ||--o{ transfers : "tài khoản trừ phí (fee)"
    users ||--o{ transfers : "người chuyển tiền"
    wallets ||--o{ recurring_transactions : "thiết lập định kỳ"
    accounts ||--o{ recurring_transactions : "trích tiền định kỳ"
    categories ||--o{ recurring_transactions : "phân loại định kỳ"
    users ||--o{ recurring_transactions : "người lên lịch"

    %% ==========================================
    %% 4. NHÓM KẾ HOẠCH NGÂN SÁCH
    %% ==========================================
    wallets ||--o{ budgets : "quản lý ngân sách"
    categories ||--o{ budgets : "giới hạn danh mục"
    users ||--o{ budgets : "người lập kế hoạch"
    budgets ||--o{ budget_periods : "chu kỳ thực thi"

    %% ==========================================
    %% 5. NHÓM SỔ NỢ & CHO VAY
    %% ==========================================
    wallets ||--o{ loans : "quản lý khoản vay"
    accounts ||--o{ loans : "tài khoản liên kết nợ"
    users ||--o{ loans : "người ghi nhận"
    users ||--o{ loans : "đối tác nợ (thành viên app)"
    loans ||--o{ loan_payments : "đợt trả/thu nợ"
    accounts ||--o{ loan_payments : "tài khoản thanh toán"
    users ||--o{ loan_payments : "người thanh toán"

    %% ==========================================
    %% 6. NHÓM CHIA SẺ CHI PHÍ (SPLIT EXPENSE)
    %% ==========================================
    wallets ||--o{ expense_splits : "quản lý phiên chia tiền"
    transactions ||--o| expense_splits : "tách từ giao dịch"
    users ||--o{ expense_splits : "người khởi tạo chia tiền"
    expense_splits ||--o{ split_participants : "danh sách người chia"
    users ||--o{ split_participants : "thành viên tham gia"

    %% ==========================================
    %% 7. NHÓM MẠNG XÃ HỘI, BẠN BÈ & TIN NHẮN
    %% ==========================================
    users ||--o{ friendships : "gửi lời mời kết bạn"
    users ||--o{ friendships : "nhận lời mời kết bạn"
    users ||--o{ direct_messages : "người gửi chat"
    users ||--o{ direct_messages : "người nhận chat"
    transactions ||--o{ direct_messages : "chia sẻ thẻ giao dịch"
    direct_messages ||--o{ message_reactions : "thả biểu cảm tin nhắn"
    users ||--o{ message_reactions : "người thả tim chat"
    transactions ||--o{ post_reactions : "thả biểu cảm bài Feed"
    users ||--o{ post_reactions : "người tương tác Feed"

    %% ==========================================
    %% 8. NHÓM TRỢ LÝ AI & LINH VẬT TÀI CHÍNH
    %% ==========================================
    users ||--o{ chat_messages : "hội thoại người dùng"
    wallets ||--o{ chat_messages : "ngữ cảnh ví AI"
    chat_messages ||--o{ transactions : "sinh giao dịch từ AI"
    users ||--o{ pending_actions : "người duyệt hành động"
    wallets ||--o{ pending_actions : "ví thực thi"
    chat_messages ||--o{ pending_actions : "đề xuất từ tin nhắn"
    pending_actions ||--o{ transactions : "tạo giao dịch sau khi xác nhận"

    %% ==========================================
    %% 9. THÔNG BÁO & NHẬT KÝ HỆ THỐNG
    %% ==========================================
    users ||--o{ notifications : "nhận thông báo"
    users ||--o{ audit_logs : "người thực hiện thao tác"
    wallets ||--o{ audit_logs : "ngữ cảnh ví kiểm toán"

    %% ==========================================
    %% CÁC THỰC THỂ CHI TIẾT
    %% ==========================================
    users {
        uuid id PK
        varchar username
        varchar email
        varchar password
        varchar google_id
        enum auth_provider
        varchar full_name
        varchar phone
        varchar avatar
        enum status
        boolean is_active
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    user_settings {
        uuid id PK
        uuid user_id FK
        enum language
        varchar default_currency
        enum theme
        boolean notification_enabled
        decimal budget_alert_threshold
        boolean mascot_enabled
        int current_mascot_tier
        enum mascot_tone
        enum mascot_sensitivity
        enum ai_provider
        varchar ai_model
        boolean require_pin_for_transactions
        boolean default_amount_hidden
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    wallets {
        uuid id PK
        uuid owner_id FK
        varchar name
        varchar icon
        text description
        varchar default_currency
        boolean is_shared
        boolean is_active
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    accounts {
        uuid id PK
        uuid wallet_id FK
        varchar name
        enum type
        varchar currency
        varchar icon
        varchar color
        varchar account_number_last4
        decimal current_balance
        decimal initial_balance
        boolean is_archived
        timestamp archived_at
        uuid created_by FK
        varchar idempotency_key
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    transactions {
        uuid id PK
        uuid account_id FK
        uuid created_by FK
        uuid category_id FK
        uuid receipt_id FK
        uuid chat_message_id FK
        uuid recurring_transaction_id FK
        enum type
        decimal amount
        varchar currency
        varchar title
        text description
        enum source
        enum status
        enum visibility
        boolean amount_hidden
        boolean is_recurring
        timestamp transaction_date
        boolean exclude_from_report
        varchar location_name
        decimal latitude
        decimal longitude
        varchar photo_url
        enum photo_type
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    categories {
        uuid id PK
        uuid wallet_id FK
        varchar name
        enum type
        varchar icon
        varchar color
        uuid parent_id FK
        boolean is_system
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    transfers {
        uuid id PK
        uuid from_account_id FK
        uuid to_account_id FK
        uuid created_by FK
        uuid fee_account_id FK
        decimal from_amount
        varchar from_currency
        decimal to_amount
        varchar to_currency
        decimal fee_amount
        decimal exchange_rate
        text note
        timestamp transfer_date
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    budgets {
        uuid id PK
        uuid wallet_id FK
        uuid category_id FK
        uuid created_by FK
        varchar name
        decimal amount
        varchar currency
        enum period
        date start_date
        date end_date
        boolean is_active
        decimal alert_threshold
        boolean is_rollover
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    loans {
        uuid id PK
        uuid wallet_id FK
        uuid account_id FK
        uuid created_by FK
        uuid counterparty_user_id FK
        varchar counterparty_name
        enum type
        decimal initial_amount
        decimal remaining_amount
        varchar currency
        decimal interest_rate
        enum interest_period
        date due_date
        date start_date
        enum status
        text note
        boolean affects_balance
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    expense_splits {
        uuid id PK
        uuid wallet_id FK
        uuid transaction_id FK
        uuid created_by FK
        varchar title
        decimal total_amount
        varchar currency
        enum split_type
        enum status
        text note
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    chat_messages {
        uuid id PK
        uuid user_id FK
        uuid wallet_id FK
        enum role
        enum message_type
        text text_content
        varchar intent
        varchar mascot
        jsonb payload_json
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    pending_actions {
        uuid id PK
        uuid user_id FK
        uuid wallet_id FK
        varchar tool_name
        jsonb tool_input
        jsonb preview_payload
        uuid chat_message_id FK
        uuid transaction_id FK
        enum status
        timestamp expires_at
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }

    asset_tiers {
        uuid id PK
        int tier_level
        varchar name
        decimal min_asset
        decimal max_asset
        text description
        varchar icon
        text html_content
        boolean is_active
        timestamp created_at
        timestamp updated_at
        timestamp deleted_at
    }
```

---

## PHẦN 2. MÔ TẢ DANH SÁCH BẢNG VÀ ENUM HỆ THỐNG

Dưới đây là đặc tả chi tiết 31 bảng cơ sở dữ liệu cùng các Enum định nghĩa trực thuộc từng bảng theo đúng quy chuẩn phân tích thực thể.

---

### 1. Bảng User (`users`)
- Mục đích: lưu trữ thông tin tài khoản người dùng hệ thống

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh người dùng. |
| username | String (100) | Không | Tên người dùng duy nhất phục vụ định danh và tìm kiếm bạn bè. |
| email | String (150) | Có | Địa chỉ email đăng nhập duy nhất. |
| password | String (255) | Không | Mật khẩu tài khoản đã mã hóa (null nếu đăng nhập qua Google). |
| google_id | String (100) | Không | Mã định danh người dùng từ Google OAuth. |
| auth_provider | Enum (`AuthProvider`) | Có | Phương thức xác thực người dùng (mặc định: `LOCAL`). |
| full_name | String (150) | Có | Họ và tên người dùng. |
| phone | String (30) | Không | Số điện thoại liên lạc. |
| avatar | String (500) | Không | Đường dẫn URL ảnh đại diện trên Cloudinary. |
| status | Enum (`UserStatus`) | Có | Trạng thái hoạt động tài khoản (mặc định: `ACTIVE`). |
| is_active | Boolean | Có | Cờ kích hoạt tài khoản (mặc định: `true`). |
| created_at | DateTime | Có | Thời gian tạo tài khoản. |
| updated_at | DateTime | Có | Thời gian cập nhật thông tin gần nhất. |
| deleted_at | DateTime | Không | Thời gian xóa mềm tài khoản (null nếu chưa xóa). |

#### Enum: `AuthProvider`
- Mục đích: Xác định nhà cung cấp định danh xác thực đăng nhập của người dùng.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `LOCAL` | Đăng nhập tài khoản bằng Email và Mật khẩu truyền thống. |
| `GOOGLE` | Đăng nhập liên kết thông qua Google OAuth. |

#### Enum: `UserStatus`
- Mục đích: Quản lý trạng thái hoạt động và hiệu lực của tài khoản trên hệ thống.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `ACTIVE` | Tài khoản đang hoạt động bình thường. |
| `INACTIVE` | Tài khoản tạm ngưng hoạt động hoặc chưa kích hoạt. |
| `BLOCKED` | Tài khoản bị khóa quyền truy cập do vi phạm chính sách hoặc lệnh quản trị. |

---

### 2. Bảng User Setting (`user_settings`)
- Mục đích: lưu trữ tùy chọn cá nhân hóa, cấu hình giao diện, linh vật và mô hình AI của người dùng

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh bản ghi cấu hình. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng (`users.id`), quan hệ 1-1 duy nhất. |
| language | Enum (`Language`) | Có | Ngôn ngữ giao diện ứng dụng (mặc định: `vi`). |
| default_currency | String (3) | Có | Đơn vị tiền tệ chính hiển thị toàn hệ thống (mặc định: `VND`). |
| theme | Enum (`ThemeMode`) | Có | Chế độ hiển thị giao diện Sáng / Tối (mặc định: `SYSTEM`). |
| notification_enabled | Boolean | Có | Bật hoặc tắt nhận thông báo từ ứng dụng (mặc định: `true`). |
| budget_alert_threshold | Decimal (5,2) | Có | Ngưỡng chi tiêu cảnh báo vượt ngân sách (%) (mặc định: `80.00`). |
| mascot_enabled | Boolean | Có | Bật hoặc tắt linh vật tài chính trên giao diện (mặc định: `true`). |
| current_mascot_tier | Integer | Có | Cấp bậc linh vật hiện tại đạt được (từ 1 đến 7, mặc định: `1`). |
| mascot_tone | Enum (`MascotTone`) | Có | Phong cách giọng điệu phản hồi của linh vật AI (mặc định: `BALANCED`). |
| mascot_sensitivity | Enum (`MascotSensitivity`) | Có | Tần suất chủ động đưa lời khuyên của linh vật (mặc định: `ANOMALIES_ONLY`). |
| ai_provider | Enum (`AiProvider`) | Có | Nhà cung cấp dịch vụ mô hình AI (mặc định: `GEMINI`). |
| ai_model | String (100) | Có | Tên mã mô hình AI được kích hoạt (mặc định: `gemini-1.5-flash`). |
| require_pin_for_transactions | Boolean | Có | Yêu cầu xác nhận mã PIN khi tạo giao dịch (mặc định: `false`). |
| default_amount_hidden | Boolean | Có | Ẩn số tiền theo mặc định trên màn hình chính (mặc định: `false`). |
| created_at | DateTime | Có | Thời gian tạo cấu hình. |
| updated_at | DateTime | Có | Thời gian cập nhật cấu hình gần nhất. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

#### Enum: `Language`
- Mục đích: Ngôn ngữ hiển thị bản địa hóa trong ứng dụng.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `vi` | Tiếng Việt. |
| `en` | Tiếng Anh (English). |

#### Enum: `ThemeMode`
- Mục đích: Chế độ giao diện hiển thị Dark / Light mode.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `LIGHT` | Giao diện nền sáng. |
| `DARK` | Giao diện nền tối. |
| `SYSTEM` | Tự động thích ứng theo cài đặt giao diện của hệ điều hành máy. |

#### Enum: `MascotTone`
- Mục đích: Phong cách tính cách và tông giọng phản hồi của linh vật AI.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `GENTLE` | Nhẹ nhàng, ấm áp, thấu cảm và động viên người dùng. |
| `BALANCED` | Cân bằng, trung lập, phân tích logic số liệu tài chính rõ ràng. |
| `ROAST` | Hài hước, cà khịa nhẹ nhàng, thẳng thắn cảnh tỉnh người dùng khi tiêu hoang. |

#### Enum: `MascotSensitivity`
- Mục đích: Tần suất và mức độ chủ động đưa ra phản hồi / lời khuyên của linh vật.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `ALL` | Chủ động phản hồi sau mỗi giao dịch phát sinh hoặc khi mở app. |
| `ANOMALIES_ONLY` | Chỉ phản hồi / cảnh báo khi chi tiêu bất thường hoặc chạm trần ngân sách / nợ. |
| `SILENT` | Chế độ tĩnh lặng: Chỉ hiển thị hình ảnh linh vật, không tự động bật popup lời khuyên. |

#### Enum: `AiProvider`
- Mục đích: Nhà cung cấp nền tảng trí tuệ nhân tạo.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `GEMINI` | Nền tảng Google Gemini AI. |
| `OPENAI` | Nền tảng OpenAI. |

---

### 3. Bảng Token (`tokens`)
- Mục đích: lưu trữ và quản trị vòng đời các mã xác thực refresh token và token đặt lại mật khẩu

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh phiên token. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng sở hữu (`users.id`). |
| token | String (Text) | Có | Chuỗi token bảo mật đã được băm. |
| type | Enum (`TokenType`) | Có | Loại token xác thực. |
| expires_at | DateTime | Có | Thời điểm token hết hạn hiệu lực. |
| is_revoked | Boolean | Có | Đánh dấu token đã bị vô hiệu hóa / thu hồi (mặc định: `false`). |
| user_agent | String (Text) | Không | Thông tin thiết bị và trình duyệt gửi yêu cầu. |
| ip_address | String (50) | Không | Địa chỉ IP của thiết bị khi tạo phiên. |
| created_at | DateTime | Có | Thời gian cấp phát token. |
| updated_at | DateTime | Có | Thời gian cập nhật trạng thái token. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

#### Enum: `TokenType`
- Mục đích: Phân loại mục đích sử dụng của mã Token bảo mật.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `REFRESH_TOKEN` | Token làm mới phiên đăng nhập (Refresh Token). |
| `RESET_PASSWORD` | Token xác thực yêu cầu đặt lại mật khẩu người dùng. |

---

### 4. Bảng Role (`roles`)
- Mục đích: lưu trữ danh sách các vai trò quyền hạn trong hệ thống phân quyền RBAC

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh vai trò. |
| name | String (50) | Có | Tên vai trò duy nhất (ví dụ: `SUPER_ADMIN`, `ADMIN`, `USER`). |
| description | String (Text) | Không | Mô tả chi tiết phạm vi quyền hạn của vai trò. |
| is_sys_admin | Boolean | Có | Cờ xác định vai trò quản trị hệ thống tối cao (mặc định: `false`). |
| created_at | DateTime | Có | Thời gian tạo vai trò. |
| updated_at | DateTime | Có | Thời gian cập nhật vai trò. |
| deleted_at | DateTime | Không | Thời gian xóa mềm vai trò. |

---

### 5. Bảng Permission (`permissions`)
- Mục đích: lưu trữ danh mục quyền hạn chi tiết gắn liền với từng phân hệ và hành động

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh quyền hạn. |
| slug | String (100) | Có | Mã định danh quyền duy nhất (ví dụ: `transactions.create`). |
| name | String (150) | Có | Tên hiển thị quyền hạn (ví dụ: `Tạo giao dịch`). |
| module | String (100) | Không | Tên phân hệ chức năng (ví dụ: `TRANSACTIONS`, `WALLETS`). |
| action | String (100) | Không | Hành động thao tác (ví dụ: `CREATE`, `READ`, `UPDATE`, `DELETE`). |
| description | String (Text) | Không | Diễn giải chi tiết chức năng quyền hạn mang lại. |
| created_at | DateTime | Có | Thời gian tạo quyền hạn. |
| updated_at | DateTime | Có | Thời gian cập nhật quyền hạn. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

### 6. Bảng Role Permission (`role_permissions`)
- Mục đích: lưu trữ liên kết phân bổ nhiều quyền hạn cho từng vai trò tương ứng (bảng trung gian N-N)

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh bản ghi liên kết. |
| role_id | UUID | Có | Khóa ngoại tham chiếu vai trò (`roles.id`). |
| permission_id | UUID | Có | Khóa ngoại tham chiếu quyền hạn (`permissions.id`). |
| created_at | DateTime | Có | Thời gian gán quyền cho vai trò. |
| updated_at | DateTime | Có | Thời gian cập nhật. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

### 7. Bảng User Role (`user_roles`)
- Mục đích: lưu trữ việc gán vai trò quyền hạn cho từng người dùng hệ thống (bảng trung gian N-N)

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh bản ghi gán vai trò. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng (`users.id`). |
| role_id | UUID | Có | Khóa ngoại tham chiếu vai trò (`roles.id`). |
| created_at | DateTime | Có | Thời gian gán vai trò cho người dùng. |
| updated_at | DateTime | Có | Thời gian cập nhật. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

### 8. Bảng Wallet (`wallets`)
- Mục đích: lưu trữ thông tin ví tài chính / sổ thu chi cá nhân hoặc dùng chung

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh ví tài chính. |
| owner_id | UUID | Có | Khóa ngoại tham chiếu người dùng tạo ví (`users.id`). |
| name | String (100) | Có | Tên ví (ví dụ: `Ví cá nhân`, `Quỹ gia đình`, `Chi tiêu nhóm`). |
| icon | String (255) | Không | Icon biểu tượng của ví. |
| description | String (Text) | Không | Mô tả mục đích quản lý tài chính của ví. |
| default_currency | String (3) | Có | Mã tiền tệ mặc định của ví (mặc định: `VND`). |
| is_shared | Boolean | Có | Cờ phân biệt ví dùng chung nhiều người hay cá nhân (mặc định: `false`). |
| is_active | Boolean | Có | Trạng thái hoạt động của ví (mặc định: `true`). |
| created_at | DateTime | Có | Thời gian tạo ví. |
| updated_at | DateTime | Có | Thời gian cập nhật ví gần nhất. |
| deleted_at | DateTime | Không | Thời gian xóa mềm ví. |

---

### 9. Bảng Wallet Member (`wallet_members`)
- Mục đích: lưu trữ danh sách thành viên tham gia trong ví dùng chung kèm vai trò và trạng thái

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh thành viên ví. |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví (`wallets.id`). |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng (`users.id`). |
| role | Enum (`WalletMemberRole`) | Có | Vai trò quyền hạn trong ví (mặc định: `viewer`). |
| status | Enum (`WalletMemberStatus`) | Có | Trạng thái tiếp nhận lời mời tham gia ví (mặc định: `pending`). |
| joined_at | DateTime | Không | Thời điểm người dùng chấp nhận tham gia ví. |
| created_at | DateTime | Có | Thời gian gửi lời mời thành viên. |
| updated_at | DateTime | Có | Thời gian cập nhật trạng thái thành viên. |
| deleted_at | DateTime | Không | Thời gian xóa mềm thành viên khỏi ví. |

#### Enum: `WalletMemberRole`
- Mục đích: Phân cấp quyền quản trị và thao tác dữ liệu của thành viên trong ví dùng chung.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `owner` | Chủ sở hữu ví: Toàn quyền quản trị, thêm/xóa thành viên và xóa ví. |
| `editor` | Thành viên chỉnh sửa: Được quyền ghi chép thu chi, tạo tài khoản và sửa giao dịch. |
| `viewer` | Thành viên xem: Chỉ có quyền xem số dư và xem danh sách giao dịch. |

#### Enum: `WalletMemberStatus`
- Mục đích: Quản lý trạng thái lời mời tham gia ví dùng chung.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `pending` | Đang chờ người dùng phản hồi lời mời tham gia ví. |
| `accepted` | Đã đồng ý tham gia và chính thức trở thành thành viên ví. |
| `rejected` | Đã từ chối lời mời tham gia ví. |

---

### 10. Bảng Account (`accounts`)
- Mục đích: lưu trữ thông tin các tài khoản nguồn tiền cụ thể trong ví (tiền mặt, thẻ ngân hàng, ví điện tử)

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh tài khoản nguồn tiền. |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví chứa tài khoản (`wallets.id`). |
| name | String (150) | Có | Tên tài khoản (ví dụ: `Tiền mặt ví`, `Techcombank`, `MoMo`). |
| type | Enum (`AccountType`) | Có | Phân loại loại hình tài khoản nguồn tiền. |
| currency | String (3) | Có | Mã đơn vị tiền tệ của tài khoản (mặc định: `VND`). |
| icon | String (255) | Không | Đường dẫn icon biểu tượng nhận diện tài khoản. |
| color | String (10) | Không | Mã màu hiển thị hex cho tài khoản. |
| account_number_last4 | String (4) | Không | 4 số cuối số tài khoản ngân hàng hoặc thẻ tín dụng. |
| current_balance | Decimal (19,2) | Có | Số dư khả dụng thực tế hiện tại (mặc định: `0.00`). |
| initial_balance | Decimal (19,2) | Có | Số dư ban đầu tại thời điểm mở tài khoản (mặc định: `0.00`). |
| is_archived | Boolean | Có | Đánh dấu tài khoản đã ngừng sử dụng / đóng băng (mặc định: `false`). |
| archived_at | DateTime | Không | Thời điểm thực hiện đóng băng tài khoản. |
| created_by | UUID | Không | Khóa ngoại tham chiếu người dùng tạo tài khoản (`users.id`). |
| idempotency_key | String (100) | Không | Khóa chống gửi yêu cầu tạo tài khoản trùng lặp. |
| created_at | DateTime | Có | Thời gian tạo tài khoản. |
| updated_at | DateTime | Có | Thời gian cập nhật số dư / thông tin gần nhất. |
| deleted_at | DateTime | Không | Thời gian xóa mềm tài khoản. |

#### Enum: `AccountType`
- Mục đích: Phân loại bản chất tài chính của tài khoản nguồn tiền.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `cash` | Tiền mặt vật lý. |
| `bank` | Tài khoản ngân hàng thương mại. |
| `ewallet` | Ví điện tử (MoMo, ZaloPay, Viettel Money...). |
| `credit` | Thẻ tín dụng ghi nợ chi tiêu trước trả sau. |

---

### 11. Bảng Account Balance Adjustment (`account_balance_adjustments`)
- Mục đích: lưu vết lịch sử các lần kiểm kê và điều chỉnh số dư tài khoản thủ công

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh bản ghi điều chỉnh số dư. |
| account_id | UUID | Có | Khóa ngoại tham chiếu tài khoản được điều chỉnh (`accounts.id`). |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng thực hiện (`users.id`). |
| direction | Enum (`BalanceDirection`) | Có | Chiều điều chỉnh số dư (Tăng hoặc Giảm). |
| amount | Decimal (19,2) | Có | Số tiền chênh lệch cần bù trừ. |
| balance_before | Decimal (19,2) | Có | Số dư tài khoản trước thời điểm điều chỉnh. |
| balance_after | Decimal (19,2) | Có | Số dư tài khoản sau khi áp dụng điều chỉnh. |
| reason | String (255) | Có | Lý do điều chỉnh (kết quả kiểm kê ví, sai số...). |
| idempotency_key | String (100) | Có | Khóa chống trùng lặp giao dịch điều chỉnh. |
| created_at | DateTime | Có | Thời điểm ghi nhận thao tác điều chỉnh. |
| updated_at | DateTime | Có | Thời điểm cập nhật thông tin. |
| deleted_at | DateTime | Không | Thời gian xóa mềm bản ghi. |

#### Enum: `BalanceDirection`
- Mục đích: Chiều hướng thay đổi của số dư tài khoản trong thao tác kiểm kê.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `INCREASE` | Điều chỉnh tăng số dư khả dụng của tài khoản. |
| `DECREASE` | Điều chỉnh giảm số dư khả dụng của tài khoản. |

---

### 12. Bảng Category (`categories`)
- Mục đích: lưu trữ danh mục phân loại chi tiêu và thu nhập tài chính của ví và hệ thống

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh danh mục. |
| wallet_id | UUID | Không | Khóa ngoại tham chiếu ví sở hữu (`wallets.id`, null nếu là danh mục hệ thống). |
| name | String (100) | Có | Tên danh mục thu/chi (ví dụ: `Ăn uống`, `Tiền lương`, `Mua sắm`). |
| type | Enum (`CategoryType`) | Có | Phân loại loại hình giao dịch áp dụng cho danh mục. |
| icon | String (255) | Không | Icon hình ảnh hiển thị danh mục. |
| color | String (10) | Không | Mã màu hiển thị danh mục hex. |
| parent_id | UUID | Không | Khóa ngoại đệ quy tham chiếu danh mục cha (`categories.id`). |
| is_system | Boolean | Có | Đánh dấu danh mục dựng sẵn mặc định của hệ thống (mặc định: `false`). |
| created_at | DateTime | Có | Thời gian tạo danh mục. |
| updated_at | DateTime | Có | Thời gian cập nhật danh mục. |
| deleted_at | DateTime | Không | Thời gian xóa mềm danh mục. |

#### Enum: `CategoryType`
- Mục đích: Xác định loại giao dịch mà danh mục này hỗ trợ gán vào.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `EXPENSE` | Danh mục dành riêng cho các khoản Chi tiêu. |
| `INCOME` | Danh mục dành riêng cho các khoản Thu nhập. |
| `BOTH` | Danh mục linh hoạt, áp dụng được cho cả Chi tiêu và Thu nhập. |

---

### 13. Bảng Transaction (`transactions`)
- Mục đích: lưu trữ các bản ghi giao dịch thu chi tài chính do người dùng tạo lập hoặc do AI sinh ra

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh giao dịch. |
| account_id | UUID | Có | Khóa ngoại tham chiếu tài khoản nguồn tiền phát sinh (`accounts.id`). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người dùng tạo giao dịch (`users.id`). |
| category_id | UUID | Có | Khóa ngoại tham chiếu danh mục phân loại (`categories.id`). |
| receipt_id | UUID | Không | Khóa ngoại tham chiếu hóa đơn đính kèm nếu có (`receipts.id`). |
| chat_message_id | UUID | Không | Khóa ngoại tham chiếu tin nhắn AI tạo giao dịch này (`chat_messages.id`). |
| recurring_transaction_id | UUID | Không | Khóa ngoại tham chiếu mẫu định kỳ gốc nếu tự động sinh (`recurring_transactions.id`). |
| type | Enum (`TransactionType`) | Có | Loại giao dịch: Chi tiêu (`EXPENSE`) hoặc Thu nhập (`INCOME`). |
| amount | Decimal (19,2) | Có | Số tiền của giao dịch. |
| currency | String (10) | Có | Mã tiền tệ của giao dịch (mặc định: `VND`). |
| title | String (200) | Có | Tiêu đề tóm tắt ngắn gọn của giao dịch. |
| description | String (Text) | Không | Ghi chú diễn giải chi tiết giao dịch. |
| source | Enum (`TransactionSource`) | Có | Kênh/nguồn nhập liệu tạo nên giao dịch (mặc định: `MANUAL`). |
| status | Enum (`TransactionStatus`) | Có | Trạng thái xác nhận giao dịch (mặc định: `CONFIRMED`). |
| visibility | Enum (`TransactionVisibility`) | Có | Phạm vi hiển thị bài đăng giao dịch trên mạng xã hội (mặc định: `PRIVATE`). |
| amount_hidden | Boolean | Có | Ẩn số tiền giao dịch trên bài đăng bảng tin bạn bè (mặc định: `false`). |
| is_recurring | Boolean | Có | Đánh dấu giao dịch có phát sinh từ chu kỳ định kỳ (mặc định: `false`). |
| transaction_date | DateTime | Có | Thời điểm diễn ra giao dịch trên thực tế. |
| exclude_from_report | Boolean | Có | Loại trừ giao dịch này khỏi các biểu đồ báo cáo tổng hợp (mặc định: `false`). |
| location_name | String (255) | Không | Tên địa điểm nơi diễn ra giao dịch. |
| latitude | Decimal (10,8) | Không | Tọa độ vĩ độ GPS của địa điểm giao dịch. |
| longitude | Decimal (11,8) | Không | Tọa độ kinh độ GPS của địa điểm giao dịch. |
| photo_url | String (500) | Không | Đường dẫn ảnh chụp đính kèm giao dịch. |
| photo_type | Enum (`PhotoType`) | Không | Phân loại ảnh chụp: Hóa đơn hoặc Khoảnh khắc đời sống. |
| created_at | DateTime | Có | Thời gian tạo bản ghi giao dịch. |
| updated_at | DateTime | Có | Thời gian cập nhật giao dịch gần nhất. |
| deleted_at | DateTime | Không | Thời gian xóa mềm giao dịch. |

#### Enum: `TransactionType`
- Mục đích: Phân loại bản chất dòng tiền của giao dịch.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `EXPENSE` | Khoản chi tiêu (tiền ra khỏi tài khoản). |
| `INCOME` | Khoản thu nhập (tiền vào tài khoản). |

#### Enum: `TransactionSource`
- Mục đích: Nguồn gốc kênh tiếp nhận dữ liệu tạo nên bản ghi giao dịch.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `MANUAL` | Nhập tay thủ công qua form giao diện người dùng. |
| `CHAT_TEXT` | Nhập bằng câu lệnh văn bản tự nhiên qua Trợ lý AI Chatbot. |
| `VOICE` | Nhập bằng giọng nói chuyển ngữ tự động qua AI. |
| `RECEIPT_SCAN` | Nhập tự động bóc tách từ ảnh chụp hóa đơn (OCR Vision AI). |
| `BANK_NOTIFICATION` | Nhập tự động từ thông báo biến động số dư ngân hàng. |
| `RECURRING` | Hệ thống tự động tạo theo lịch giao dịch lặp lại định kỳ. |

#### Enum: `TransactionStatus`
- Mục đích: Vòng đời xác nhận hiệu lực của giao dịch trong hệ thống.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `PENDING_CONFIRMATION` | Bản nháp chờ người dùng kiểm tra và xác nhận lưu. |
| `CONFIRMED` | Giao dịch chính thức đã ghi sổ và cập nhật số dư. |
| `REJECTED` | Giao dịch nháp đã bị người dùng hủy bỏ hoặc từ chối lưu. |

#### Enum: `TransactionVisibility`
- Mục đích: Cấu hình tính riêng tư và chia sẻ giao dịch lên Bảng tin (Feed) bạn bè.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `PRIVATE` | Riêng tư, chỉ các thành viên trong ví mới nhìn thấy. |
| `FRIENDS` | Công khai chia sẻ lên Bảng tin cho danh sách bạn bè cùng tương tác. |

#### Enum: `PhotoType`
- Mục đích: Phân loại tính chất của ảnh chụp đính kèm theo giao dịch.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `RECEIPT` | Ảnh chụp hóa đơn thanh toán / chứng từ kế toán. |
| `MOMENT` | Ảnh chụp khoảnh khắc đời sống / trải nghiệm kèm chi tiêu. |

---

### 14. Bảng Transfer (`transfers`)
- Mục đích: lưu trữ giao dịch chuyển tiền nội bộ giữa hai tài khoản hoặc hai ví khác nhau

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh giao dịch chuyển khoản. |
| from_account_id | UUID | Có | Khóa ngoại tham chiếu tài khoản nguồn chuyển đi (`accounts.id`). |
| to_account_id | UUID | Có | Khóa ngoại tham chiếu tài khoản đích nhận tiền (`accounts.id`). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người dùng thực hiện (`users.id`). |
| fee_account_id | UUID | Không | Khóa ngoại tham chiếu tài khoản thanh toán phí giao dịch (`accounts.id`). |
| from_amount | Decimal (19,2) | Có | Số tiền bị trừ tại tài khoản nguồn. |
| from_currency | String (10) | Có | Mã tiền tệ tại tài khoản nguồn (mặc định: `VND`). |
| to_amount | Decimal (19,2) | Có | Số tiền được cộng vào tài khoản đích. |
| to_currency | String (10) | Có | Mã tiền tệ tại tài khoản đích (mặc định: `VND`). |
| fee_amount | Decimal (19,2) | Có | Số tiền phí chuyển khoản phát sinh (mặc định: `0.00`). |
| exchange_rate | Decimal (15,6) | Có | Tỷ giá chuyển đổi tiền tệ áp dụng (mặc định: `1.000000`). |
| note | String (Text) | Không | Ghi chú nội dung chuyển tiền. |
| transfer_date | DateTime | Có | Thời điểm diễn ra giao dịch chuyển khoản. |
| created_at | DateTime | Có | Thời gian tạo bản ghi chuyển tiền. |
| updated_at | DateTime | Có | Thời gian cập nhật bản ghi. |
| deleted_at | DateTime | Không | Thời gian xóa mềm bản ghi. |

---

### 15. Bảng Recurring Transaction (`recurring_transactions`)
- Mục đích: lưu trữ cấu hình các giao dịch tự động lặp lại theo chu kỳ định kỳ (tiền nhà, tiền lương)

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh mẫu định kỳ. |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví áp dụng (`wallets.id`). |
| account_id | UUID | Có | Khóa ngoại tham chiếu tài khoản trích tiền/nhận tiền (`accounts.id`). |
| category_id | UUID | Có | Khóa ngoại tham chiếu danh mục phân loại (`categories.id`). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người tạo lập lịch (`users.id`). |
| type | Enum (`TransactionType`) | Có | Loại giao dịch định kỳ (`EXPENSE` hoặc `INCOME`). |
| amount | Decimal (19,2) | Có | Số tiền cố định lặp lại mỗi chu kỳ. |
| title | String (200) | Có | Tiêu đề mô tả khoản định kỳ (ví dụ: `Tiền thuê nhà`). |
| description | String (Text) | Không | Mô tả chi tiết khoản định kỳ. |
| frequency | Enum (`RecurrencePeriod`) | Có | Tần suất lặp lại chu kỳ giao dịch. |
| start_date | DateTime | Có | Ngày bắt đầu kích hoạt chu kỳ định kỳ. |
| end_date | DateTime | Không | Ngày kết thúc chu kỳ (null nếu lặp vô thời hạn). |
| next_execution_date | DateTime | Có | Thời điểm dự kiến hệ thống chạy giao dịch kế tiếp. |
| is_active | Boolean | Có | Trạng thái kích hoạt chạy lịch trình (mặc định: `true`). |
| auto_execute | Boolean | Có | Tự động tạo giao dịch trực tiếp hay chỉ gửi nhắc nhở (mặc định: `true`). |
| created_at | DateTime | Có | Thời gian tạo cấu hình định kỳ. |
| updated_at | DateTime | Có | Thời gian cập nhật cấu hình. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

#### Enum: `RecurrencePeriod`
- Mục đích: Tần suất chu kỳ lặp lại của giao dịch định kỳ và ngân sách tài chính.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `DAILY` | Lặp lại hàng ngày. |
| `WEEKLY` | Lặp lại hàng tuần. |
| `BIWEEKLY` | Lặp lại 2 tuần một lần. |
| `MONTHLY` | Lặp lại hàng tháng. |
| `QUARTERLY` | Lặp lại hàng quý (3 tháng). |
| `YEARLY` | Lặp lại hàng năm. |

---

### 16. Bảng Receipt (`receipts`)
- Mục đích: lưu trữ thông tin hóa đơn quét qua công nghệ nhận diện quang học OCR Vision AI

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh hóa đơn. |
| account_id | UUID | Có | Khóa ngoại tham chiếu tài khoản thanh toán dự kiến (`accounts.id`). |
| image_url | String (500) | Có | Đường dẫn ảnh gốc chụp hóa đơn trên Cloudinary. |
| merchant_name | String (200) | Không | Tên cửa hàng / bên bán bóc tách được từ OCR. |
| total_amount | Decimal (19,2) | Không | Tổng số tiền bóc tách được trên hóa đơn. |
| receipt_date | DateTime | Không | Ngày lập hóa đơn bóc tách được từ văn bản. |
| ocr_raw_data | JSONB | Không | Cấu trúc dữ liệu JSON thô trả về từ dịch vụ OCR Vision. |
| created_at | DateTime | Có | Thời gian tải lên và xử lý hóa đơn. |
| updated_at | DateTime | Có | Thời gian cập nhật thông tin hóa đơn. |
| deleted_at | DateTime | Không | Thời gian xóa mềm hóa đơn. |

---

### 17. Bảng Budget (`budgets`)
- Mục đích: lưu trữ thiết lập kế hoạch hạn mức ngân sách tài chính theo chu kỳ

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh kế hoạch ngân sách. |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví áp dụng ngân sách (`wallets.id`). |
| category_id | UUID | Không | Khóa ngoại tham chiếu danh mục chi tiêu (`categories.id`, null nếu áp dụng toàn ví). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người dùng lập ngân sách (`users.id`). |
| name | String (100) | Có | Tên gọi kế hoạch ngân sách (ví dụ: `Ngân sách ăn uống tháng`). |
| amount | Decimal (19,2) | Có | Hạn mức chi tiêu tối đa trong một chu kỳ. |
| currency | String (3) | Có | Đơn vị tiền tệ của ngân sách (mặc định: `VND`). |
| period | Enum (`RecurrencePeriod`) | Có | Chu kỳ lặp lại ngân sách (mặc định: `MONTHLY`). |
| start_date | DateTime | Có | Thời điểm bắt đầu áp dụng ngân sách. |
| end_date | DateTime | Không | Thời điểm kết thúc ngân sách (null nếu chạy liên tục). |
| is_active | Boolean | Có | Trạng thái kích hoạt theo dõi ngân sách (mặc định: `true`). |
| alert_threshold | Decimal (5,2) | Có | Tỷ lệ phần trăm chi tiêu để gửi cảnh báo (mặc định: `80.00`). |
| is_rollover | Boolean | Có | Tự động cộng dồn số dư chưa tiêu hết sang kỳ tiếp theo (mặc định: `false`). |
| created_at | DateTime | Có | Thời gian tạo ngân sách. |
| updated_at | DateTime | Có | Thời gian cập nhật ngân sách. |
| deleted_at | DateTime | Không | Thời gian xóa mềm ngân sách. |

---

### 18. Bảng Budget Period (`budget_periods`)
- Mục đích: lưu vết tiến độ thực thi chi tiêu của từng chu kỳ ngân sách cụ thể

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh chu kỳ ngân sách. |
| budget_id | UUID | Có | Khóa ngoại tham chiếu ngân sách cha (`budgets.id`). |
| start_date | DateTime | Có | Ngày bắt đầu của kỳ ngân sách này. |
| end_date | DateTime | Có | Ngày kết thúc của kỳ ngân sách này. |
| budget_amount | Decimal (19,2) | Có | Hạn mức chi tiêu được cấp trong kỳ này (đã cộng rollover nếu có). |
| actual_spent | Decimal (19,2) | Có | Tổng số tiền thực tế người dùng đã chi trong kỳ (mặc định: `0.00`). |
| is_closed | Boolean | Có | Đánh dấu kỳ ngân sách đã kết thúc chốt sổ (mặc định: `false`). |
| created_at | DateTime | Có | Thời gian tạo kỳ ngân sách. |
| updated_at | DateTime | Có | Thời gian cập nhật chi tiêu thực tế. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

### 19. Bảng Loan (`loans`)
- Mục đích: lưu trữ thông tin quản lý các khoản cho vay, đi vay và mua hàng trả góp

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh khoản nợ/cho vay. |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví chứa khoản vay (`wallets.id`). |
| account_id | UUID | Không | Khóa ngoại tham chiếu tài khoản giải ngân / nhận tiền (`accounts.id`). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người tạo bản ghi (`users.id`). |
| counterparty_user_id | UUID | Không | Khóa ngoại tham chiếu bạn bè trong hệ thống nếu vay lẫn nhau (`users.id`). |
| counterparty_name | String (150) | Có | Họ tên đối tác cho vay hoặc người vay nợ. |
| type | Enum (`LoanType`) | Có | Phân loại khoản vay: Cho vay, Đi vay hoặc Trả góp. |
| initial_amount | Decimal (19,2) | Có | Số tiền nợ gốc ban đầu. |
| remaining_amount | Decimal (19,2) | Có | Số tiền nợ còn lại cần thanh toán hoặc thu hồi. |
| currency | String (3) | Có | Đơn vị tiền tệ khoản nợ (mặc định: `VND`). |
| interest_rate | Decimal (5,2) | Có | Lãi suất thỏa thuận (%) (mặc định: `0.00`). |
| interest_period | Enum (`LoanInterestPeriod`) | Không | Kỳ hạn tính lãi (Theo năm hoặc Theo tháng). |
| due_date | DateTime | Không | Hạn chót tất toán khoản nợ. |
| start_date | DateTime | Có | Ngày bắt đầu phát sinh khoản nợ. |
| status | Enum (`LoanStatus`) | Có | Trạng thái hiện tại của khoản nợ (mặc định: `ACTIVE`). |
| note | String (Text) | Không | Ghi chú điều khoản, cam kết khoản vay. |
| affects_balance | Boolean | Có | Ghi nhận khoản vay có biến động vào số dư ví lúc tạo hay không (mặc định: `true`). |
| created_at | DateTime | Có | Thời gian tạo khoản vay. |
| updated_at | DateTime | Có | Thời gian cập nhật khoản vay. |
| deleted_at | DateTime | Không | Thời gian xóa mềm khoản vay. |

#### Enum: `LoanType`
- Mục đích: Phân loại bản chất luồng tiền và nghĩa vụ tài chính của khoản nợ.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `LENT` | Cho vay: Người dùng đưa tiền cho người khác vay, là một khoản phải thu. |
| `BORROWED` | Đi vay: Người dùng vay tiền từ người khác / ngân hàng, là một khoản phải trả. |
| `INSTALLMENT` | Mua hàng trả góp theo định kỳ. |

#### Enum: `LoanInterestPeriod`
- Mục đích: Đơn vị kỳ hạn áp dụng tỷ lệ lãi suất của khoản nợ.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `YEARLY` | Lãi suất tính theo năm (%/năm). |
| `MONTHLY` | Lãi suất tính theo tháng (%/tháng). |

#### Enum: `LoanStatus`
- Mục đích: Trạng thái tiến độ thanh toán của khoản nợ.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `ACTIVE` | Khoản nợ đang trong thời hạn thực hiện thanh toán. |
| `SETTLED` | Đã tất toán toàn bộ nợ gốc và lãi thành công. |
| `OVERDUE` | Đã quá ngày hẹn thanh toán mà vẫn còn nợ chưa trả. |

---

### 20. Bảng Loan Payment (`loan_payments`)
- Mục đích: lưu trữ lịch sử các đợt thanh toán trả nợ hoặc thu hồi nợ của một khoản vay

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh đợt thanh toán nợ. |
| loan_id | UUID | Có | Khóa ngoại tham chiếu khoản nợ (`loans.id`). |
| account_id | UUID | Không | Khóa ngoại tham chiếu tài khoản nguồn tiền thanh toán (`accounts.id`). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người thực hiện thanh toán (`users.id`). |
| amount | Decimal (19,2) | Có | Số tiền thanh toán trong đợt này. |
| payment_date | DateTime | Có | Thời điểm phát sinh giao dịch thanh toán. |
| note | String (Text) | Không | Ghi chú đợt thanh toán nợ. |
| affects_balance | Boolean | Có | Ghi nhận thanh toán có cập nhật trừ/cộng số dư tài khoản (mặc định: `true`). |
| created_at | DateTime | Có | Thời gian tạo bản ghi thanh toán. |
| updated_at | DateTime | Có | Thời gian cập nhật bản ghi. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

### 21. Bảng Expense Split (`expense_splits`)
- Mục đích: lưu trữ thông tin các phiên chia sẻ chi phí hóa đơn cho nhóm bạn bè

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh phiên chia tiền. |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví chứa hóa đơn chia (`wallets.id`). |
| transaction_id | UUID | Không | Khóa ngoại tham chiếu giao dịch gốc cần chia sẻ (`transactions.id`). |
| created_by | UUID | Có | Khóa ngoại tham chiếu người khởi tạo phiên chia tiền (`users.id`). |
| title | String (200) | Có | Tiêu đề phiên chia tiền (ví dụ: `Tiệc ăn uống liên hoan`). |
| total_amount | Decimal (19,2) | Có | Tổng số tiền cần phân bổ cho các thành viên. |
| currency | String (3) | Có | Mã tiền tệ của phiên chia tiền (mặc định: `VND`). |
| split_type | Enum (`SplitType`) | Có | Phương thức phân bổ tiền (mặc định: `equal`). |
| status | Enum (`SplitStatus`) | Có | Trạng thái đồng thuận của phiên chia tiền (mặc định: `pending`). |
| note | String (Text) | Không | Ghi chú chi tiết phiên chia tiền. |
| created_at | DateTime | Có | Thời gian tạo phiên chia tiền. |
| updated_at | DateTime | Có | Thời gian cập nhật trạng thái phiên chia. |
| deleted_at | DateTime | Không | Thời gian xóa mềm phiên chia. |

#### Enum: `SplitType`
- Mục đích: Công thức toán học phân bổ số tiền đóng góp giữa các thành viên.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `equal` | Chia đều bằng nhau cho toàn bộ các thành viên tham gia. |
| `custom` | Tùy chỉnh nhập số tiền cụ thể cho từng thành viên. |
| `percentage` | Phân bổ số tiền theo tỷ lệ phần trăm (%) đóng góp của từng người. |

#### Enum: `SplitStatus`
- Mục đích: Quy trình đồng thuận và xác nhận kết quả phiên chia tiền nhóm.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `pending` | Đang chờ các thành viên xem xét và phản hồi phần tiền của mình. |
| `all_accepted` | Tất cả mọi người đã chấp nhận phần tiền được phân bổ. |
| `confirmed` | Chủ trì đã xác nhận hoàn tất phiên chia tiền và hạch toán số dư. |
| `cancelled` | Phiên chia tiền đã bị hủy bỏ. |

---

### 22. Bảng Split Participant (`split_participants`)
- Mục đích: lưu trữ danh sách từng thành viên tham gia trong phiên chia tiền và trạng thái thanh toán

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh bản ghi người tham gia chia tiền. |
| split_id | UUID | Có | Khóa ngoại tham chiếu phiên chia tiền (`expense_splits.id`). |
| user_id | UUID | Không | Khóa ngoại tham chiếu người dùng app (`users.id`, null nếu là người ngoài). |
| temp_name | String (150) | Không | Tên hiển thị người tham gia nếu chưa đăng ký tài khoản app. |
| amount | Decimal (19,2) | Có | Số tiền thành viên này có nghĩa vụ đóng góp. |
| percentage | Decimal (5,2) | Không | Tỷ lệ phần trăm đóng góp tương ứng. |
| status | Enum (`ParticipantStatus`) | Có | Trạng thái chấp thuận của thành viên (mặc định: `pending`). |
| proposal_amount | Decimal (19,2) | Không | Số tiền đề xuất điều chỉnh lại nếu thành viên khiếu nại. |
| proposal_reason | String (255) | Không | Lý do kiến nghị điều chỉnh số tiền. |
| is_paid | Boolean | Có | Đánh dấu thành viên đã thanh toán tiền đóng góp (mặc định: `false`). |
| paid_at | DateTime | Không | Thời điểm thành viên hoàn thành thanh toán. |
| created_at | DateTime | Có | Thời gian thêm thành viên vào phiên chia. |
| updated_at | DateTime | Có | Thời gian cập nhật trạng thái đóng góp. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

#### Enum: `ParticipantStatus`
- Mục đích: Phản hồi của từng cá nhân đối với số tiền được phân bổ.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `pending` | Chờ cá nhân kiểm tra và chấp thuận phần chia của mình. |
| `accepted` | Đã chấp nhận số tiền đóng góp được phân bổ. |
| `rejected` | Từ chối phần tiền đóng góp vì không hợp lý. |
| `proposed` | Đã gửi đề xuất điều chỉnh lại số tiền khác kèm lý do. |

---

### 23. Bảng Friendship (`friendships`)
- Mục đích: lưu trữ mối quan hệ bạn bè giữa các người dùng trong mạng xã hội tài chính

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh mối quan hệ bạn bè. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người gửi lời mời (`users.id`). |
| friend_id | UUID | Có | Khóa ngoại tham chiếu người nhận lời mời (`users.id`). |
| status | Enum (`FriendshipStatus`) | Có | Trạng thái quan hệ bạn bè (mặc định: `PENDING`). |
| responded_at | DateTime | Không | Thời điểm người nhận phản hồi chấp nhận hoặc từ chối. |
| created_at | DateTime | Có | Thời gian gửi lời mời kết bạn. |
| updated_at | DateTime | Có | Thời gian cập nhật trạng thái quan hệ bạn bè. |
| deleted_at | DateTime | Không | Thời gian xóa mềm mối quan hệ. |

#### Enum: `FriendshipStatus`
- Mục đích: Quản lý các trạng thái trong vòng đời kết nối bạn bè.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `PENDING` | Lời mời kết bạn đang chờ phản hồi từ người nhận. |
| `ACCEPTED` | Đã chấp nhận kết bạn, hai người là bạn bè chính thức. |
| `REJECTED` | Đã từ chối lời mời kết bạn. |
| `BLOCKED` | Đã chặn tương tác bạn bè. |

---

### 24. Bảng Direct Message (`direct_messages`)
- Mục đích: lưu trữ tin nhắn trò chuyện 1-1 giữa hai người dùng (hỗ trợ kèm thẻ giao dịch)

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh tin nhắn chat. |
| sender_id | UUID | Có | Khóa ngoại tham chiếu người gửi tin (`users.id`). |
| recipient_id | UUID | Có | Khóa ngoại tham chiếu người nhận tin (`users.id`). |
| type | Enum (`DirectMessageType`) | Có | Phân loại nội dung tin nhắn (mặc định: `TEXT`). |
| content | String (Text) | Không | Nội dung văn bản của tin nhắn trò chuyện. |
| media_url | String (500) | Không | Đường dẫn hình ảnh đính kèm trong tin nhắn. |
| transaction_id | UUID | Không | Khóa ngoại tham chiếu giao dịch tài chính chia sẻ (`transactions.id`). |
| is_read | Boolean | Có | Đánh dấu người nhận đã đọc tin nhắn hay chưa (mặc định: `false`). |
| read_at | DateTime | Không | Thời điểm người nhận mở xem tin nhắn. |
| created_at | DateTime | Có | Thời gian gửi tin nhắn. |
| updated_at | DateTime | Có | Thời gian cập nhật tin nhắn. |
| deleted_at | DateTime | Không | Thời gian xóa mềm tin nhắn. |

#### Enum: `DirectMessageType`
- Mục đích: Phân loại định dạng của nội dung tin nhắn trò chuyện.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `TEXT` | Tin nhắn văn bản thuần túy. |
| `IMAGE` | Tin nhắn hình ảnh đính kèm tải lên. |
| `TRANSACTION_SHARE` | Tin nhắn đính kèm thẻ giao dịch tài chính để bạn bè cùng kiểm tra. |

---

### 25. Bảng Message Reaction (`message_reactions`)
- Mục đích: lưu trữ cảm xúc emoji mà người dùng thả trên từng tin nhắn trò chuyện

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh phản hồi cảm xúc tin nhắn. |
| message_id | UUID | Có | Khóa ngoại tham chiếu tin nhắn được thả emoji (`direct_messages.id`). |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng thả cảm xúc (`users.id`). |
| reaction | Enum (`ReactionEmoji`) | Có | Mã biểu cảm cảm xúc emoji được thả. |
| created_at | DateTime | Có | Thời gian thả biểu cảm. |
| updated_at | DateTime | Có | Thời gian cập nhật biểu cảm. |
| deleted_at | DateTime | Không | Thời gian xóa mềm biểu cảm. |

#### Enum: `ReactionEmoji`
- Mục đích: Bộ danh mục các biểu cảm cảm xúc tiêu chuẩn trong hệ sinh thái tương tác xã hội FINORA.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `like` | Thích (Like). |
| `love` | Yêu thích / Thả tim (Love). |
| `haha` / `laugh` | Cười sảng khoái (Haha). |
| `wow` | Ngạc nhiên / Bất ngờ (Wow). |
| `sad` | Buồn rầu / Đồng cảm (Sad). |
| `clap` | Vỗ tay cổ vũ / Chúc mừng (Clap). |
| `angry` | Phẫn nộ / Tức giận (Angry). |

---

### 26. Bảng Post Reaction (`post_reactions`)
- Mục đích: lưu trữ tương tác thả cảm xúc của người dùng trên bài đăng giao dịch chia sẻ lên Bảng tin (Feed)

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh tương tác bài đăng Feed. |
| transaction_id | UUID | Có | Khóa ngoại tham chiếu bài đăng giao dịch (`transactions.id`). |
| user_id | UUID | Có | Khóa ngoại tham chiếu bạn bè tương tác (`users.id`). |
| reaction | Enum (`ReactionEmoji`) | Có | Biểu cảm cảm xúc emoji thả trên bài đăng. |
| created_at | DateTime | Có | Thời gian thả tương tác bài viết. |
| updated_at | DateTime | Có | Thời gian cập nhật tương tác. |
| deleted_at | DateTime | Không | Thời gian xóa mềm tương tác. |

*(Bảng này sử dụng lại tập Enum `ReactionEmoji` đã định nghĩa tại Bảng 25).*

---

### 27. Bảng Chat Message (`chat_messages`)
- Mục đích: lưu vết lịch sử các tin nhắn hội thoại đàm thoại giữa người dùng và Trợ lý tài chính AI

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh tin nhắn hội thoại AI. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng đang trò chuyện (`users.id`). |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví đang làm ngữ cảnh hỏi đáp (`wallets.id`). |
| role | Enum (`ChatRole`) | Có | Vai trò người phát biểu: Người dùng hoặc Trợ lý AI. |
| message_type | Enum (`ChatMessageType`) | Có | Kiểu định dạng giao diện hiển thị của tin nhắn (mặc định: `TEXT`). |
| text_content | String (Text) | Có | Nội dung văn bản câu hỏi hoặc câu trả lời đàm thoại. |
| intent | String (50) | Không | Ý định của người dùng do AI phân tích (`ADD_TRANSACTION`, `QUERY_SPENDING`...). |
| mascot | String (50) | Không | Mã định danh linh vật trực tiếp trả lời (ví dụ: `penny`, `barnaby`). |
| payload_json | JSONB | Không | Dữ liệu cấu trúc đính kèm phục vụ render biểu đồ tròn, cột hoặc thẻ xác nhận. |
| created_at | DateTime | Có | Thời gian gửi tin nhắn. |
| updated_at | DateTime | Có | Thời gian cập nhật tin nhắn. |
| deleted_at | DateTime | Không | Thời gian xóa mềm tin nhắn. |

#### Enum: `ChatRole`
- Mục đích: Xác định nguồn gốc phát ngôn trong phiên hội thoại AI.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `USER` | Tin nhắn do người dùng nhập vào. |
| `ASSISTANT` | Tin nhắn phản hồi do Trợ lý AI / Linh vật tạo ra. |

#### Enum: `ChatMessageType`
- Mục đích: Điều hướng component giao diện hiển thị phù hợp trong khung chat.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `TEXT` | Tin nhắn văn bản markdown thông thường. |
| `STAT_CARD` | Thẻ thống kê số liệu tổng quan (Tổng chi, Tổng thu, Tiết kiệm). |
| `CHART_PIE` / `CHART` | Biểu đồ tròn phân tích tỷ trọng cơ cấu chi tiêu theo danh mục. |
| `CHART_BAR` | Biểu đồ cột so sánh chi tiêu theo thời gian hoặc danh mục. |
| `TRANSACTION_LIST` | Danh sách các giao dịch được lọc theo truy vấn của người dùng. |
| `CONFIRMATION_PROMPT` / `TRANSACTION_CONFIRMATION` | Thẻ giao diện tương tác yêu cầu người dùng xác nhận lưu giao dịch do AI bóc tách. |
| `REPORT` | Thẻ tóm tắt báo cáo tài chính chuyên sâu. |

---

### 28. Bảng Pending Action (`pending_actions`)
- Mục đích: lưu trữ các hành động nghiệp vụ do AI đề xuất đang chờ người dùng kiểm tra và phê duyệt

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh hành động chờ duyệt. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng phê duyệt (`users.id`). |
| wallet_id | UUID | Có | Khóa ngoại tham chiếu ví thực thi hành động (`wallets.id`). |
| tool_name | String (100) | Có | Tên hàm nghiệp vụ cần gọi (ví dụ: `create_transaction`). |
| tool_input | JSONB | Có | Tham số đầu vào nguyên mẫu AI trích xuất để thực thi hàm. |
| preview_payload | JSONB | Có | Dữ liệu xem trước định dạng thân thiện để render giao diện kiểm tra. |
| chat_message_id | UUID | Không | Khóa ngoại tham chiếu tin nhắn chat đề xuất hành động (`chat_messages.id`). |
| transaction_id | UUID | Không | Khóa ngoại tham chiếu giao dịch được tạo ra sau khi xác nhận thành công (`transactions.id`). |
| status | Enum (`PendingActionStatus`) | Có | Trạng thái phê duyệt của người dùng (mặc định: `PENDING`). |
| expires_at | DateTime | Có | Thời điểm hành động đề xuất này hết hạn hiệu lực. |
| created_at | DateTime | Có | Thời gian AI tạo lập hành động chờ duyệt. |
| updated_at | DateTime | Có | Thời gian người dùng thao tác phê duyệt hoặc hủy bỏ. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

#### Enum: `PendingActionStatus`
- Mục đích: Vòng đời phê duyệt hành động do Trợ lý AI khởi xướng.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `PENDING` | Đang chờ người dùng kiểm tra và bấm nút xác nhận. |
| `CONFIRMED` | Người dùng đã bấm Xác nhận, hệ thống đã thực thi ghi sổ thành công. |
| `REJECTED` | Người dùng đã bấm Hủy bỏ, từ chối thực thi đề xuất của AI. |
| `EXPIRED` | Đề xuất đã quá thời hạn hiệu lực quy định, tự động vô hiệu hóa. |

---

### 29. Bảng Asset Tier (`asset_tiers`)
- Mục đích: lưu trữ danh mục 7 cấp bậc linh vật và ngưỡng tài sản tích lũy của hệ thống Gamification

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh cấp bậc tài sản. |
| tier_level | Integer | Có | Cấp độ linh vật từ 1 đến 7 (duy nhất). |
| name | String (100) | Có | Tên gọi cấp bậc tài sản (ví dụ: `Hạt Mầm`, `Tích Lũy`, `Thịnh Vượng`). |
| min_asset | Decimal (19,2) | Có | Ngưỡng tài sản ròng tối thiểu cần đạt để thăng cấp. |
| max_asset | Decimal (19,2) | Không | Ngưỡng tài sản ròng tối đa của cấp (null nếu là cấp tối thượng 7). |
| description | String (Text) | Không | Thông điệp tài chính và ý nghĩa của cấp bậc linh vật. |
| icon | String (255) | Không | Đường dẫn icon cấp bậc linh vật. |
| html_content | String (Text) | Không | Mã nguồn SVG / HTML hiển thị linh vật và trang phục tương ứng theo cấp. |
| is_active | Boolean | Có | Kích hoạt áp dụng cấp bậc này trong game hóa tài chính (mặc định: `true`). |
| created_at | DateTime | Có | Thời gian tạo cấp bậc. |
| updated_at | DateTime | Có | Thời gian cập nhật ngưỡng tài sản / nội dung. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

### 30. Bảng Notification (`notifications`)
- Mục đích: lưu trữ các thông báo trong ứng dụng gửi đến người dùng về giao dịch, ngân sách, nợ và bạn bè

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh thông báo. |
| user_id | UUID | Có | Khóa ngoại tham chiếu người dùng nhận thông báo (`users.id`). |
| type | Enum (`NotificationType`) | Có | Mã phân loại sự kiện thông báo trong hệ thống. |
| title | String (200) | Có | Tiêu đề thông báo ngắn gọn. |
| body | String (Text) | Có | Nội dung chi tiết của thông báo. |
| data | JSONB | Không | Dữ liệu cấu trúc bổ sung phục vụ điều hướng màn hình khi người dùng bấm vào. |
| is_read | Boolean | Có | Đánh dấu người dùng đã mở xem thông báo (mặc định: `false`). |
| read_at | DateTime | Không | Thời điểm người dùng mở xem thông báo. |
| created_at | DateTime | Có | Thời gian tạo và gửi thông báo. |
| updated_at | DateTime | Có | Thời gian cập nhật trạng thái đọc. |
| deleted_at | DateTime | Không | Thời gian xóa mềm thông báo. |

#### Enum: `NotificationType`
- Mục đích: Danh mục tất cả các loại sự kiện thông báo được hệ thống kích hoạt tự động.

| Giá trị | Ý nghĩa |
| :--- | :--- |
| `BUDGET_WARNING` | Cảnh báo chi tiêu chạm ngưỡng cảnh báo ngân sách (ví dụ: đạt 80%). |
| `BUDGET_EXCEEDED` | Cảnh báo chi tiêu đã vượt quá hạn mức ngân sách cho phép (100%+). |
| `RECURRING_EXECUTED` | Thông báo giao dịch lặp lại định kỳ đã được thực thi tự động. |
| `LOAN_DUE` | Nhắc nhở khoản vay nợ đã đến hạn phải thanh toán hoặc thu hồi. |
| `LOAN_PAYMENT_RECEIVED` | Thông báo đã nhận được tiền thanh toán khoản nợ. |
| `SAVINGS_GOAL_COMPLETED` | Chúc mừng đã hoàn thành mục tiêu tiết kiệm. |
| `SAVINGS_GOAL_MILESTONE` | Đạt cột mốc tiến độ trong mục tiêu tiết kiệm. |
| `ASSET_TIER_UP` | Chúc mừng linh vật thăng cấp khi tài sản ròng vượt ngưỡng. |
| `ASSET_TIER_DOWN` | Nhắc nhở linh vật bị hạ cấp khi tài sản ròng giảm sút. |
| `WALLET_INVITE` | Lời mời tham gia thành viên vào ví dùng chung. |
| `WALLET_MEMBER_CHANGED` | Thông báo có sự thay đổi quyền hạn hoặc thành viên rời ví. |
| `FRIEND_REQUEST` | Nhận được lời mời kết bạn mới. |
| `FRIEND_ACCEPTED` | Lời mời kết bạn đã được chấp nhận. |
| `FRIEND_TRANSACTION_POSTED` | Bạn bè chia sẻ bài đăng giao dịch mới lên Bảng tin. |
| `POST_REACTED` | Có người thả cảm xúc trên bài đăng giao dịch của bạn. |
| `NEW_DIRECT_MESSAGE` | Nhận được tin nhắn trò chuyện mới từ bạn bè. |
| `MESSAGE_REACTED` | Có người thả biểu cảm trên tin nhắn chat của bạn. |
| `SPLIT_REQUEST` | Lời mời tham gia đóng góp tiền trong phiên chia sẻ hóa đơn nhóm. |
| `SPLIT_PROPOSAL` | Có thành viên đề xuất thay đổi số tiền trong phiên chia sẻ chi phí. |
| `SPLIT_ACCEPTED` | Thành viên đã đồng ý phần tiền chia sẻ. |
| `SPLIT_CONFIRMED` | Phiên chia sẻ hóa đơn nhóm đã được chủ trì chốt sổ thành công. |
| `SECURITY_ALERT` | Cảnh báo bảo mật tài khoản (đăng nhập từ thiết bị lạ, đổi mật khẩu). |
| `SYSTEM_ANNOUNCEMENT` | Thông báo chung từ ban quản trị hệ thống FINORA. |

---

### 31. Bảng Audit Log (`audit_logs`)
- Mục đích: lưu vết nhật ký kiểm toán toàn bộ các thao tác nhạy cảm trên hệ thống phục vụ an toàn thông tin

| Tên trường | Kiểu dữ liệu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| id | UUID | Có | Khóa chính định danh nhật ký kiểm toán. |
| user_id | UUID | Không | Khóa ngoại tham chiếu người thực hiện (`users.id`, null nếu hệ thống tự chạy). |
| wallet_id | UUID | Không | Khóa ngoại tham chiếu ví phát sinh thao tác (`wallets.id`). |
| action | String (100) | Có | Tên hành động nghiệp vụ (ví dụ: `CREATE_TRANSACTION`, `DELETE_WALLET`). |
| entity_type | String (100) | Có | Tên thực thể dữ liệu bị thay đổi (ví dụ: `Transaction`, `Wallet`, `Account`). |
| entity_id | UUID | Không | Khóa chính của bản ghi thực thể chịu tác động. |
| ip_address | String (45) | Không | Địa chỉ IP của máy khách gửi yêu cầu. |
| user_agent | String (Text) | Không | Chuỗi User-Agent nhận diện trình duyệt và thiết bị của người dùng. |
| old_value | JSONB | Không | Snapshot dữ liệu cũ của thực thể trước khi thực hiện thao tác. |
| new_value | JSONB | Không | Snapshot dữ liệu mới của thực thể sau khi hoàn tất thao tác. |
| created_at | DateTime | Có | Thời điểm chính xác phát sinh thao tác kiểm toán. |
| updated_at | DateTime | Có | Thời gian cập nhật bản ghi. |
| deleted_at | DateTime | Không | Thời gian xóa mềm. |

---

*Tài liệu được lập và đối soát 100% khớp với cấu trúc thực thể TypeORM và các tệp migration của mã nguồn backend `finora_be`.*
