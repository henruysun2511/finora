# SƠ ĐỒ MỐI LIÊN HỆ GIỮA CÁC MODULE FINORA

Các sơ đồ được đối chiếu với cấu trúc module và các luồng tích hợp trong `finora_be`. Sơ đồ tổng quan chọn các quan hệ chính để dễ đọc, không liệt kê mọi import hoặc quan hệ bảng dữ liệu.

Quy ước: **`A --> B` là A sử dụng chức năng/dữ liệu của B**. Ở sơ đồ sự kiện, mũi tên nét đứt thể hiện chiều phát sự kiện/thông báo và có nhãn riêng. Các phần tử trong cùng một nhóm chỉ được gom theo chức năng, không mặc định có quan hệ kế thừa hoặc gọi lẫn nhau.

## 1. Tổng quan các module nghiệp vụ

```mermaid
flowchart LR
    subgraph IDENTITY [Danh tính và cấu hình]
        AUTH[Auth - Đăng nhập]
        USER[Users - Người dùng]
        RBAC[Authorization - Phân quyền]
        SETTINGS[Settings - Cài đặt và PIN]
    end

    subgraph FINANCE [Quản lý tài chính]
        WALLET[Wallets - Ví cá nhân và ví chung]
        ACCOUNT[Accounts - Tài khoản và số dư]
        CATEGORY[Categories - Danh mục]
        TX[Transactions - Thu chi]
        TRANSFER[Transfers - Chuyển tiền]
        FX[Exchange Rates - Tỷ giá]
        BUDGET[Budgets - Ngân sách]
        RECUR[Recurring Transactions - Định kỳ]
        LOAN[Loans - Vay và nợ]
    end

    subgraph SOCIAL [Tương tác với bạn bè]
        FRIEND[Friends - Bạn bè]
        SPLIT[Split Expenses - Chia giao dịch]
        FEED[Feed - Bảng tin]
        MSG[Messages - Tin nhắn]
    end

    subgraph INTELLIGENCE [Tổng hợp và trợ lý]
        DASH[Dashboards - Tổng quan và báo cáo]
        AI[AI Chat - Chatbot và bản nháp]
        MASCOT[Mascots - Linh vật]
        INSIGHT[Financial Insights - Phân tích tài chính]
    end

    subgraph SHARED [Chức năng dùng chung]
        NOTIFY[Notifications - Thông báo]
        AUDIT[Audit Logs - Nhật ký]
    end

    AUTH --> USER
    AUTH --> RBAC
    ACCOUNT --> WALLET
    ACCOUNT --> SETTINGS
    TX --> ACCOUNT
    TX --> CATEGORY
    TX --> BUDGET
    TX --> AUDIT
    TRANSFER --> ACCOUNT
    TRANSFER --> FX
    TRANSFER --> SETTINGS
    BUDGET --> WALLET
    BUDGET --> CATEGORY
    BUDGET --> FX
    BUDGET --> NOTIFY
    RECUR --> TX
    RECUR --> NOTIFY
    LOAN --> ACCOUNT
    LOAN --> TX
    LOAN --> NOTIFY
    SPLIT --> TX
    SPLIT --> FRIEND
    SPLIT -->|Tạo Loan trực tiếp khi chốt| LOAN
    SPLIT --> NOTIFY
    FEED --> TX
    FEED --> FRIEND
    MSG --> FRIEND
    MSG --> TX
    MSG --> NOTIFY
    FRIEND --> NOTIFY
    DASH --> WALLET
    DASH --> TX
    AI --> TX
    AI --> DASH
    AI --> MASCOT
    AI --> SETTINGS
    INSIGHT --> AI
    INSIGHT --> TX
    INSIGHT --> BUDGET
    MASCOT --> NOTIFY
    NOTIFY --> SETTINGS

    classDef money fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    classDef social fill:#dcfce7,stroke:#16a34a,color:#14532d
    classDef intelligence fill:#f3e8ff,stroke:#9333ea,color:#581c87
    class TX,TRANSFER,ACCOUNT,WALLET,CATEGORY,FX,BUDGET,RECUR,LOAN money
    class FRIEND,SPLIT,FEED,MSG social
    class DASH,AI,MASCOT,INSIGHT intelligence
```

