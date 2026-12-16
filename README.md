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
- [🐳 Docker & CI/CD](#devops)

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

---

<a id="reports"></a>
## 📈 Báo cáo và phân tích tài chính

Dashboard tổng hợp số liệu dòng tiền, cơ cấu danh mục, sức khỏe ngân sách, nợ, lịch và tài sản ròng qua các endpoint nghiệp vụ. Module Financial Insights hỗ trợ phân tích và tư vấn theo dữ liệu tài chính.

<div align="center">
  <img src="docs/images/dashboard.png" alt="Dashboard tài chính" width="29%">
  <img src="docs/images/cashflow-report.png" alt="Báo cáo dòng tiền" width="29%">
  <img src="docs/images/category-report.png" alt="Báo cáo theo danh mục" width="29%">
</div>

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

<div align="center">

Made by **NHAT HUY**

</div>
