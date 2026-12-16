<div align="center">

# 🪙 FINORA

### *An AI-Powered Personal Finance Management Platform*

[![Flutter](https://img.shields.io/badge/Flutter-3.x-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flutter.dev/)
[![Dart](https://img.shields.io/badge/Dart-3.x-0175C2?style=for-the-badge&logo=dart&logoColor=white)](https://dart.dev/)
[![NestJS](https://img.shields.io/badge/NestJS-10-E0234E?style=for-the-badge&logo=nestjs)](https://nestjs.com/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Next.js](https://img.shields.io/badge/Next.js-16-black?style=for-the-badge&logo=next.js)](https://nextjs.org/)
[![Socket.IO](https://img.shields.io/badge/Socket.IO-4-010101?style=for-the-badge&logo=socket.io)](https://socket.io/)

FINORA là nền tảng quản lý tài chính cá nhân thông minh, cho phép người dùng quản lý ví và tài khoản, theo dõi thu chi, lập ngân sách, quản lý khoản vay, chia sẻ chi phí và phân tích tình hình tài chính. Hệ thống kết hợp trợ lý AI Mascot cá nhân hóa với khả năng tiếp nhận văn bản, giọng nói và hình ảnh hóa đơn, từ đó hỗ trợ truy vấn thông tin tài chính và đề xuất giao dịch để người dùng xác nhận.

Bên cạnh ứng dụng người dùng, FINORA cung cấp website quản trị và Backend REST API phục vụ các nghiệp vụ tài chính, quản lý quyền truy cập và đồng bộ sự kiện thời gian thực.

</div>

<!-- TODO: Thêm ảnh giới thiệu tổng quan tại đường dẫn bên dưới. -->
<div align="center">
  <img src="docs/images/overview.png" alt="FINORA — Tổng quan ứng dụng" width="85%">
</div>

---

## 📋 Mục lục

- [✨ Tính năng](#features)
- [🛠️ Công nghệ sử dụng](#technology)
- [🏗️ Kiến trúc hệ thống](#architecture)
- [🗄️ Mô hình dữ liệu (ERD)](#data-model)

- [📁 Cấu trúc dự án](#structure)
- [🚀 Cài đặt & Chạy dự án](#installation)
- [⚙️ Biến môi trường](#environment)
- [📱 Các màn hình chính](#screens)
- [🔐 Xác thực & Phân quyền](#auth)
- [💳 Quản lý ví và tài khoản](#wallets)
- [💸 Giao dịch và chuyển tiền](#transactions)
- [📅 Giao dịch định kỳ](#recurring)
- [📊 Quản lý ngân sách](#budgets)
- [🤝 Quản lý khoản vay và sổ nợ](#loans)
- [👥 Chia tiền nhóm](#splits)
- [🎭 Hệ thống AI Mascot](#mascot)
- [🤖 Trợ lý AI tài chính](#ai)
- [📈 Báo cáo và phân tích tài chính](#reports)
- [🌐 Cộng đồng và Realtime](#social)
- [🛡️ Bảng quản trị](#admin)
- [🧪 Kiểm thử phần mềm](#testing)
- [📏 Đánh giá mô hình AI](#ai-evaluation)

- [🐳 Docker & CI/CD](#devops)
- [⚠️ Hạn chế và hướng phát triển](#limitations)
- [🖼️ Hướng dẫn bổ sung ảnh giao diện](#screenshots)

---

<a id="features"></a>
## ✨ Tính năng

- **Quản lý ví và tài khoản** — Ví cá nhân, ví chung, tài khoản thuộc ví, điều chỉnh số dư và quản lý thành viên.
- **Quản lý giao dịch** — Tạo, chỉnh sửa, xóa và tra cứu giao dịch thu/chi theo bộ lọc.
- **Chuyển tiền đa tiền tệ** — Xem trước số tiền nhận theo tỷ giá và theo dõi lịch sử chuyển tiền.
- **Giao dịch định kỳ** — Cấu hình lịch phát sinh giao dịch tự động.
- **Ngân sách** — Quản lý hạn mức theo danh mục, chu kỳ, khoản chuyển tiếp và cảnh báo.
- **Sổ nợ** — Theo dõi khoản vay, cho vay, trả góp, thanh toán và trạng thái quá hạn.
- **Chia tiền nhóm** — Phân bổ chi phí, phản hồi, thương lượng và chốt phiên chia tiền.
- **AI Mascot** — Bảy cấp linh vật mặc định, thay đổi theo tài sản ròng và cấu hình cá nhân.
- **Trợ lý AI** — Nhập liệu văn bản, giọng nói, ảnh hóa đơn, tạo bản nháp giao dịch và truy vấn chi tiêu.
- **Báo cáo** — Dòng tiền, cơ cấu chi tiêu, sức khỏe ngân sách, nợ và tài sản ròng.
- **Cộng đồng** — Bạn bè, bảng tin, tin nhắn, tương tác và thông báo.
- **Quản trị** — Dashboard, người dùng, danh mục hệ thống, linh vật và nhật ký hoạt động.
- **Cài đặt & bảo mật** — JWT, Google OAuth, mã PIN, tùy chỉnh thông báo, giao diện và thao tác nhanh.

---

<a id="technology"></a>
## 🛠️ Công nghệ sử dụng

| Phân hệ | Công nghệ | Phiên bản khai báo / Vai trò |
|---|---|---|
| Mobile | Flutter, Dart | Dart >=3.3.0 <4.0.0 |
| Mobile | Riverpod, GoRouter, Dio | 2.5, 14.2, 5.4 |
| Mobile | flutter_secure_storage, SharedPreferences | Lưu token và tùy chọn |
| Backend | NestJS, TypeScript | 10.4, 5.6 |
| Backend | TypeORM | 0.3 — ORM, migration và repository |
| Backend | Passport, JWT, Swagger | Xác thực, tài liệu REST API |
| Backend | Socket.IO, Nest Schedule, Event Emitter | Realtime và tác vụ nền |
| Database | PostgreSQL | Dữ liệu nghiệp vụ quan hệ |
| Infrastructure | Redis 7, Cloudinary, SMTP | Cache, media và email |
| AI | Model Gateway, Gemini/OpenAI | NLP, STT, OCR và sinh phản hồi theo cấu hình |
| Web Admin | Next.js, React, Tailwind CSS | 16.2.2, 19.2.4, 4 |
| Web Admin | TanStack Query, Zustand, Axios, Zod | State, HTTP và validation |
| Testing | Jest, Flutter Test | Unit/widget tests |
| DevOps | Docker, GitHub Actions, Firebase App Distribution | Build, CI/CD và phân phối APK |

---

<a id="architecture"></a>
## 🏗️ Kiến trúc hệ thống

| Repository | Vai trò |
|---|---|
| [finora](https://github.com/henruysun2511/finora) | Flutter client |
| [finora_backend](https://github.com/henruysun2511/finora_backend) | NestJS Backend REST API |
| [finora_web](https://github.com/henruysun2511/finora_web) | Next.js Admin Portal |
| [finora_ui](https://github.com/henruysun2511/finora_ui) | Prototype giao diện |

```mermaid
flowchart TD
    M[Flutter Mobile App] -->|REST API| B[NestJS Backend Server]
    W[Next.js Admin Portal] -->|REST API| B
    B --> T[TypeORM]
    T --> P[(PostgreSQL)]
    B --> R[(Redis)]
    B --> C[Cloudinary]
    B --> G[AI Model Gateway]
    G --> S[External Model Service]
    B --> L[Gemini / OpenAI]
    B --> E[SMTP / Exchange Rate API]
    B --> WS[Socket.IO Gateways]
```

Mobile được tổ chức theo feature với các lớp `data`, `domain` và `presentation`. Backend chia module nghiệp vụ độc lập, xử lý qua Controller, Service và Repository. TypeORM thuộc tầng Backend Server; PostgreSQL là hệ quản trị cơ sở dữ liệu.

```text
HTTP Request → Guards → Validation → Controller → Service → Repository → PostgreSQL
HTTP Response ← Response Interceptor ← DTO / Mapper ← Service
```

### Kiến trúc theo tầng và phạm vi trách nhiệm

| Tầng | Trách nhiệm |
|---|---|
| Presentation (Flutter) | Screen, widget, form, Riverpod provider và điều hướng GoRouter |
| Domain (Flutter) | Model nghiệp vụ, repository contract |
| Data (Flutter) | API service, DTO, mapper và repository implementation |
| Backend Controller | Nhận request, DTO validation, phân quyền và điều hướng nghiệp vụ |
| Backend Service | Quy tắc nghiệp vụ, giao dịch dữ liệu, điều phối các module |
| Backend Repository | Truy vấn và lưu entity bằng TypeORM |
| Infrastructure | PostgreSQL, Redis, Cloudinary, SMTP và tích hợp dịch vụ ngoài |

Backend đăng ký JWT Auth Guard và Permissions Guard toàn cục; ValidationPipe bật whitelist, forbidNonWhitelisted và transform. HttpExceptionFilter, TypeOrmExceptionFilter và ResponseInterceptor chuẩn hóa lỗi và kết quả API.

---

<a id="data-model"></a>
## 🗄️ Mô hình dữ liệu (ERD)

Sơ đồ rút gọn dưới đây mô tả quan hệ thực tế được khai báo trong các TypeORM entity; không thay thế ERD vật lý đầy đủ hoặc danh sách migration.

#### Dữ liệu tài chính

~~~mermaid
erDiagram
    USERS ||--o{ WALLETS : owns
    USERS ||--o{ WALLET_MEMBERS : participates
    WALLETS ||--o{ WALLET_MEMBERS : contains
    WALLETS ||--o{ ACCOUNTS : contains
    ACCOUNTS ||--o{ TRANSACTIONS : records
    CATEGORIES ||--o{ TRANSACTIONS : classifies
    ACCOUNTS ||--o{ RECEIPTS : stores
    RECEIPTS o|--o{ TRANSACTIONS : documents
    ACCOUNTS ||--o{ TRANSFERS : source
    ACCOUNTS ||--o{ TRANSFERS : destination
    WALLETS ||--o{ BUDGETS : defines
    CATEGORIES ||--o{ BUDGETS : limits
    BUDGETS ||--o{ BUDGET_PERIODS : tracks
    WALLETS ||--o{ LOANS : manages
    ACCOUNTS ||--o{ LOANS : associates
    LOANS ||--o{ LOAN_PAYMENTS : receives
    TRANSACTIONS ||--o| EXPENSE_SPLITS : originates
    EXPENSE_SPLITS ||--o{ SPLIT_PARTICIPANTS : allocates
    USERS ||--o{ SPLIT_PARTICIPANTS : responds
    LOANS o|--o{ SPLIT_PARTICIPANTS : links
~~~

#### Dữ liệu AI

~~~mermaid
erDiagram
    USERS ||--o{ CHAT_MESSAGES : sends
    WALLETS ||--o{ CHAT_MESSAGES : scopes
    USERS ||--o{ PENDING_ACTIONS : owns
    WALLETS ||--o{ PENDING_ACTIONS : scopes
    PENDING_ACTIONS {
      uuid id PK
      uuid user_id FK
      uuid wallet_id FK
      uuid chat_message_id
      uuid transaction_id
      jsonb tool_input
      jsonb preview_payload
      string status
      timestamptz expires_at
    }
~~~

Pending action lưu ID tin nhắn và giao dịch liên quan; các trường này không được vẽ như khóa ngoại cưỡng chế vì entity hiện chỉ khai báo cột UUID tùy chọn.

| Nhóm dữ liệu | Entity / bảng tiêu biểu |
|---|---|
| Tài chính | Wallet, WalletMember, Account, Transaction, Transfer, Receipt |
| Ngân sách | Budget, BudgetPeriod |
| Sổ nợ | Loan, LoanPayment |
| Chia tiền | ExpenseSplit, SplitParticipant |
| AI | ChatMessage, PendingAction, AssetTier |
| Hệ thống | User, UserRole, Role, Permission, RolePermission, Token, Setting, AuditLog |
| Cộng đồng | Friendship, DirectMessage, MessageReaction, PostReaction, Notification |

Nguồn: [Các module và entity backend](https://github.com/henruysun2511/finora_backend/tree/main/src/modules).

---

<a id="structure"></a>
## 📁 Cấu trúc dự án

### Mobile — Flutter

```text
finora/
├── assets/images/
├── docs/
├── lib/
│   ├── app/                 # Router, theme, app shell
│   ├── core/                # Network, storage, constants, shared widgets
│   ├── features/
│   │   ├── auth/            # Xác thực
│   │   ├── onboarding/      # Thiết lập ban đầu
│   │   ├── home/            # Trang chủ
│   │   ├── wallets/         # Ví cá nhân và ví chung
│   │   ├── accounts/        # Tài khoản
│   │   ├── transactions/    # Thu chi và hóa đơn
│   │   ├── transfers/       # Chuyển tiền
│   │   ├── recurring_transaction/
│   │   ├── categories/
│   │   ├── budgets/
│   │   ├── loans/
│   │   ├── split_expenses/
│   │   ├── mascot/
│   │   ├── ai_chat/
│   │   ├── dashboard/
│   │   ├── exchange_rates/
│   │   ├── feed/, friends/, messages/
│   │   └── notifications/, profile/, settings/
│   └── main.dart
├── test/
└── pubspec.yaml
```

### Backend — NestJS

```text
finora_backend/
├── src/
│   ├── config/
│   ├── common/
│   ├── database/            # Data source, migration, seed
│   ├── infrastructures/     # Database integration, Redis, mailer, media, logger
│   ├── modules/             # Các module nghiệp vụ
│   │   ├── auth/, authorization/, users/
│   │   ├── wallets/, accounts/, categories/
│   │   ├── transactions/, transfers/, exchange-rates/
│   │   ├── recurring-transactions/, budgets/
│   │   ├── loans/, split-expenses/
│   │   ├── mascots/, ai-chat/, financial-insights/
│   │   ├── dashboards/, settings/, audit-logs/
│   │   └── feeds/, friends/, messages/, notifications/
│   ├── app.module.ts
│   └── main.ts
├── test/
├── .env.example
├── Dockerfile
├── docker-compose.yml
└── package.json
```

### Web Admin — Next.js

```text
finora_web/
├── src/app/
│   ├── (auth)/login/
│   └── admin/
│       ├── dashboard/
│       ├── users/
│       ├── categories/
│       ├── mascots/
│       └── audit-logs/
└── package.json
```

---

<a id="installation"></a>
## 🚀 Cài đặt & Chạy dự án

Yêu cầu: Git, Flutter SDK tương thích với dependencies, Android toolchain hoặc Chrome, Node.js (CI sử dụng 20.x/22.x), npm, PostgreSQL và Redis. Chuẩn bị thông tin tích hợp AI, media và SMTP nếu sử dụng các chức năng tương ứng.

### 1. Backend

```bash
git clone https://github.com/henruysun2511/finora_backend.git
cd finora_backend
npm ci
cp .env.example .env
# Điền cấu hình thực tế trong .env trước khi chạy
npm run migration:run
npm run start:dev
```

API mặc định: `http://localhost:3000/api/v1` — Swagger: `http://localhost:3000/docs`.

Các lệnh seed khi cần khởi tạo dữ liệu và quyền mặc định (đọc cấu hình seed trước khi chạy trên DB có dữ liệu):

```bash
npm run seed:roles
npm run seed:mascot
npm run seed:admin
```

### 2. Mobile

```bash
git clone https://github.com/henruysun2511/finora.git
cd finora
flutter doctor
# Tạo file .env tại thư mục gốc (xem phần Biến môi trường)
flutter pub get
dart run build_runner build --delete-conflicting-outputs
flutter run
```

Chạy trên Chrome:

```bash
flutter run -d chrome --web-port 8080
```

### 3. Web Admin

```bash
git clone https://github.com/henruysun2511/finora_web.git
cd finora_web
npm ci
# Tạo file .env.local (xem phần Biến môi trường)
npm run dev
```

Admin: `http://localhost:3001`.

> Windows PowerShell: dùng `Copy-Item .env.example .env` thay cho `cp` nếu cần. Các lệnh trên được đối chiếu với cấu hình repo nhưng chưa được chạy thử trong lần soạn tài liệu này.

---

<a id="environment"></a>
## ⚙️ Biến môi trường

### Mobile — `.env`

```env
BASE_URL=http://localhost:3000/api/v1
SOCKET_URL=http://localhost:3000
CONNECT_TIMEOUT_SECONDS=30
RECEIVE_TIMEOUT_SECONDS=30
```

Android Emulator: thay `localhost` bằng `10.0.2.2` khi backend chạy trên máy host. Thiết bị thật cần địa chỉ máy chủ có thể truy cập qua mạng. `.env` được đóng gói vào Flutter assets, không lưu API key hoặc secret server ở đây.

### Backend — `.env`

Sao chép [.env.example](https://github.com/henruysun2511/finora_backend/blob/main/.env.example) rồi điền các giá trị của môi trường triển khai.

| Nhóm | Biến tiêu biểu |
|---|---|
| Application | `PORT`, `NODE_ENV`, `APP_URL`, `FRONTEND_URL`, `CLIENT_URL`, `CORS_ORIGINS` |
| Database | `DATABASE_URL` |
| Redis | `REDIS_HOST`, `REDIS_PORT`, `REDIS_PASSWORD` |
| Auth | `JWT_SECRET`, `JWT_REFRESH_SECRET`, `JWT_EXPIRES_IN`, `JWT_REFRESH_EXPIRES_IN` |
| Google OAuth | `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_CALLBACK_URL` |
| Cloudinary | `CLOUDINARY_CLOUD_NAME`, `CLOUDINARY_API_KEY`, `CLOUDINARY_API_SECRET` |
| AI | `AI_PROVIDER`, `GEMINI_API_KEY`, `OPENAI_API_KEY`, `AI_MODEL_SERVICE_URL`, `AI_MODEL_SERVICE_KEY` |
| Mail | `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASS` |
| Exchange rate | `EXCHANGE_RATE_API_URL`, `EXCHANGE_RATE_API_KEY` |

### Web Admin — `.env.local`

```env
NEXT_PUBLIC_API_URL=http://localhost:3000/api/v1
NEXT_PUBLIC_APP_NAME=Finora Admin
```

> Không commit thông tin xác thực thật. Biến `NEXT_PUBLIC_` được đưa ra client.

---

<a id="screens"></a>
## 📱 Các màn hình chính

| Nhóm | Route tiêu biểu | Mô tả |
|---|---|---|
| Auth | `/welcome`, `/login`, `/register`, `/forgot-password` | Xác thực |
| Onboarding | `/onboarding/welcome`, `/onboarding/profile`, `/onboarding/wallet`, `/onboarding/mascot` | Thiết lập ban đầu |
| Trang chủ | `/home` | Tổng quan và thao tác nhanh |
| Ví | `/wallets`, `/wallets/shared`, `/wallets/:id` | Ví và tài khoản |
| Giao dịch | `/transactions`, `/transactions/create`, `/transactions/scan`, `/transactions/recurring` | Thu chi, hóa đơn, định kỳ |
| Chuyển tiền | `/transfer`, `/transfers` | Chuyển tiền và lịch sử |
| Ngân sách | `/budgets`, `/budgets/:id` | Hạn mức chi tiêu |
| Khoản vay | `/loans`, `/loans/:id` | Sổ nợ |
| Chia tiền | `/split-expenses`, `/split-expenses/:id` | Chi phí nhóm |
| AI | `/chat-ai`, `/mascots/showcase` | Trợ lý và linh vật |
| Báo cáo | `/dashboard`, `/reports/overview`, `/reports/cashflow`, `/reports/category` | Phân tích tài chính |
| Cộng đồng | `/feed`, `/friends`, `/social-chat` | Bạn bè, bảng tin, tin nhắn |
| Cài đặt | `/profile`, `/settings`, `/notifications` | Hồ sơ, cài đặt, thông báo |

---

<a id="auth"></a>
## 🔐 Xác thực & Phân quyền

Backend sử dụng JWT Auth Guard và Permissions Guard. Mobile định tuyến theo trạng thái xác thực và onboarding, sử dụng secure storage và interceptor cho token. Người dùng có thể đăng nhập, đăng ký, khôi phục mật khẩu và sử dụng Google OAuth. Các tác vụ tài chính có hỗ trợ xác thực PIN tùy cấu hình; quyền truy cập ví được kiểm tra ở backend.

<!-- TODO: ảnh màn hình xác thực và onboarding -->
<div align="center">
  <img src="docs/images/login.png" alt="Đăng nhập" width="29%">
  <img src="docs/images/onboarding-wallet.png" alt="Thiết lập ví ban đầu" width="29%">
  <img src="docs/images/onboarding-mascot.png" alt="Onboarding Mascot" width="29%">
</div>

---

<a id="wallets"></a>
## 💳 Quản lý ví và tài khoản

FINORA phân biệt ví như một phạm vi quản lý tài chính và các tài khoản thuộc ví như nơi ghi nhận số dư. Người dùng có thể tạo ví, quản lý tài khoản, điều chỉnh số dư và chia sẻ ví với thành viên khác. Quyền đọc/ghi được kiểm tra theo ví trước khi thực hiện nghiệp vụ liên quan.

Backend cung cấp WebSocket namespace `/wallets` để phát sự kiện thay đổi số dư, thành viên và cảnh báo ngân sách.

<div align="center">
  <img src="docs/images/wallets.png" alt="Danh sách ví" width="29%">
  <img src="docs/images/wallet-detail.png" alt="Chi tiết ví" width="29%">
  <img src="docs/images/shared-wallet.png" alt="Ví chung" width="29%">
</div>

### Phân quyền ví chung (Wallet Membership)

| Vai trò trong mã nguồn | Ý nghĩa nghiệp vụ |
|---|---|
| `owner` | Chủ ví |
| `editor` | Thành viên có quyền chỉnh sửa theo kiểm tra backend |
| `viewer` | Thành viên xem dữ liệu theo quyền đọc |

Lời mời có ba trạng thái `pending`, `accepted`, `rejected`. Entity WalletMember có ràng buộc unique theo cặp walletId và userId. Các thao tác đọc/ghi phải được kiểm tra ở backend, không dựa riêng vào việc ẩn nút trên giao diện.

~~~mermaid
flowchart LR
    A[Chủ ví mời thành viên] --> B[Pending]
    B -->|Đồng ý| C[Accepted]
    B -->|Từ chối| D[Rejected]
    C --> E[Kiểm tra quyền đọc hoặc ghi]
~~~

Nguồn: [WalletMember](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/wallets/entities/wallet-member.entity.ts), [WalletMemberRole](https://github.com/henruysun2511/finora_backend/blob/main/src/common/enums/wallet-member-role.enum.ts).

---

<a id="transactions"></a>
## 💸 Giao dịch và chuyển tiền

### Giao dịch thu chi

Người dùng ghi nhận giao dịch theo tài khoản và danh mục, tra cứu lịch sử, lọc dữ liệu và xem chi tiết. Backend kiểm tra quyền truy cập trước khi xử lý dữ liệu nghiệp vụ. Giao dịch có thể được tạo trực tiếp hoặc thông qua bản nháp do AI đề xuất.

<div align="center">
  <img src="docs/images/transactions.png" alt="Lịch sử giao dịch" width="29%">
  <img src="docs/images/create-transaction.png" alt="Tạo giao dịch" width="29%">
  <img src="docs/images/transaction-detail.png" alt="Chi tiết giao dịch" width="29%">
</div>

### Chuyển tiền đa tiền tệ

Backend xác thực PIN nếu được bật, kiểm tra quyền đối với hai tài khoản, quy đổi tiền tệ nếu cần và đối chiếu số tiền nhận dự kiến. Cập nhật số dư nguồn/đích và lưu lịch sử chuyển tiền trong cùng một database transaction để tránh cập nhật dở dang.

```mermaid
flowchart TD
    A[Chọn tài khoản nguồn và đích] --> B[Xem trước tỷ giá và số tiền nhận]
    B --> C[Xác nhận và kiểm tra PIN nếu bật]
    C --> D[Kiểm tra quyền, số dư và tỷ giá]
    D --> E[Database transaction]
    E --> F[Cập nhật số dư hai tài khoản và lưu chuyển tiền]
    F --> G[Commit và phản hồi]
    E -. Lỗi .-> H[Rollback]
```

<div align="center">
  <img src="docs/images/transfer.png" alt="Chuyển tiền" width="29%">
  <img src="docs/images/transfer-history.png" alt="Lịch sử chuyển tiền" width="29%">
  <img src="docs/images/exchange-rates.png" alt="Tỷ giá ngoại tệ" width="29%">
</div>

### Tính nhất quán dữ liệu khi chuyển tiền

Với ví dụ minh họa chuyển 300.000 VND giữa hai tài khoản cùng tiền tệ, không có phí, số dư nguồn 1.000.000 VND giảm còn 700.000 VND; tài khoản đích tăng thêm 300.000 VND. Chuyển tiền là dịch chuyển tài sản giữa tài khoản, không phải một khoản thu nhập mới.

Với chuyển tiền khác tiền tệ, giá trị nhận phải lấy từ kết quả quy đổi của backend; khi số tiền nhận dự kiến thay đổi, API yêu cầu xem lại trước khi chuyển. Các khoản phí (nếu có) phải được xét riêng theo cấu hình giao dịch.

~~~mermaid
sequenceDiagram
    participant U as Flutter
    participant S as TransfersService
    participant A as AccountsService
    participant X as ExchangeRatesService
    participant D as PostgreSQL
    U->>S: Yêu cầu xem trước
    S->>A: Kiểm tra tài khoản
    S->>X: Quy đổi nếu khác tiền tệ
    S-->>U: Số tiền nhận dự kiến
    U->>S: Xác nhận chuyển tiền
    S->>S: Kiểm tra PIN và kết quả dự kiến
    S->>D: BEGIN
    S->>A: Cập nhật số dư trong transaction
    S->>D: Lưu Transfer
    alt Thành công
        S->>D: COMMIT
        S-->>U: Kết quả
    else Lỗi nghiệp vụ hoặc lưu dữ liệu
        S->>D: ROLLBACK
        S-->>U: Thông báo lỗi
    end
~~~

Nguồn: [TransfersService](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/transfers/transfers.service.ts).

---

<a id="recurring"></a>
## 📅 Giao dịch định kỳ

Giao dịch định kỳ hỗ trợ cấu hình các khoản thu/chi lặp lại. Backend sử dụng Nest Schedule; scheduler chạy hàng ngày vào nửa đêm để xử lý các giao dịch đến hạn. Người dùng theo dõi cấu hình và chi tiết giao dịch định kỳ từ ứng dụng.

<div align="center">
  <img src="docs/images/recurring-transactions.png" alt="Danh sách giao dịch định kỳ" width="29%">
  <img src="docs/images/recurring-form.png" alt="Thiết lập giao dịch định kỳ" width="29%">
</div>

---

<a id="budgets"></a>
## 📊 Quản lý ngân sách

Ngân sách được gắn với ví, danh mục và chu kỳ. Hệ thống duy trì các bản ghi `BudgetPeriod`, tính chi tiêu thực tế, hạn mức hiệu lực (bao gồm khoản chuyển tiếp) và số tiền còn lại. Scheduler hỗ trợ xử lý chu kỳ; sự kiện cảnh báo có thể được gửi qua gateway ví.

| Đại lượng | Công thức |
|---|---|
| Hạn mức hiệu lực | Hạn mức kỳ + khoản chuyển tiếp |
| Còn lại | Hạn mức hiệu lực − chi tiêu kỳ |
| Tỷ lệ sử dụng | Chi tiêu / hạn mức hiệu lực × 100% (nếu hạn mức dương) |

<div align="center">
  <img src="docs/images/budgets.png" alt="Danh sách ngân sách" width="29%">
  <img src="docs/images/budget-detail.png" alt="Tiến độ và chi tiết ngân sách" width="29%">
  <img src="docs/images/budget-form.png" alt="Tạo ngân sách" width="29%">
</div>

---

<a id="loans"></a>
## 🤝 Quản lý khoản vay và sổ nợ

Hệ thống hỗ trợ cho vay (`LENT`), đi vay (`BORROWED`) và trả góp (`INSTALLMENT`). Khoản vay có thể được cấu hình ảnh hưởng đến số dư; khi áp dụng, backend ghi nhận khoản vay và giao dịch đồng bộ theo nghiệp vụ. Quá trình tạo sử dụng database transaction và khóa để đảm bảo nhất quán.

Các khoản quá hạn được cập nhật khi truy vấn. Hệ thống không cho sửa khoản đã tất toán, hạn chế thay đổi gốc sau khi có thanh toán và chặn xóa khoản đã phát sinh thanh toán. Khoản trả góp không tự thay đổi số dư tiền mặt tại thời điểm khởi tạo theo nhánh xử lý hiện có.

<div align="center">
  <img src="docs/images/loans.png" alt="Sổ nợ" width="29%">
  <img src="docs/images/loan-form.png" alt="Tạo khoản vay" width="29%">
  <img src="docs/images/loan-detail.png" alt="Chi tiết khoản vay và thanh toán" width="29%">
</div>

---

<a id="splits"></a>
## 👥 Chia tiền nhóm (Split Expenses)

### Đặt vấn đề

Một người thanh toán toàn bộ chi phí cho nhóm và cần theo dõi số tiền từng người phải hoàn trả. FINORA cho phép tạo phiên chia tiền từ giao dịch chi tiêu, phân bổ đều hoặc theo số tiền tùy chỉnh, phản hồi và điều chỉnh trước khi chốt.

### Quy trình

1. Chủ giao dịch tạo phiên và chọn bạn bè tham gia.
2. Backend kiểm tra giao dịch chi tiêu, quyền sở hữu, phiên trùng và quan hệ bạn bè.
3. Người tham gia đồng ý, từ chối hoặc đề xuất lại số tiền.
4. Chủ phiên có thể phân bổ lại chi phí.
5. Chỉ khi tất cả bạn bè đồng ý, chủ phiên mới được chốt. Backend cập nhật phiên và tạo khoản nợ phải thu (`LENT`, `affectsBalance=false`) cho từng người trong cùng database transaction, tránh ghi nhận lại khoản chi ban đầu.

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> all_accepted: Tất cả đồng ý
    all_accepted --> pending: Điều chỉnh / phản hồi lại
    all_accepted --> confirmed: Chủ phiên chốt
    pending --> cancelled: Hủy
    all_accepted --> cancelled: Hủy
```

<div align="center">
  <img src="docs/images/split-create.png" alt="Tạo phiên chia tiền" width="29%">
  <img src="docs/images/split-detail.png" alt="Chi tiết và phản hồi chia tiền" width="29%">
  <img src="docs/images/split-confirm.png" alt="Chốt phiên chia tiền" width="29%">
</div>

### Phương pháp phân bổ và đồng thuận

- **Chia đều:** với tổng tiền T và n người (bao gồm chủ phiên), phần mỗi người bạn là floor(T/n); phần dư do làm tròn được cộng vào phần chủ phiên.
- **Chia tùy chỉnh:** chủ phiên nhập số tiền dương cho từng người; phần chủ phiên bằng tổng chi phí trừ tổng phần của bạn bè. Backend từ chối phân bổ vượt tổng chi phí.
- **Chốt phiên:** chỉ chủ phiên được chốt, và không còn thành viên ở trạng thái pending, proposed hoặc rejected.

Ví dụ một hóa đơn 100.000 VND chia đều cho 3 người: mỗi người bạn chịu 33.333 VND, chủ phiên chịu 33.334 VND. Khi chốt, hệ thống tạo hai khoản nợ phải thu 33.333 VND, với affectsBalance=false vì giao dịch chi tiêu đã được ghi nhận trước đó.

Lưu ý: enum SplitType có nhãn percentage, nhưng service tạo phiên hiện chỉ có nhánh chia đều và nhánh nhập số tiền tùy chỉnh; README không khẳng định đã có thuật toán chia theo phần trăm độc lập.

Nguồn: [SplitExpensesService](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/split-expenses/split-expenses.service.ts).

---

<a id="mascot"></a>
## 🎭 Hệ thống AI Mascot

Backend xác định linh vật phù hợp từ tài sản ròng tính theo dữ liệu ví và nợ. Từng linh vật có ngưỡng tài sản, lời thoại, system prompt và nội dung hiển thị; người dùng có thể đồng bộ tiến hóa và quản trị viên có thể cấu hình các cấp linh vật.

### Bảy cấp mặc định theo seed

| Mascot | Vai trò | Khoảng tài sản ròng (VNĐ, theo seed) |
|---|---|---|
| Ash | Kẻ Sinh Tồn | Âm |
| Penny | Kế Toán Săn Sale | 0 – 1 triệu |
| Sage | Người Làm Vườn Nhẫn Nại | 1 – 5 triệu |
| Nora | Huấn Luyện Viên Đời Sống | 5 – 20 triệu |
| Jade | Chiến Lược Gia | 20 – 100 triệu |
| Ruby | Quý Cô Hưởng Thụ | 100 – 500 triệu |
| Bellingham | Chủ Tịch | Từ 500 triệu |

Các ngưỡng là dữ liệu khởi tạo, không phải cấu hình cố định cho mọi môi trường.

<div align="center">
  <img src="docs/images/mascot-lineup.png" alt="Bảy cấp linh vật mặc định" width="85%">
</div>
<div align="center">
  <img src="docs/images/mascot-evolution.png" alt="Tiến hóa linh vật" width="29%">
  <img src="docs/images/mascot-settings.png" alt="Cấu hình AI Mascot" width="29%">
</div>

### Cơ chế xác định và tiến hóa

MascotsService tính tài sản ròng phục vụ linh vật bằng:

`Net Worth (Mascot) = totalWalletBalance - totalDebt`

Trong đó totalDebt lấy từ getUserTotalBorrowedDebt. Đây là công thức riêng của module Mascot, không mặc định đồng nhất mọi chỉ số net worth trên Dashboard.

1. Đọc số dư ví, nợ và tùy chọn linh vật.
2. Tìm tier phù hợp; nếu không tìm thấy, thử Ash khi tài sản âm hoặc tier mặc định.
3. Chọn lời chào từ tập quotes của tier.
4. Khi đồng bộ tiến hóa, so sánh tier hiện tại với tier đã lưu; lần đầu lưu mốc, các lần sau xử lý thay đổi cấp nếu có.

Nguồn: [MascotsService](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/mascots/mascots.service.ts).

---

<a id="ai"></a>
## 🤖 Trợ lý AI tài chính

AI Chat tích hợp lịch sử hội thoại theo ví, bối cảnh tài chính và cá tính của linh vật. Backend phân loại ý định thành `ADD_TRANSACTION`, `QUERY_SPENDING`, `CHITCHAT`, `OUT_OF_SCOPE`, `INTENT_UNCLEAR`.

### Nhập giao dịch bằng ngôn ngữ tự nhiên

Ví dụ minh họa: *"Sáng nay ăn phở 45 nghìn, cà phê 30 nghìn."* Hệ thống phân loại ý định, trích xuất dữ liệu, đối chiếu tài khoản/danh mục của ví và tạo bản nháp giao dịch. Người dùng xem, sửa, xác nhận hoặc từ chối đề xuất.

<div align="center">
  <img src="docs/images/ai-text.png" alt="Nhập giao dịch bằng văn bản" width="29%">
  <img src="docs/images/ai-pending-action.png" alt="Xem và xác nhận bản nháp giao dịch" width="29%">
</div>

### Nhập bằng giọng nói và ảnh hóa đơn

- Giọng nói: STT qua Model Gateway, chuyển kết quả thành văn bản cho pipeline xử lý.
- Ảnh hóa đơn: OCR qua Model Gateway, tạo dữ liệu có cấu trúc để đề xuất giao dịch.
- Media được tích hợp với Cloudinary. STT/OCR phụ thuộc cấu hình và khả dụng của dịch vụ model bên ngoài.

<div align="center">
  <img src="docs/images/ai-voice.png" alt="Nhập giao dịch bằng giọng nói" width="29%">
  <img src="docs/images/receipt-capture.png" alt="Chụp hoặc chọn ảnh hóa đơn" width="29%">
  <img src="docs/images/ai-ocr.png" alt="Kết quả trích xuất hóa đơn" width="29%">
</div>

### Truy vấn chi tiêu và tư vấn

Query Planner phân tích yêu cầu truy vấn, backend thực thi các truy vấn được hỗ trợ trong phạm vi người dùng/ví và tạo phản hồi từ dữ liệu tài chính. Người dùng có thể xem nội dung phân tích và biểu đồ được hỗ trợ. Các ý định ngoài phạm vi hoặc chưa rõ được xử lý riêng.

<div align="center">
  <img src="docs/images/ai-query.png" alt="Truy vấn chi tiêu" width="29%">
  <img src="docs/images/ai-chart.png" alt="Biểu đồ trong hội thoại AI" width="29%">
</div>

### Luồng xử lý và cơ chế xác nhận

```mermaid
flowchart TD
    A[Text / Audio / Receipt] --> B[STT / OCR nếu cần]
    B --> C[Intent Classification]
    C -->|Add transaction| D[Entity extraction và draft]
    D --> E[Pending Action]
    E --> F{Người dùng xác nhận?}
    F -->|Có| G[Kiểm tra và tạo giao dịch]
    F -->|Từ chối| H[Đánh dấu từ chối]
    C -->|Query spending| I[Query Planner và truy vấn nghiệp vụ]
    C -->|Other| J[Phản hồi phù hợp hoặc yêu cầu làm rõ]
```

Khi xác nhận, backend khóa bản ghi pending action và thực hiện trong một transaction, kiểm tra trạng thái và thời hạn trước khi gọi TransactionsService. Điều này hạn chế việc tạo giao dịch trùng khi người dùng xác nhận đồng thời; lỗi nghiệp vụ có thể rollback để người dùng sửa và thử lại.

| Endpoint (sau `/api/v1`) | Mô tả |
|---|---|
| `POST /chat/messages` | Gửi văn bản |
| `POST /chat/messages/media` | Gửi audio hoặc ảnh |
| `GET /chat/messages` | Lịch sử hội thoại trong ví |
| `GET /chat/pending-actions/:id` | Trạng thái đề xuất |
| `POST /chat/pending-actions/:id/execute` | Xác nhận / từ chối |

### Kiến trúc AI đa phương thức (Hybrid AI Pipeline)

| Thành phần | Vai trò trong mã nguồn |
|---|---|
| IntentClassifierService | Phân loại ý định; gọi model được thiết kế cho PhoBERT, fallback rule-based |
| EntityExtractorService | Regex/rule trích số tiền, ngày, loại giao dịch, tên và thời gian |
| CategoryClassifierService | Ánh xạ tên danh mục, model và từ khóa theo ngữ cảnh |
| TransactionDraftService | Tạo dữ liệu đề xuất trước khi ghi nhận giao dịch |
| SpeechToTextService | Gọi dịch vụ STT qua Model Gateway; code ghi chú PhoWhisper |
| OcrService | Trích dữ liệu ảnh hóa đơn qua Model Gateway |
| QueryPlannerService | Ưu tiên lập kế hoạch qua LLM function calling, fallback theo quy tắc |
| CannedQueryRegistry | Thực thi tập hàm truy vấn được backend hỗ trợ |
| MascotContext / MascotTone | Điều phối bối cảnh và phong cách phản hồi |
| AiMetricsService | Thu thập chỉ số theo lượt hội thoại khi được bật |

Tên model PhoBERT, PhoWhisper phản ánh mục tiêu tích hợp trong code backend; chưa xác minh mã huấn luyện, checkpoint, model OCR cụ thể hoặc môi trường inference bên ngoài. Không suy diễn kết quả độ chính xác từ tên model.

### Phân loại ý định

| Intent | Nhánh xử lý |
|---|---|
| ADD_TRANSACTION | Tạo bản nháp giao dịch |
| QUERY_SPENDING | Lập kế hoạch truy vấn tài chính |
| CHITCHAT | Hội thoại / lời khuyên theo bối cảnh |
| OUT_OF_SCOPE | Xử lý yêu cầu ngoài phạm vi |
| INTENT_UNCLEAR | Hỏi lại hoặc làm rõ |

Model được ưu tiên khi gateway khả dụng và kết quả đáp ứng confidence threshold. Rule-based nhận diện từ khóa, số tiền và dấu hiệu truy vấn; trong một số trường hợp có thể ghi đè kết quả model. Nếu độ tin cậy thấp và quy tắc không đủ chắc chắn, hệ thống chọn intent chưa rõ thay vì tự quyết định.

### Phân loại danh mục ba lớp

~~~mermaid
flowchart TD
    A[Danh mục thực tế trong ví] --> B{Người dùng nói rõ tên?}
    B -->|Có| C[Chọn danh mục phù hợp]
    B -->|Không| D{Model đủ confidence và ánh xạ được?}
    D -->|Có| C
    D -->|Không| E{Rule keyword khớp?}
    E -->|Có danh mục| C
    E -->|Không có danh mục| F[Gợi ý tên hoặc để người dùng chọn]
~~~

Không khớp với danh mục thực tế không đồng nghĩa tự tạo danh mục. Người dùng vẫn là người quyết định dữ liệu cuối cùng.

### Ngưỡng, timeout và khả năng chịu lỗi

| Biến môi trường | Mặc định trong code |
|---|---:|
| AI_INTENT_THRESHOLD | 0.7 |
| AI_CATEGORY_THRESHOLD | 0.8 |
| AI_STT_MIN_CONFIDENCE | 0.7 |
| AI_NLP_TIMEOUT_MS | 4500 ms |
| AI_GENERATE_TIMEOUT_MS | 10000 ms |
| AI_STT_TIMEOUT_MS | 12000 ms |
| AI_OCR_TIMEOUT_MS | 16000 ms |
| AI_TEXT_GEN_ENABLED | false |
| AI_METRICS_ENABLED | false |

Gateway có retry cho lỗi phù hợp và circuit breaker: sau 5 lần lỗi liên tiếp, tạm ngắt 30 giây. Các nhánh có rule fallback có thể tiếp tục xử lý; STT/OCR vẫn phụ thuộc dịch vụ model. STT lỗi có thể trả 422 để người dùng nhập tay.

### Truy vấn tài chính có kiểm soát

Query Planner kiểm tra tên hàm thuộc tập cho phép thay vì thực thi SQL tùy ý do LLM sinh. Registry có các nhánh: tổng hợp chi tiêu, top danh mục, số dư ví, so sánh kỳ, giao dịch gần đây, sức khỏe ngân sách, đánh giá 50/30/20, thói quen chi tiêu, tổng quan nợ và dòng tiền/tiết kiệm.

### Vòng đời Pending Action

~~~mermaid
stateDiagram-v2
    [*] --> PENDING
    PENDING --> CONFIRMED: Xác nhận hợp lệ
    PENDING --> REJECTED: Từ chối
    PENDING --> EXPIRED: Hết hạn
    PENDING --> PENDING: Lỗi nghiệp vụ và rollback
~~~

Pending action lưu toolInput, previewPayload, userId, walletId và expiresAt. Khi xác nhận, kiểm tra quyền, trạng thái, hạn hiệu lực và dữ liệu đã chỉnh sửa; sử dụng row lock trước khi tạo giao dịch. Cách xử lý này giảm nguy cơ ghi trùng do nhấn xác nhận nhiều lần, nhưng không thay thế kiểm thử concurrency thực tế.

Nguồn: [AI Chat services](https://github.com/henruysun2511/finora_backend/tree/main/src/modules/ai-chat/services), [AI Model Config](https://github.com/henruysun2511/finora_backend/blob/main/src/config/ai-model.config.ts), [PendingAction entity](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/ai-chat/entities/pending-action.entity.ts).

---

<a id="reports"></a>
## 📈 Báo cáo và phân tích tài chính

Dashboard tổng hợp số liệu dòng tiền, cơ cấu danh mục, sức khỏe ngân sách, nợ, lịch và tài sản ròng qua các endpoint nghiệp vụ. Module Financial Insights hỗ trợ phân tích và tư vấn theo dữ liệu tài chính.

<div align="center">
  <img src="docs/images/dashboard.png" alt="Dashboard tài chính" width="29%">
  <img src="docs/images/cashflow-report.png" alt="Báo cáo dòng tiền" width="29%">
  <img src="docs/images/category-report.png" alt="Báo cáo theo danh mục" width="29%">
</div>

### Chỉ số và phương pháp phân tích

| Chỉ số | Cách tính trong phạm vi nghiệp vụ |
|---|---|
| Tổng thu | Tổng income trong timeline báo cáo |
| Tổng chi | Tổng expense trong timeline báo cáo |
| Net savings | Tổng thu - tổng chi |
| Tỷ trọng nhóm chi tiêu | Chi nhóm / tổng chi × 100% khi tổng chi dương |
| Tỷ lệ sử dụng ngân sách | Chi tiêu kỳ / hạn mức hiệu lực × 100% |
| Debt-to-asset ratio (tên trường hiện tại) | totalPayables / netWorth × 100% khi netWorth dương; nếu không, 0 |
| Spike expense | Chi trong ngày từ 2 lần mức chi trung bình ngày, khi trung bình dương |

Dashboard còn đánh giá nhóm Needs, Wants, Savings theo tỷ trọng chi tiêu dựa trên phân loại danh mục và mốc 50/30/20. Đây là chỉ báo theo cách triển khai hiện tại, không phải phép đánh giá chuẩn dựa trên thu nhập khả dụng.

Financial Insights phân biệt các trạng thái như không có ngân sách, vượt ngân sách, chi quá nhanh, đúng tiến độ và tiết kiệm tốt; nội dung sinh ra phụ thuộc dữ liệu người dùng.

Nguồn: [DashboardsService](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/dashboards/dashboards.service.ts), [InsightGeneratorService](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/financial-insights/services/insight-generator.service.ts).

---

<a id="social"></a>
## 🌐 Cộng đồng và tương tác thời gian thực

FINORA hỗ trợ quản lý bạn bè, bảng tin, hội thoại, phản ứng tin nhắn và thông báo. Backend khai báo Socket.IO gateways cho ví và tin nhắn; bảng dưới mô tả các sự kiện phía server (không đồng nghĩa mọi client đã đăng ký đầy đủ).

| Namespace | Sự kiện tiêu biểu |
|---|---|
| `/wallets` | `wallet:balance_updated`, `wallet:member_invited`, `wallet:member_joined` |
| `/wallets` | `wallet:member_role_updated`, `wallet:member_removed`, `wallet:budget_alert` |
| `/messages` | `message:received`, `message:recalled`, `message:reaction_updated` |

<div align="center">
  <img src="docs/images/feed.png" alt="Bảng tin" width="29%">
  <img src="docs/images/friends.png" alt="Bạn bè" width="29%">
  <img src="docs/images/messages.png" alt="Hội thoại" width="29%">
</div>
<div align="center">
  <img src="docs/images/chat-detail.png" alt="Chi tiết tin nhắn" width="29%">
  <img src="docs/images/notifications.png" alt="Thông báo" width="29%">
</div>

### Danh sách sự kiện Socket.IO

| Namespace | Sự kiện | Hướng | Ý nghĩa |
|---|---|---|---|
| /wallets | wallet:join | Client → Server | Yêu cầu tham gia room ví |
| /wallets | wallet:leave | Client → Server | Rời room ví |
| /wallets | wallet:joined | Server → Client | Xác nhận tham gia |
| /wallets | wallet:left | Server → Client | Xác nhận rời |
| /wallets | wallet:error | Server → Client | Lỗi truy cập hoặc thao tác room |
| /wallets | wallet:balance_updated | Server → Room | Số dư thay đổi |
| /wallets | wallet:member_invited | Server → Room | Mời thành viên |
| /wallets | wallet:member_joined | Server → Room | Thành viên tham gia |
| /wallets | wallet:member_role_updated | Server → Room | Thay đổi vai trò |
| /wallets | wallet:member_removed | Server → Room | Xóa thành viên |
| /wallets | wallet:budget_alert | Server → Room | Cảnh báo ngân sách |
| /messages | message:send | Client → Server | Gửi tin nhắn |
| /messages | message:received | Server → Room | Tin nhắn mới |
| /messages | message:recalled | Server → Room | Thu hồi tin nhắn |
| /messages | message:reaction_updated | Server → Room | Thay đổi phản ứng |

Bảng mô tả contract của gateway đã kiểm tra, không xác nhận mức độ tích hợp realtime của từng Flutter screen.

Nguồn: [WalletGateway](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/wallets/gateways/wallet.gateway.ts), [MessagesGateway](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/messages/gateways/messages.gateway.ts).

---

<a id="admin"></a>
## 🛡️ Bảng quản trị

Web Admin Portal được phát triển bằng Next.js, cung cấp các trang quản trị riêng biệt:

| Route | Chức năng |
|---|---|
| `/admin/dashboard` | Dashboard |
| `/admin/users` | Quản lý người dùng |
| `/admin/categories` | Quản lý danh mục hệ thống |
| `/admin/mascots` | Quản lý linh vật |
| `/admin/audit-logs` | Nhật ký hoạt động |

<div align="center">
  <img src="docs/images/admin-dashboard.png" alt="Admin Dashboard" width="90%">
</div>
<div align="center">
  <img src="docs/images/admin-users.png" alt="Quản lý người dùng" width="48%">
  <img src="docs/images/admin-categories.png" alt="Quản lý danh mục" width="48%">
</div>
<div align="center">
  <img src="docs/images/admin-mascots.png" alt="Quản lý Mascot" width="48%">
  <img src="docs/images/admin-audit-logs.png" alt="Audit Logs" width="48%">
</div>

---

<a id="testing"></a>
## 🧪 Kiểm thử phần mềm

Backend có test Jest cho các module như auth, wallets, accounts, transactions, transfers, budgets, loans, split-expenses và AI Chat. Mobile có test cho validation, mapper, xử lý lỗi, luồng khoản vay, pending action và widget.

| Phân hệ | Lệnh |
|---|---|
| Backend — Unit tests | `npm test` |
| Backend — Coverage | `npm run test:cov` |
| Backend — Typecheck | `npm run typecheck` |
| Backend — Lint | `npm run lint` |
| Mobile — Unit / widget tests | `flutter test` |
| Mobile — Static analysis | `flutter analyze` |

Các hướng kiểm thử bổ sung: E2E nghiệp vụ, phân quyền truy cập ví, cạnh tranh khi cập nhật số dư, tải đồng thời, độ trễ AI, độ chính xác STT/OCR, kiểm thử an toàn AI. Đây là phạm vi đề xuất, không phải kết quả đã đo được.

<!-- TODO: Bỏ comment khi có ảnh kết quả test thực tế.
<div align="center">
  <img src="docs/images/test-coverage.png" alt="Kết quả kiểm thử thực tế" width="85%">
</div>
-->

### Functional Testing — Kiểm thử chức năng

Các nhóm test Jest và Flutter Test đã có trong repository. Bảng sau là ma trận kịch bản cần kiểm tra, không phải báo cáo các test case đã chạy đạt.

| Module | Kịch bản kiểm thử đại diện | Kết quả mong đợi |
|---|---|---|
| Auth | Đăng nhập sai / token không hợp lệ | Từ chối truy cập |
| Wallet | Viewer yêu cầu cập nhật số dư | Không có quyền ghi |
| Transaction | Giao dịch hợp lệ / thiếu dữ liệu | Lưu đúng hoặc trả lỗi validation |
| Transfer | Không đủ số dư / tỷ giá thay đổi | Không cập nhật dở dang |
| Budget | Chi trong kỳ / vượt hạn mức | Cập nhật chi tiêu và cảnh báo theo cấu hình |
| Recurring | Giao dịch đến hạn | Xử lý theo lịch và quy tắc hiện hành |
| Loans | Sửa khoản đã tất toán / đã có thanh toán | Từ chối thao tác không hợp lệ |
| Split | Còn thành viên từ chối | Không cho chốt phiên |
| AI Chat | Xác nhận / từ chối / hết hạn bản nháp | Đúng trạng thái và hiệu ứng dữ liệu |
| Mobile | Validation, mapper, lỗi mạng, widget | Phản hồi UI phù hợp |

### Non-functional Testing — Kiểm thử phi chức năng

| Nhóm | Phương pháp đề xuất | Chỉ số hoặc tiêu chí |
|---|---|---|
| Performance | Load test API, đo latency theo endpoint | p50/p95/p99, throughput, error rate |
| Concurrency | Gửi nhiều yêu cầu cập nhật hoặc xác nhận cùng lúc | Không ghi trùng hoặc sai số dư |
| Security | Kiểm tra JWT, quyền ví, PIN, truy cập chéo người dùng | Không lộ dữ liệu hoặc vượt quyền |
| Reliability | Mô phỏng model timeout, Redis/API ngoài lỗi | Fallback phù hợp; không ghi dữ liệu sai |
| Usability | Kiểm tra thao tác nhập chi tiêu và xác nhận AI | Tỷ lệ hoàn thành, thời gian thao tác |
| Compatibility | Kiểm tra trên thiết bị và trình duyệt mục tiêu | Không lỗi layout/chức năng quan trọng |

Các kịch bản trên là đề xuất cho kiểm thử tích hợp, E2E và phi chức năng. Không công bố pass rate, coverage hoặc SLA khi chưa có báo cáo thực nghiệm.

Nguồn: [Backend tests](https://github.com/henruysun2511/finora_backend/tree/main/test), [Mobile tests](https://github.com/henruysun2511/finora/tree/main/test).

---

<a id="ai-evaluation"></a>
## 📏 Đánh giá mô hình AI

### Thiết kế đánh giá

Chuẩn bị tập dữ liệu gán nhãn độc lập gồm câu tiếng Việt, cách viết tắt số tiền, nhiều giao dịch trong một câu, audio với điều kiện âm thanh khác nhau, ảnh hóa đơn rõ/mờ và câu ngoài phạm vi. Tách dữ liệu đánh giá khỏi dữ liệu huấn luyện hoặc điều chỉnh prompt.

| Thành phần | Chỉ số đề xuất |
|---|---|
| Intent classification | Accuracy, macro precision, recall, F1, confusion matrix |
| Category classification | Accuracy, macro F1, tỷ lệ không phân loại được |
| Entity extraction | Exact match từng trường, sai số số tiền, tỷ lệ đúng ngày |
| STT | Word Error Rate (WER), độ chính xác trường số tiền |
| OCR | Character Error Rate (CER), exact match tổng tiền/ngày |
| Query planning | Tỷ lệ chọn đúng hàm và tham số |
| Pending action | Tỷ lệ xác nhận đúng, không ghi khi từ chối/hết hạn |
| End-to-end | Latency p50/p95, tỷ lệ fallback, tỷ lệ lỗi |

Công thức: Accuracy = số dự đoán đúng / tổng số mẫu; F1 = 2 × precision × recall / (precision + recall); WER = (S + D + I) / N, với S, D, I là số từ thay thế, xóa và thêm, N là số từ tham chiếu. CER tương tự nhưng tính theo ký tự.

### Thu thập metrics thực tế

AiMetricsService hỗ trợ theo dõi lượt hội thoại qua AsyncLocalStorage, ghi nhận intent/confidence, nhánh xử lý, fallback, model gateway calls và Gemini calls; kết quả ghi JSON Lines khi bật:

~~~env
AI_METRICS_ENABLED=true
AI_METRICS_DIR=./metrics
~~~

Chỉ bật tại môi trường phù hợp và rà soát dữ liệu log trước khi chia sẻ công khai.

| Kết quả đánh giá | Trạng thái |
|---|---|
| Độ chính xác intent/category | Chưa có báo cáo được xác minh |
| WER/CER | Chưa có báo cáo được xác minh |
| Độ trễ end-to-end | Chưa có báo cáo được xác minh |
| Tỷ lệ fallback và an toàn dữ liệu | Chưa có báo cáo được xác minh |

<!-- TODO: Bổ sung biểu đồ/kết quả sau khi chạy đánh giá thực tế.
<div align="center">
  <img src="docs/images/ai-confusion-matrix.png" alt="Ma trận nhầm lẫn intent classification" width="65%">
  <img src="docs/images/ai-evaluation.png" alt="Kết quả đánh giá AI thực tế" width="85%">
</div>
-->

Nguồn: [AiMetricsService](https://github.com/henruysun2511/finora_backend/blob/main/src/modules/ai-chat/services/ai-metrics.service.ts).

---

<a id="devops"></a>
## 🐳 Docker & CI/CD

Backend có Dockerfile và Docker Compose cho backend và Redis; PostgreSQL được cấu hình riêng qua `DATABASE_URL`. Compose hiện dùng host networking, cần kiểm tra tương thích trước khi chạy trên Docker Desktop. Đặt mật khẩu Redis phù hợp trong `.env`.

```bash
docker compose up --build -d
```

Backend GitHub Actions cấu hình typecheck, lint, unit test/coverage và production build trên Node.js 20.x và 22.x; workflow có bước deploy qua SSH. Mobile GitHub Actions cấu hình build APK và đưa lên Firebase App Distribution.

- [Backend CI/CD](https://github.com/henruysun2511/finora_backend/blob/main/.github/workflows/ci.yml)
- [Mobile APK Distribution](https://github.com/henruysun2511/finora/blob/main/.github/workflows/deploy-firebase.yml)

```bash
# Mobile release APK
flutter build apk --release
# Backend production build
npm run build
# Web Admin production build
npm run build
```

---

<a id="limitations"></a>
## ⚠️ Hạn chế và hướng phát triển

### Hạn chế hiện tại

- STT/OCR phụ thuộc external model service và chất lượng dữ liệu đầu vào; rule-based fallback không thay thế được mọi chức năng model.
- Các threshold là cấu hình kỹ thuật, không phải tỷ lệ chính xác thực nghiệm.
- Gateway backend đã được triển khai, nhưng cần kiểm chứng đăng ký sự kiện realtime trên từng client và khả năng chịu tải.
- Chưa có số liệu benchmark, AI evaluation hoặc coverage được kiểm chứng trong tài liệu này.
- Docker Compose hiện triển khai backend và Redis bằng host networking; PostgreSQL cấu hình riêng.

### Hướng phát triển đề xuất

- Mở rộng bộ test tích hợp/E2E, kiểm thử đồng thời và kiểm thử tải.
- Xây dựng tập dữ liệu đánh giá tiếng Việt cho NLP, STT, OCR; theo dõi phiên bản mô hình và so sánh kết quả với baseline.
- Bổ sung quan sát hệ thống, kiểm tra khôi phục dữ liệu, sao lưu và triển khai.
- Cải thiện trải nghiệm nhập liệu và xác nhận AI; mở rộng kiểm tra tương thích thiết bị.

---

<a id="screenshots"></a>
## 🖼️ Hướng dẫn bổ sung ảnh giao diện

Ảnh giao diện thật chưa được đính kèm trong lần cập nhật tài liệu. Các thẻ HTML img của bản gốc được giữ nguyên để có thể bổ sung trực tiếp tại docs/images/ mà không sửa lại đường dẫn.

~~~text
docs/
└── images/
    ├── overview.png
    ├── wallets.png
    ├── ai-text.png
    ├── ai-pending-action.png
    ├── admin-dashboard.png
    └── ... (xem đường dẫn tại từng mục)
~~~

Ảnh mobile nên có cùng tỷ lệ và kích thước; ảnh admin dùng ảnh ngang. Sử dụng dữ liệu demo, ẩn token, số điện thoại, email và thông tin tài chính thật. Các ảnh kết quả test và đánh giá AI được comment cho đến khi có số liệu thực tế.

---

<div align="center">

Made by **NHAT HUY**

</div>