JWT và permission động được đăng ký qua guard toàn cục tại AppModule, áp dụng cho các route tương ứng. Không vẽ một mũi tên từ từng module đến Auth/Authorization để tránh làm rối sơ đồ.

Quan hệ Split Expenses → Loans là quan hệ nghiệp vụ/dữ liệu: code chốt phiên hiện tạo Entity Loan bằng `EntityManager`, không import LoansModule để gọi `LoansService.createLoan`.

## 2. Quan hệ trong các luồng tài chính chính

```mermaid
flowchart TD
    AI[AI Chat] -->|Người dùng xác nhận pending action| TX[Transactions]
    RECUR[Recurring Transactions] -->|Đến kỳ, tạo giao dịch| TX
    SPLIT[Split Expenses] -->|Đọc khoản chi gốc| TX
    SPLIT -->|Chốt đồng thuận, tạo phải thu không đổi số dư| LOAN[Loans]
    LOAN -->|Ghi nhận dòng tiền từ nghiệp vụ vay hoặc thu trả nợ| TX
    LOAN -->|Điều chỉnh tiền theo nghiệp vụ nguồn| ACCOUNT[Accounts]
    TX -->|Tạo thu chi: cộng, trừ hoặc hoàn tác| ACCOUNT
    TX -->|Đồng bộ ảnh hưởng cũ và mới| BUDGET[Budgets]
    TX -->|Kiểm tra loại danh mục| CATEGORY[Categories]
    ACCOUNT -->|Kiểm tra quyền và phạm vi ví| WALLET[Wallets]
    TRANSFER[Transfers] -->|Khóa và cập nhật nguồn, đích, tài khoản phí| ACCOUNT
    TRANSFER -->|Quy đổi tiền nhận| FX[Exchange Rates]
    BUDGET -->|Quy đổi khi tính ngân sách| FX
    DASH[Dashboards] -->|Truy vấn và tổng hợp dữ liệu tài chính| DATA[(Dữ liệu ví, tài khoản, giao dịch và các bảng liên quan)]
    INSIGHT[Financial Insights] -->|Đọc lịch sử giao dịch| TX
    INSIGHT -->|Đọc tình hình ngân sách| BUDGET
    INSIGHT -->|Sử dụng dịch vụ AI hỗ trợ phân tích| AI
```

Các ranh giới cần giữ:

- **Accounts** chịu trách nhiệm cập nhật số dư; **Wallets** xác định phạm vi và quyền trên ví.
- **Transactions** là sổ thu chi; **Transfers** lưu chuyển nội bộ riêng, không tự tạo hai khoản thu/chi độc lập.
- **Chốt chia tiền** tạo công nợ phải thu, không trừ tiền bạn bè hoặc trừ lại khoản chi đã thanh toán.
- Trong luồng vay/nợ, module nguồn có thể đã cập nhật số dư rồi gọi tạo Transaction đồng bộ. Không cộng/trừ tiền lần nữa chỉ vì có bản ghi giao dịch.
- Dashboard có repository truy vấn dữ liệu tổng hợp; mũi tên đọc dữ liệu không biểu thị mọi phép tổng hợp đều gọi TransactionsService.

## 3. Quan hệ thông báo và sự kiện realtime

```mermaid
flowchart LR
    subgraph PRODUCERS [Module phát sinh thay đổi]
        TX[Transactions]
        TRANSFER[Transfers]
        ACCOUNT[Accounts]
        LOAN[Loans]
        SPLIT[Split Expenses]
        BUDGET[Budgets]
        RECUR[Recurring Transactions]
        FRIEND[Friends]
        FEED[Feed]
        MSG[Messages]
    end

    TX -.->|wallet.balance_updated| WALLET[WalletsService và WalletGateway]
    TRANSFER -.->|wallet.balance_updated| WALLET
    TX -.->|net_worth.changed| MASCOT[Mascots]
    TRANSFER -.->|net_worth.changed| MASCOT
    ACCOUNT -.->|net_worth.changed| MASCOT
    LOAN -.->|net_worth.changed| MASCOT
    WALLET -.->|Socket.IO: wallet:balance_updated| CLIENT[Client được phép]

    SPLIT --> NOTIFY[Notifications]
    BUDGET --> NOTIFY
    RECUR --> NOTIFY
    FRIEND --> NOTIFY
    FEED --> NOTIFY
    MSG --> NOTIFY
    LOAN --> NOTIFY
    MASCOT --> NOTIFY
    NOTIFY -->|Lọc theo tùy chọn người nhận| SETTINGS[Settings]
    NOTIFY -.->|Socket.IO: notification:received| CLIENT
    MSG -.->|Socket.IO tin nhắn qua MessagesGateway| CLIENT
```

`wallet.balance_updated` là sự kiện nội bộ EventEmitter2; `wallet:balance_updated` là sự kiện Socket.IO ra client. Hai tên này không thay thế nhau.

Module chia tiền hiện thông báo qua Notifications, chưa có gateway phiên chia riêng. Nhận thông báo không tự chứng minh mọi màn hình client đã tải lại. EventEmitter2 không phải queue bền vững; client kết nối lại cần lấy trạng thái mới nhất từ backend.

## 4. Quan hệ với hạ tầng kỹ thuật

```mermaid
flowchart LR
    subgraph DOMAIN [Module sử dụng]
        FINANCE[Accounts, Transactions, Transfers, Loans, Split Expenses]
        FX[Exchange Rates]
        AUTH[Auth]
        SETTINGS[Settings]
        AI[AI Chat]
        RECUR[Recurring Transactions]
        BUDGET[Budgets]
        GATEWAY[Wallets, Notifications, Messages]
    end

    FINANCE -->|TypeORM, transaction và khóa theo từng nghiệp vụ| PG[(PostgreSQL)]
    FX -->|Cache bảng tỷ giá theo base| REDIS[(Redis)]
    FX -->|Dự phòng theo tiến trình| MEMORY[Local Map]
    FX -->|Fetch có timeout| RATE[Nguồn tỷ giá bên ngoài]
    AUTH -->|Dữ liệu xác thực theo luồng Auth| REDIS
    SETTINGS -->|Thử sai và khóa PIN| REDIS
    AI -->|Ảnh và media| CLOUD[Cloudinary]
    AI -->|Xử lý ngôn ngữ, OCR và giọng nói theo cấu hình| MODEL[ModelGateway và các dịch vụ AI]
    RECUR -->|Quét lịch đến hạn| CRON[NestJS Schedule]
    BUDGET -->|Chuyển chu kỳ ngân sách| CRON
    AI -->|Dọn pending action hết hạn| CRON
    GATEWAY -->|Kết nối realtime| SOCKET[Socket.IO]
    SOCKET -.-> CLIENT[Mobile và web client]
```

Hạ tầng PostgreSQL, Redis, Schedule và EventEmitter được đăng ký từ InfrastructuresModule. Không có nghĩa mỗi module đều dùng toàn bộ các công nghệ này. Khóa tiền đang dựa vào PostgreSQL; Redis cache tỷ giá không thay thế khóa số dư.

## 5. Mã nguồn tham chiếu

- `finora_be/src/app.module.ts`: Đăng ký các module và guard toàn cục.
- `finora_be/src/modules/*/*.module.ts`: Phụ thuộc NestJS giữa các module.
- `finora_be/src/modules/transactions/transactions.service.ts`: Ghi thu chi, số dư, ngân sách và sự kiện.
- `finora_be/src/modules/transfers/transfers.service.ts`: Chuyển tiền, tỷ giá, PIN và sự kiện.
- `finora_be/src/modules/split-expenses/split-expenses.service.ts`: Chia giao dịch và tạo Loan khi chốt.
- `finora_be/src/modules/loans/loans.service.ts`: Ghi nhận vay/nợ, thanh toán và Transaction đồng bộ.
- `finora_be/src/modules/wallets/wallets.service.ts`: Listener cập nhật số dư ví.
- `finora_be/src/modules/notifications/notifications.service.ts`: Lưu và phát thông báo.
- `finora_be/src/infrastructures/infrastructures.module.ts`: Hạ tầng dùng chung.

Tài liệu nghiệp vụ liên quan: [Thu chi](nghiep-vu-va-ke-hoach-module-giao-dich-thu-chi.md), [Chia giao dịch](nghiep-vu-va-ke-hoach-module-chia-giao-dich-ban-be.md), [Chuyển tiền và tỷ giá](nghiep-vu-va-ke-hoach-module-chuyen-tien-va-ty-gia.md).
