# TÀI LIỆU NGHIỆP VỤ & KẾ HOẠCH TRIỂN KHAI MODULE QUẢN LÝ GIAO DỊCH THU CHI (TRANSACTIONS)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò

Module **Quản lý giao dịch thu chi** là sổ ghi nhận dòng tiền thực tế của FINORA, cho phép người dùng:

1. Ghi nhận khoản thu (`INCOME`) hoặc khoản chi (`EXPENSE`) vào một tài khoản tài chính.
2. Xem lịch sử theo ngày/tháng, lọc theo ví, tài khoản, danh mục, loại giao dịch và thời gian.
3. Chỉnh sửa hoặc xóa giao dịch, đồng thời điều chỉnh số dư và ngân sách liên quan.
4. Đính kèm ảnh hóa đơn/khoảnh khắc, ghi chú và địa điểm để tra cứu.
5. Tiếp nhận giao dịch từ nhập tay, AI, giọng nói, quét hóa đơn và lịch định kỳ qua cùng nguyên tắc ghi sổ.
6. Cung cấp dữ liệu cho Dashboard, Báo cáo, Ngân sách, Bảng tin và các nghiệp vụ tài chính liên quan.

### 1.2. Phạm vi & Quan hệ với Chuyển tiền

- `Wallet` là phạm vi quản lý; `Account` là nơi lưu số dư; `Transaction` gắn trực tiếp với `accountId`. Ví được xác định thông qua tài khoản, không nhận `walletId` trong body tạo giao dịch.
- `transactions` hiện chỉ hỗ trợ `INCOME` và `EXPENSE`.
- Tab **Chuyển tiền** trên form dùng `POST /api/v1/transfers`, thuộc module riêng. Không gửi `TRANSFER` vào API thu chi, không giả lập chuyển nội bộ bằng hai khoản thu/chi độc lập.
- Quy đổi ngoại tệ, lịch lặp, chia tiền và thanh toán vay/nợ thuộc module tương ứng; tài liệu này mô tả ranh giới tích hợp.

---

## 2. QUY TẮC NGHIỆP VỤ CHI TIẾT (BUSINESS RULES)

### 2.1. Dữ liệu đầu vào & Danh mục

| Trường | Ràng buộc / Ý nghĩa |
| :--- | :--- |
| `accountId` | Bắt buộc UUID v4; tài khoản tồn tại, chưa lưu trữ, người gọi có quyền ghi |
| `categoryId` | Bắt buộc UUID v4; danh mục truy cập được và khớp loại thu/chi |
| `type` | `INCOME` hoặc `EXPENSE`; DTO chuẩn hóa chuỗi thành chữ hoa |
| `amount` | Tối thiểu `0.01`, tối đa 2 chữ số thập phân; lưu số dương, dấu tác động xác định bởi `type` |
| `currency` | Backend lấy từ tài khoản; client không tự quyết định trong body tạo |
| `name` | Tùy chọn, tối đa 200 ký tự; khi tạo sẽ trim và có tên thay thế nếu trống |
| `transactionDate` | Tùy chọn, mặc định hiện tại; biểu thị ngày phát sinh, khác ngày tạo bản ghi |
| `note` | Ghi chú tùy chọn |
| `locationName` | Tùy chọn, tối đa 255 ký tự |
| `latitude`, `longitude` | Tọa độ tùy chọn; DTO hiện kiểm tra kiểu số |
| `photoUrl` | Tùy chọn, tối đa 500 ký tự |
| `photoType` | `RECEIPT` hoặc `MOMENT`; khi tạo có URL và không chỉ định thì mặc định `RECEIPT` |
| `receiptId` | UUID v4 tùy chọn, liên kết hóa đơn đã quét; khác với việc chỉ đính kèm ảnh |
| `source` | Mặc định `MANUAL`; các giá trị tại mục 2.5 |
| `visibility` | `PRIVATE` hoặc `FRIENDS`; API mặc định `PRIVATE` |
| `amountHidden` | Boolean, mặc định `false`; điều khiển hiển thị số tiền khi chia sẻ |
| `excludeFromReport` | Boolean, mặc định `false`; loại khỏi báo cáo, không hủy tác động lên số dư |

Tên thay thế khi tạo: ghi chú đã trim, cắt tối đa 100 ký tự → tên danh mục → `Khoản thu`/`Khoản chi`. Tên người dùng nhập có ưu tiên cao nhất.

**Cần hoàn thiện**:

- Chặn số tiền vượt sức chứa `decimal(15,2)` và số không hữu hạn; chuẩn hóa phép tính tiền để tránh sai số.
- Kiểm tra ngày hợp lệ sau chuyển đổi, khoảng ngày có thứ tự, tọa độ đúng miền giá trị.
- Xác thực `receiptId` thuộc phạm vi được phép và phù hợp tài khoản ghi nhận. Chỉ kiểm tra UUID chưa đủ.
- Không cho client sửa tùy ý nguồn hoặc liên kết do hệ thống sinh nếu trái luồng nghiệp vụ.
- Chốt quy tắc ngày tương lai: API hiện chưa thể hiện ràng buộc cấm. Đề xuất khoản dự kiến dùng lịch định kỳ/bản nháp, không ghi số dư trước khi phát sinh.

### 2.2. Công thức Số dư & Hoàn tác

Gọi `E(t)` là tác động của giao dịch: `+amount` với `INCOME`, `-amount` với `EXPENSE`.

| Thao tác | Công thức |
| :--- | :--- |
| Tạo | `balanceAfter = balanceBefore + E(new)` |
| Sửa trên cùng tài khoản | `balanceAfter = balanceBefore - E(old) + E(new)` |
| Đổi tài khoản | `oldBalanceAfter = oldBalanceBefore - E(old)`; `newBalanceAfter = newBalanceBefore + E(new)` |
| Xóa | `balanceAfter = balanceBefore - E(old)` |

- Code thu chi hiện chặn số dư âm; không suy diễn có hạn mức thấu chi từ mô tả Swagger.
- Xóa khoản chi hoàn tiền; xóa khoản thu thu hồi tiền. Nếu khoản thu đã được sử dụng và số dư không đủ để thu hồi, thao tác bị từ chối.
- Khi sửa cùng tài khoản, kiểm tra số dư cuối sau bù trừ. Không yêu cầu hoàn tác trung gian nếu kết quả cuối vẫn hợp lệ.
- Ví dụ tài khoản còn 500.000đ, sửa khoản chi từ 100.000đ thành 150.000đ: số dư mới là 450.000đ.
- Số dư, giao dịch và ảnh hưởng ngân sách phải cập nhật trong cùng transaction DB; lỗi ở bất kỳ bước nào phải rollback toàn bộ.

### 2.3. Phân quyền & Quyền riêng tư

Hai tầng kiểm tra độc lập:

1. Quyền hệ thống động: `TRANSACTIONS_CREATE`, `TRANSACTIONS_READ`, `TRANSACTIONS_UPDATE`, `TRANSACTIONS_DELETE`.
2. Quyền trên ví chứa tài khoản: `OWNER`/`EDITOR` được ghi; `VIEWER` chỉ đọc. Khi đổi tài khoản phải có quyền ghi trên cả tài khoản cũ và mới.

Danh sách và chi tiết giao dịch lấy theo tập tài khoản được truy cập, không chỉ theo `createdBy`. Do đó thành viên có quyền ghi ví có thể sửa/xóa giao dịch trong phạm vi ví theo kiểm tra hiện tại.

- `visibility = PRIVATE`: Không chia sẻ lên Feed; không đồng nghĩa ẩn khỏi thành viên được phép xem sổ ví.
- `visibility = FRIENDS`: Đủ điều kiện chia sẻ theo luật của Feed, không cấp quyền sửa sổ giao dịch cho bạn bè.
- `amountHidden`: Phải được xử lý tại DTO chia sẻ, không chỉ che ở UI. Mapper giao dịch hiện trả số tiền cho người có quyền đọc tài khoản; không dùng DTO này trực tiếp làm DTO Feed.
- Sự kiện realtime và thông báo phải tuân theo cùng phạm vi dữ liệu; không phát thông tin nhạy cảm tới phòng không được phép.

### 2.4. Ảnh đính kèm & Hóa đơn OCR

```text
Chụp / Chọn ảnh → Upload → Nhận URL → Xem trước trên form
                                      │
                                      └→ Bấm Lưu → POST/PUT giao dịch
```

- Upload ảnh không tự tạo khoản thu/chi và không đổi số dư.
- API hỗ trợ upload hiện có: `POST /api/v1/cloudinary/upload`, multipart gồm `file`, tùy chọn `folder` (ví dụ `finora/receipts`); dùng URL trả về làm `photoUrl`.
- Đính kèm ảnh không đồng nghĩa đã OCR. `receiptId` tham chiếu dữ liệu quét riêng (cửa hàng, tổng tiền, thuế, tip, dữ liệu OCR).
- Khi tải ảnh, giữ dữ liệu form và khóa thao tác lưu phụ thuộc ảnh cho tới khi upload kết thúc. Lỗi upload phải cho thử lại/gỡ ảnh và thông báo rõ.
- Khung ảnh có kích thước giới hạn, các nút có thể xuống dòng trên màn hình hẹp; mở ảnh lớn trong hộp xem có thể thu phóng.
- Không lưu data URI/base64 vào `photoUrl`: trường này giới hạn 500 ký tự. Base64 chỉ có thể dùng để xem trước cục bộ.

**Cần hoàn thiện**: Mobile hiện có fallback base64 khi không nhận được URL upload; khi sửa lại chỉ gửi `photoUrl` nếu khác null, khiến gỡ ảnh có thể không được lưu. Cần quy ước rõ: bỏ qua trường = giữ nguyên; gửi `null` = gỡ. Nếu ảnh hiển thị lấy từ `receipt.imageUrl`, cần xử lý riêng liên kết hóa đơn để không tiếp tục hiện ảnh cũ. `UpdateTransactionDto` kế thừa `receiptId`, nhưng Service hiện chưa cập nhật trường này; không coi việc đổi/gỡ liên kết OCR là đã hỗ trợ.

### 2.5. Nguồn phát sinh & Trạng thái

| Nhóm | Giá trị hiện có | Quy tắc |
| :--- | :--- | :--- |
| Nguồn | `MANUAL`, `CHAT_TEXT`, `VOICE`, `RECEIPT_SCAN`, `BANK_NOTIFICATION`, `RECURRING` | Enum thể hiện nguồn; sự tồn tại của enum không chứng minh mọi luồng đã triển khai |
| Trạng thái | `PENDING_CONFIRMATION`, `CONFIRMED`, `REJECTED` | API tạo thu chi hiện gán `CONFIRMED`; không có API đổi trạng thái trong Controller này |
| Liên kết | `receiptId`, `chatMessageId`, `recurringTransactionId` | Truy vết nghiệp vụ nguồn; không để client tự gán mọi liên kết |

AI/giọng nói/OCR cần bước người dùng xác nhận trước ghi sổ. Bản nháp chưa xác nhận không cộng/trừ tiền. Lịch định kỳ chỉ sinh giao dịch một lần cho một kỳ; sửa giao dịch đã sinh không tự sửa quy tắc lặp.

### 2.6. Ngân sách, Báo cáo & Tiền tệ

- Ngân sách nhận ảnh hưởng cũ/mới theo ví, danh mục, loại, số tiền, tiền tệ và ngày phát sinh.
- Đổi danh mục hoặc ngày phát sinh phải chuyển ảnh hưởng sang ngân sách/chu kỳ tương ứng dù số dư tài khoản không đổi.
- `excludeFromReport` không làm mất khoản chi trong lịch sử và không hoàn tiền. Tác động ngân sách cần tuân theo quy tắc riêng của Ngân sách; không mặc định bỏ ngân sách chỉ vì bật cờ báo cáo.
- `daily-grid` hiện cộng các giao dịch trả về và chưa lọc cờ `excludeFromReport`. Đây là tổng dòng tiền của sổ, cần phân biệt với thống kê báo cáo loại trừ.
- `daily-grid` hiện chưa phân nhóm/quy đổi theo tiền tệ. **Cần hoàn thiện** trước khi dùng tổng tiền đa tài khoản khác đồng tiền; không cộng trực tiếp VND và USD.
- Khi đổi tài khoản khác đồng tiền, Service hiện đổi `currency` theo tài khoản đích mà không quy đổi `amount`. **Đề xuất** chặn thao tác này trong sửa thu chi; chuyển tiền/quy đổi thực hiện qua module chuyên biệt.
- `fee` có trong Entity và form mobile, nhưng DTO tạo/sửa thu chi hiện không khai báo. Không coi phí thu chi là đã được tính vào số dư; cần chốt hợp đồng trước khi mở chức năng này.

### 2.7. Đồng thời, Xóa mềm & Thời gian

- Khóa tài khoản bằng `SELECT FOR UPDATE`; khi đổi hai tài khoản khóa theo thứ tự ID nhất quán để giảm deadlock.
- **Cần hoàn thiện** khóa/kiểm soát phiên bản bản ghi giao dịch trong transaction sửa/xóa, đọc lại dữ liệu mới nhất. Chỉ khóa tài khoản chưa ngăn hai request cùng hoàn tác một giao dịch.
- Xóa mềm qua `deletedAt`; loại khỏi danh sách, chi tiết và tổng hợp thông thường. Chưa có API khôi phục trong phạm vi tài liệu.
- **Đề xuất** chống gửi trùng phía server bằng khóa idempotency; nút loading phía client chỉ giảm bấm lặp, không giải quyết retry mạng.
- Thời điểm lưu theo UTC, hiển thị theo múi giờ người dùng. Hiện `daily-grid` gom ngày bằng UTC; cần thống nhất nghiệp vụ ngày địa phương trước khi sửa.
- Ví dụ 00:30 ngày 15/12 ở UTC+7 là 17:30 ngày 14/12 UTC; không để giao dịch xuất hiện sai ngày trên lịch mobile.

---

## 3. BẢNG TỔNG HỢP NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Ngoại lệ / Tình huống | HTTP | Hành vi mong đợi |
| :--- | :---: | :--- |
| `TransactionNotFoundException` | 404 | Giao dịch không tồn tại hoặc đã xóa |
| `TransactionAccessDeniedException` | 403 | Không được đọc/thao tác giao dịch hoặc hóa đơn |
| `ReceiptNotFoundException` | 404 | Không tìm thấy hóa đơn |
| `AccountNotFoundException` | 404 | Không tìm thấy tài khoản |
| `AccountArchivedException` | 409 | Không ghi sổ vào tài khoản đã lưu trữ |
| `AccountInsufficientBalanceException` | 422 | Từ chối tạo/sửa/xóa khiến số dư âm |
| Danh mục không hợp lệ/không khớp loại | Theo exception của Categories | Không ghi sổ, hiển thị lỗi phù hợp |
| JWT thiếu/hết hạn | 401 | Yêu cầu đăng nhập lại |
| Thiếu permission/quyền ví | 403 | Không thay đổi dữ liệu |
| DTO sai UUID, số tiền, độ dài, enum | 400 | Trả thông báo validation |
| Upload ảnh lỗi | Theo API upload | Giữ dữ liệu form, cho thử lại |
| Ngày/khoảng ngày/tiền tệ không hợp lệ | Đề xuất 400 | Cần bổ sung validation nghiệp vụ |
| Xung đột phiên bản giao dịch | Đề xuất 409 nếu dùng optimistic locking | Yêu cầu tải lại dữ liệu mới nhất |

Không tự tạo tên exception hoặc mã lỗi “đã có” cho các mục đề xuất. Thống nhất mã lỗi với module sở hữu và bộ lọc exception chung khi triển khai.

---

## 4. LUỒNG TÍCH HỢP LIÊN MODULE (CROSS-MODULE INTEGRATION)

```text
Form / AI đã xác nhận / Lịch định kỳ / Nghiệp vụ nguồn
                            │
                            ▼
                    Kiểm tra quyền & dữ liệu
                            │
                   Một transaction DB
              ┌─────────────┼─────────────────┐
              ▼             ▼                 ▼
         Số dư Account   Transaction      Budget periods
              └─────────────┼─────────────────┘
                            ▼
                          COMMIT
                            │
             ┌──────────────┼───────────────────┐
             ▼              ▼                   ▼
       Audit / truy vết   Realtime         Làm mới client
```

| Module | Trách nhiệm & Ràng buộc |
| :--- | :--- |
| Accounts / Wallets | Kiểm tra quyền, tài khoản lưu trữ, khóa/cập nhật số dư; không lưu số dư độc lập tại Transaction |
| Categories | Kiểm tra danh mục và loại thu/chi; form đổi loại cần chọn lại danh mục phù hợp |
| Budgets | Đồng bộ ảnh hưởng cũ/mới bằng cùng manager; phát cảnh báo sau commit |
| Dashboard / Reports | Làm mới thống kê sau thay đổi; nhất quán ngày, tiền tệ và `excludeFromReport` |
| AI Chatbot / OCR | Bản nháp → kiểm tra/chỉnh → xác nhận → ghi sổ một lần; không ghi tiền chỉ vì upload hoặc nhận diện xong |
| Recurring Transactions | Gọi luồng tạo chung và gắn `recurringTransactionId`; chống sinh trùng theo kỳ |
| Loans / Split Expenses | Dùng chung transaction DB; xác định nơi cập nhật số dư để tránh trừ/cộng hai lần; bảo vệ liên kết khi sửa/xóa |
| Feed / Friends | Chỉ chia sẻ khi đủ điều kiện; lọc/ẩn dữ liệu ở server; đổi quyền riêng tư phải làm mới Feed |
| Audit Logs | Ghi CREATE/UPDATE/DELETE, người thao tác, dữ liệu trước/sau và metadata request theo cơ chế chuẩn |
| Notifications / Realtime | Chỉ phát sau commit, đúng người nhận; lỗi thông báo không làm client hiểu giao dịch đã commit là thất bại |

**Lưu ý hiện trạng tích hợp**:

- Service phát sự kiện nội bộ `EVENT_NET_WORTH_CHANGED`, `EVENT_WALLET_BALANCE_UPDATED`. Đã có listener ở MascotsService và WalletsService; WalletsService chuyển sự kiện số dư sang Socket.IO. Vẫn cần kiểm thử client và các trường hợp cập nhật để xác nhận đồng bộ đủ màn hình.
- `createSyncTransaction` chủ yếu tạo bản ghi đồng bộ, không tự chạy đầy đủ luồng điều chỉnh số dư/ngân sách như `createTransaction`; module gọi phải chịu trách nhiệm rõ ràng.
- Audit hiện được ghi thủ công trong Service. Theo hướng dẫn hiện hành tại `finora_be/AGENTS.md`, kế hoạch cần chuyển endpoint thay đổi dữ liệu sang `@Auditable(...)` tại Controller và loại bỏ ghi trùng; vẫn phải có cách truy vết cho tác vụ nội bộ/định kỳ không đi qua HTTP.
- Sau tạo/sửa/xóa, mobile cần làm mới danh sách, chi tiết, số dư tài khoản/ví, lịch Dashboard và ngân sách liên quan. Chỉ cập nhật form chưa đủ.

---

### 4.1. Sơ đồ Thêm giao dịch

Các sơ đồ sau mô tả luồng nghiệp vụ cần bảo đảm cho API thu chi trực tiếp. Bước ghi **cần bổ sung** chưa được xem là đã triển khai. Với luồng nhận `EntityManager` bên ngoài, bên gọi phải chịu trách nhiệm commit và hậu xử lý sau commit.

```mermaid
flowchart TD
    A([Mở form thêm giao dịch]) --> B[Chọn Thu nhập hoặc Chi tiêu]
    B --> C[Nhập số tiền, tài khoản, danh mục và thông tin bổ sung]
    C --> D{Có đính kèm ảnh?}
    D -->|Có| E[Upload ảnh lên Cloudinary]
    E --> F{Nhận URL thành công?}
    F -->|Không| G[Giữ dữ liệu form, cho thử lại hoặc gỡ ảnh]
    G --> D
    F -->|Có| H[Lưu URL vào form và hiển thị preview]
    D -->|Không| I[Người dùng bấm Lưu]
    H --> I
    I --> J[POST /api/v1/transactions]
    J --> K{JWT, permission, quyền ghi và dữ liệu hợp lệ?}
    K -->|Không| L[Trả lỗi, giữ form để chỉnh sửa]
    K -->|Có| M[Bắt đầu transaction DB]
    subgraph TX_CREATE [Cùng một transaction DB]
        M --> N[Khóa tài khoản bằng SELECT FOR UPDATE]
        N --> O{Tài khoản hợp lệ và đủ số dư nếu chi?}
        O -->|Có| P[Cộng tiền thu hoặc trừ tiền chi]
        P --> Q[Lưu Transaction trạng thái CONFIRMED]
        Q --> R[Đồng bộ ảnh hưởng ngân sách mới]
        R --> S{Các bước ghi thành công?}
        S -->|Có| T[COMMIT]
        O -->|Không| U[ROLLBACK]
        S -->|Không| U
    end
    U --> L
    T --> V[Hậu xử lý: audit, cảnh báo và sự kiện số dư]
    V --> W[Trả 201 và dữ liệu giao dịch]
    W --> X([Hiển thị thành công, làm mới danh sách và số dư])
```

Ảnh đã upload chưa làm phát sinh giao dịch. Nếu chưa bấm Lưu hoặc ghi sổ thất bại, tài khoản không bị cộng/trừ tiền. Lỗi hậu xử lý sau commit phải được xử lý riêng, không đưa vào nhánh rollback hoặc khuyến khích gửi lại giao dịch đã lưu.

### 4.2. Sơ đồ Sửa giao dịch

```mermaid
flowchart TD
    A([Mở chi tiết và chọn Chỉnh sửa]) --> B[Nạp dữ liệu cũ vào form]
    B --> C[Chỉnh số tiền, loại, tài khoản, danh mục, ngày hoặc nội dung]
    C --> D[Nếu đổi ảnh: upload và nhận URL trước khi lưu]
    D --> E[PUT /api/v1/transactions/:id]
    E --> F{Giao dịch tồn tại, đủ quyền ghi và dữ liệu hợp lệ?}
    F -->|Không| G[Trả lỗi, giữ dữ liệu đang chỉnh]
    F -->|Có| H[Bắt đầu transaction DB]
    subgraph TX_UPDATE [Cùng một transaction DB]
        H --> I[Đọc lại và khóa hoặc kiểm soát phiên bản giao dịch - cần bổ sung]
        I --> J{Đổi số tiền, loại hoặc tài khoản?}
        J -->|Không| K[Giữ nguyên số dư]
        J -->|Có| L{Cùng tài khoản?}
        L -->|Có| M[Khóa tài khoản, tính bù trừ tác động cũ và mới]
        L -->|Không| N[Khóa hai tài khoản theo thứ tự ID]
        N --> O[Hoàn tác ở tài khoản cũ, áp dụng ở tài khoản mới]
        M --> P{Tài khoản hợp lệ và số dư cuối hợp lệ?}
        O --> P
        P -->|Có| Q[Lưu thông tin giao dịch mới]
        K --> Q
        Q --> R[Gỡ ảnh hưởng ngân sách cũ, áp dụng ảnh hưởng mới]
        R --> S{Các bước ghi thành công?}
        S -->|Có| T[COMMIT]
        P -->|Không| U[ROLLBACK]
        S -->|Không| U
    end
    U --> G
    T --> V[Hậu xử lý: audit và cảnh báo; phát sự kiện số dư nếu bị tác động]
    V --> W[Trả 200 và giao dịch cập nhật]
    W --> X([Làm mới chi tiết, danh sách, số dư và ngân sách liên quan])
```

Đổi ngày hoặc danh mục vẫn phải cập nhật ngân sách, dù đi qua nhánh giữ nguyên số dư. Khóa/kiểm soát phiên bản giao dịch phải phát hiện cả trường hợp bản ghi vừa bị request khác sửa/xóa và kết thúc bằng rollback/lỗi xung đột. Luồng gỡ ảnh/null, liên kết OCR và chuyển tài khoản khác đồng tiền cần hoàn thiện theo mục 2.

### 4.3. Sơ đồ Xóa giao dịch

```mermaid
flowchart TD
    A([Chọn Xóa giao dịch]) --> B{Người dùng xác nhận?}
    B -->|Không| C([Giữ nguyên giao dịch])
    B -->|Có| D[DELETE /api/v1/transactions/:id]
    D --> E{Giao dịch tồn tại và có quyền ghi?}
    E -->|Không| F[Trả lỗi, không đổi dữ liệu]
    E -->|Có| G[Bắt đầu transaction DB]
    subgraph TX_DELETE [Cùng một transaction DB]
        G --> H[Đọc lại và khóa hoặc kiểm soát phiên bản giao dịch - cần bổ sung]
        H --> I[Khóa tài khoản bằng SELECT FOR UPDATE]
        I --> J{Loại giao dịch cũ?}
        J -->|EXPENSE| K[Hoàn lại số tiền đã chi]
        J -->|INCOME| L{Đủ số dư để thu hồi khoản thu?}
        L -->|Có| M[Trừ số tiền đã thu]
        L -->|Không| N[ROLLBACK]
        K --> O[Gỡ ảnh hưởng ngân sách cũ]
        M --> O
        O --> P[Xóa mềm giao dịch bằng deletedAt]
        P --> Q{Các bước ghi thành công?}
        Q -->|Có| R[COMMIT]
        Q -->|Không| N
    end
    N --> F
    R --> S[Hậu xử lý: audit, cảnh báo và sự kiện số dư]
    S --> T[Trả 200 với data null]
    T --> U([Đóng chi tiết và làm mới dữ liệu liên quan])
```

Tài khoản không tồn tại/đã lưu trữ hoặc bản ghi đã bị request khác xóa phải dừng xử lý, không hoàn tiền thêm lần nữa. Với giao dịch có liên kết vay/nợ/chia tiền, cần bổ sung kiểm tra nghiệp vụ nguồn trước khi cho phép xóa trực tiếp. Khóa tài khoản hiện có không thay thế bước bảo vệ bản ghi giao dịch.

---

## 5. CÔNG NGHỆ SỬ DỤNG & VAI TRÒ TRONG MODULE

### 5.1. Tổng hợp phạm vi sử dụng

| Công nghệ / Cơ chế | Phạm vi thực tế | Giá trị với quản lý thu chi |
| :--- | :--- | :--- |
| NestJS, DTO validation, JWT và permission động | Trực tiếp ở API Transactions | Tổ chức Controller/Service/Repository, kiểm tra dữ liệu và quyền trước ghi sổ |
| PostgreSQL + TypeORM, transaction ACID | Trực tiếp | Ghi giao dịch, cập nhật số dư và ngân sách cùng commit/rollback |
| Pessimistic Write Lock | Trực tiếp qua AccountsService | Tuần tự hóa thay đổi cùng tài khoản, hạn chế mất cập nhật hoặc chi vượt số dư |
| EventEmitter2 | Trực tiếp phát sự kiện từ TransactionsService | Tách thông báo thay đổi số dư/tài sản khỏi nghiệp vụ ghi sổ |
| Socket.IO | Gián tiếp qua WalletsModule | Đẩy thay đổi số dư tới client trong phòng ví |
| Cloudinary + multipart upload | Tích hợp từ form qua API hạ tầng riêng | Lưu ảnh đính kèm, giao dịch chỉ giữ URL |
| Flutter Riverpod | Trực tiếp trên mobile | Quản lý form, trạng thái tải và làm mới dữ liệu sau thao tác |
| Cron job với `@nestjs/schedule` | Module liên quan: Recurring Transactions và Budgets | Sinh giao dịch đến hạn, chuyển chu kỳ ngân sách; CRUD thu chi không chờ cron |
| Redis / ioredis | Hạ tầng dùng ở module khác; chưa thấy Transactions truy cập trực tiếp | Không phải nơi lưu số dư hoặc cơ chế khóa của luồng CRUD hiện tại |
| Queue bền vững như Bull/BullMQ | Chưa thấy producer/consumer trong module Transactions | Chưa có cơ chế retry/lưu job bền vững cho hậu xử lý giao dịch |

### 5.2. PostgreSQL + TypeORM: Toàn vẹn số dư bằng ACID và khóa dòng

`DataSource.transaction(...)` cấp một `EntityManager` dùng chung cho các bước ghi. Nếu lưu giao dịch hoặc cập nhật ngân sách lỗi, thay đổi số dư phải rollback theo. `AccountsService` dùng Repository khóa dòng tài khoản bằng `SELECT FOR UPDATE`; request khác tác động cùng tài khoản phải chờ khóa được giải phóng rồi đọc số dư mới.

Khi sửa và đổi tài khoản, các ID được sắp xếp trước khi khóa để giảm deadlock do hai request khóa ngược thứ tự. Khi sửa cùng tài khoản, hệ thống tính `newEffect - oldEffect` để điều chỉnh phần chênh lệch. Đối với sửa/xóa đồng thời cùng một giao dịch, vẫn cần bổ sung khóa hoặc version trên Transaction như mục 2.7; khóa Account chỉ bảo vệ số dư tại thời điểm cập nhật.

### 5.3. EventEmitter2 + Socket.IO: Đồng bộ thay đổi số dư

```mermaid
sequenceDiagram
    participant TS as TransactionsService
    participant EE as EventEmitter2
    participant WS as WalletsService
    participant WG as WalletGateway
    participant UI as Client trong phòng ví
    TS->>EE: emit wallet.balance_updated
    EE->>WS: handleWalletBalanceUpdated(event)
    WS->>WS: Lấy người thao tác và tổng số dư ví
    WS->>WG: broadcastBalanceUpdated(walletId, payload)
    WG-->>UI: wallet:balance_updated
    UI->>UI: Cập nhật hoặc tải lại dữ liệu liên quan
```

- Sự kiện nội bộ `wallet.balance_updated` khác tên sự kiện Socket.IO `wallet:balance_updated`.
- `WalletGateway` dùng namespace `/wallets`, xác thực JWT và phòng `wallet_<walletId>`; khi kết nối nạp các ví được phép, hoặc kiểm tra quyền khi client gửi `wallet:join`.
- Payload hiện chứa ví, tài khoản, giao dịch, loại/số tiền, người thao tác, số dư tài khoản sau thao tác, tổng số dư ví, danh mục, ghi chú và thời gian.
- Sự kiện `net_worth.changed` được MascotsService lắng nghe để xử lý thay đổi tài sản liên quan linh vật; không mặc định đồng nghĩa mọi báo cáo đã được tải lại.
- Luồng sửa hiện chỉ phát sự kiện số dư khi thay đổi tiền/loại/tài khoản. Sửa ghi chú, ngày hoặc danh mục cần cơ chế làm mới phù hợp nếu client khác đang xem.

EventEmitter2 là bus sự kiện trong tiến trình, không phải queue bền vững: không tự lưu job để phát lại sau restart. Socket.IO phục vụ client đang kết nối; client cần tải lại trạng thái từ API khi kết nối lại. Chưa xác nhận cấu hình Redis adapter để phát Socket.IO xuyên nhiều instance; không coi broadcast hiện tại là đã hỗ trợ đầy đủ triển khai nhiều instance.

### 5.4. Cron job: Tự động hóa từ các module liên quan

- `RecurringTransactionsScheduler`: `EVERY_DAY_AT_MIDNIGHT`, múi giờ `UTC`, gọi xử lý lịch đến hạn để sinh giao dịch thực tế.
- `BudgetPeriodScheduler`: Cùng lịch 00:00 UTC, gọi chuyển chu kỳ ngân sách.
- Với UTC+7, 00:00 UTC tương ứng **07:00 giờ địa phương**, không phải nửa đêm tại Việt Nam/Thái Lan.
- Cờ `isProcessing`/`isAdvancing` chỉ ngăn chạy chồng trong một tiến trình; không phải khóa phân tán giữa nhiều instance. Cần kiểm chứng cơ chế chống sinh trùng theo kỳ ở nghiệp vụ nguồn trước khi vận hành nhiều instance.

Thêm/sửa/xóa giao dịch thủ công xử lý ngay trong request; tác động ngân sách của giao dịch cũng được đồng bộ ngay trong transaction DB, không đợi lịch cron.

### 5.5. Redis & Queue: Hiện trạng và ranh giới

Hệ thống có `RedisService` dùng `ioredis`, được các module như Auth, Settings và Exchange Rates sử dụng. Qua Module/Service/Repository của Transactions, chưa thấy cache Redis, Redis lock hoặc queue trực tiếp trong đường ghi sổ. Số dư chuẩn nằm ở PostgreSQL; khóa đang dùng là khóa dòng DB.

Chưa thấy cấu hình producer/consumer Bull/BullMQ trong Transactions. Nếu sau này cần retry thông báo đáng tin cậy hoặc chạy nền tác vụ nặng, có thể thiết kế **transactional outbox + worker/queue**: lưu sự kiện outbox cùng transaction tài chính, worker xử lý sau commit và chống xử lý trùng. Đây là hướng mở rộng, không phải công nghệ đã được triển khai; không đưa việc cộng/trừ số dư hiện tại sang queue chỉ để thêm công nghệ.

### 5.6. Cloudinary & Riverpod: Ảnh và trạng thái giao diện

Form dùng `image_picker`, đọc ảnh và gửi multipart qua Dio tới API Cloudinary. Upload nằm ngoài transaction DB thu chi; ảnh được lưu riêng và chỉ URL được đưa vào payload giao dịch. Cần phân biệt trạng thái upload thành công với trạng thái giao dịch đã ghi sổ.

Riverpod quản lý form (`transactionFormProvider`), trạng thái loading/lỗi và làm mới provider sau khi API thành công. Việc invalidate provider là cập nhật dữ liệu phía client, không thay thế transaction DB, khóa dòng hay đồng bộ qua Socket.IO. Cần rà soát đầy đủ provider số dư và màn hình liên quan như checklist triển khai.

---

## 6. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### Giai đoạn 1: Chuẩn hóa hợp đồng dữ liệu & Quy tắc

- [x] Đã có Entity Transaction/Receipt, các enum, DTO tạo/sửa/truy vấn/response.
- [ ] Bổ sung validation ngày hợp lệ, khoảng ngày, giới hạn amount và miền tọa độ.
- [ ] Chốt ngày địa phương/múi giờ, ngày tương lai, tổng nhiều tiền tệ và chính sách đổi tài khoản khác đồng tiền.
- [ ] Chốt hợp đồng phí thu chi; đồng bộ form/DTO/Mapper nếu hỗ trợ.
- [ ] Chuẩn hóa quy ước bỏ qua/null cho ảnh, hóa đơn và các trường tùy chọn; không reset cờ ngoài ý muốn khi PUT một phần.
- [ ] Quy định bảo vệ giao dịch liên kết vay/nợ/chia tiền và xác thực receipt.

### Giai đoạn 2: Repository & Toàn vẹn dữ liệu

- [x] Đã có `findPaged`, `findById`, `findForDailyGrid`, `save`, `softDelete`.
- [x] Đã có khóa tài khoản và thứ tự khóa tài khoản khi chuyển nơi ghi nhận.
- [ ] Khóa hoặc kiểm soát phiên bản Transaction trong cùng DB transaction sửa/xóa; đọc lại trước khi tính bù trừ.
- [ ] Chống submit/retry trùng phía server và kiểm tra giới hạn khoảng tải `daily-grid`.
- [ ] Đồng nhất lọc thời gian giữa API danh sách và daily-grid; bổ sung thứ tự phụ ổn định nếu cần.
- [ ] Kiểm tra query/index với dữ liệu thực tế trước khi thêm index hoặc thay đổi schema.

### Giai đoạn 3: Service & Tích hợp

- [x] Đã có tạo/sửa/xóa, bù trừ số dư và gọi đồng bộ ngân sách.
- [ ] Tách phần hậu xử lý theo ranh giới commit, kể cả khi nhận manager từ module khác.
- [ ] Đảm bảo thông báo lỗi sau commit không dẫn đến retry tạo trùng.
- [ ] Đồng bộ cả ví/tài khoản cũ và mới khi chuyển giao dịch; phát cập nhật khi chỉ đổi ngày/danh mục/nội dung nếu màn hình cần tải lại.
- [ ] Rà soát `createSyncTransaction` với Loans/Split Expenses: một nơi chịu trách nhiệm tiền, một lần tác động ngân sách, liên kết nguồn rõ ràng.
- [ ] Chuẩn hóa audit theo `@Auditable` tại Controller, không ghi log hai lần; xử lý riêng nguồn nội bộ.

### Giai đoạn 4: Controller & API Documentation

- [x] Controller đã khai báo 7 endpoint, JWT, permission theo hành động và Swagger.
- [ ] Bổ sung ví dụ request/response, lỗi và ghi chú giới hạn phản ánh hành vi thực tế.
- [ ] Kiểm thử quyền hệ thống động kết hợp quyền ví; không hardcode vai trò quản trị hệ thống.
- [ ] Bảo đảm endpoint tĩnh (`daily-grid`, `receipts/:id`) không bị route `:id` che khuất.

### Giai đoạn 5: Mobile UI & Ảnh đính kèm

- [x] Đã có màn hình danh sách, tạo/sửa, chi tiết, thành công và banner ảnh.
- [ ] Khi đổi Thu nhập/Chi tiêu, loại bỏ danh mục không khớp và yêu cầu chọn hợp lệ.
- [ ] Giữ đầy đủ trạng thái khi mở sửa, đặc biệt `amountHidden`; gỡ ảnh phải được phản ánh trong payload.
- [ ] Tách ảnh xem trước cục bộ khỏi URL đã upload, bỏ fallback lưu base64 vào `photoUrl`.
- [ ] Khóa nút Lưu khi upload/submit; lỗi mạng không mất dữ liệu đang nhập.
- [ ] Kiểm tra ảnh dọc/ngang, ảnh lỗi, đổi/gỡ ảnh, xem phóng to và màn hình 320px; không đặt `Spacer`/`Expanded` trực tiếp trong `Wrap`.
- [ ] Làm mới các provider số dư, danh sách, chi tiết, lịch, ngân sách và báo cáo sau thay đổi thành công.

### Giai đoạn 6: Kiểm thử & Nghiệm thu

- [x] Đã có file test Service, Controller và lọc ví trong `finora_be/test/transactions/`.
- [ ] Bổ sung/chạy unit test cho công thức bù trừ, quyền, danh mục, ảnh và ngân sách.
- [ ] Chạy kiểm thử tích hợp với DB cho rollback, khóa, sửa/xóa đồng thời và retry trùng.
- [ ] Chạy widget/flow test mobile cho tạo → xem → sửa → xóa, lỗi ảnh và lỗi mạng.
- [ ] Chạy build/test backend và kiểm tra Flutter theo phạm vi thay đổi; ghi kết quả thực tế trước đánh dấu hoàn thành.

---

## 7. KỊCH BẢN NGHIỆM THU QUAN TRỌNG (ACCEPTANCE CRITERIA)

| STT | Kịch bản | Kết quả kỳ vọng |
| :---: | :--- | :--- |
| 1 | Tài khoản 500.000đ, chi 100.000đ | Còn 400.000đ; có đúng một giao dịch, ngân sách tăng đúng |
| 2 | Tài khoản 500.000đ, chi 600.000đ | Báo thiếu tiền, không lưu giao dịch hoặc đổi ngân sách |
| 3 | Sửa khoản chi 100.000đ thành 150.000đ | Trừ thêm 50.000đ; ngân sách tăng thêm 50.000đ |
| 4 | Chuyển giao dịch sang tài khoản cùng tiền tệ | Hoàn tác nơi cũ, áp dụng nơi mới, cả hai cập nhật hoặc cùng rollback |
| 5 | Đổi ngày/danh mục chi | Số dư giữ nguyên, ảnh hưởng chuyển đúng chu kỳ/danh mục ngân sách |
| 6 | Xóa khoản chi | Hoàn tiền và giảm ngân sách đúng một lần |
| 7 | Xóa khoản thu nhưng không đủ số dư để thu hồi | Bị từ chối, dữ liệu cũ còn nguyên |
| 8 | Hai request sửa/xóa cùng giao dịch | Không hoàn tác lặp hoặc ghi đè từ dữ liệu cũ |
| 9 | Viewer/ngoài ví gọi API ghi | Bị từ chối; bộ lọc không làm lộ giao dịch ngoài phạm vi |
| 10 | Upload thành công nhưng chưa bấm Lưu | Có preview, chưa phát sinh giao dịch/số dư |
| 11 | Upload lỗi hoặc response không có URL | Giữ form, cho thử lại; không gửi base64 để lưu giao dịch |
| 12 | Gỡ ảnh trên form sửa rồi lưu, mở lại | Không hiện lại ảnh cũ; tuân theo quy tắc liên kết OCR |
| 13 | Lưu ghi chú qua PUT chỉ có `note` | Không đổi tiền, tài khoản, nguồn hoặc các cờ riêng tư ngoài yêu cầu |
| 14 | Giao dịch 00:30 ở UTC+7, ngày cuối tháng | Hiển thị/lọc đúng ngày theo quy ước múi giờ đã thống nhất |
| 15 | Tổng hợp tài khoản VND và USD | Tách tiền tệ hoặc quy đổi minh bạch; không cộng trực tiếp |
| 16 | AI/định kỳ/nguồn vay nợ tạo giao dịch | Ghi sổ một lần; cập nhật tiền/ngân sách đúng trách nhiệm nguồn |
| 17 | Lỗi lưu giao dịch/ngân sách trong transaction | Số dư và mọi thay đổi liên quan rollback |
| 18 | Lỗi socket/thông báo sau commit | Giao dịch đã lưu vẫn được nhận diện thành công, không tạo trùng |
| 19 | `amountHidden = true` trên Feed | Người xem không nhận số tiền trong payload chia sẻ |
| 20 | Ảnh lớn trên màn hình hẹp | Không vỡ bố cục; thao tác ảnh và phần nhập thu chi vẫn sử dụng được |

---

## 8. TÀI LIỆU & MÃ NGUỒN THAM CHIẾU

- [Giao dịch định kỳ](nghiep-vu-va-ke-hoach-module-giao-dich-dinh-ky.md)
- [Ngân sách](nghiep-vu-va-ke-hoach-module-ngan-sach.md) và [kế hoạch cập nhật ngân sách khi có giao dịch](ke-hoach-xu-ly-cap-nhat-ngan-sach-khi-co-giao-dich.md)
- [Ví chung realtime](nghiep-vu-va-ke-hoach-module-vi-chung-realtime.md)
- [Chuyển tiền và quy đổi tiền tệ](nghiep-vu-va-dac-ta-module-chuyen-tien-va-quy-doi-tien-te.md)
- [AI Chatbot](nghiep-vu-va-ke-hoach-module-ai-chatbot.md), [Feed](nghiep-vu-va-ke-hoach-module-feed.md), [Audit Log](nghiep-vu-va-ke-hoach-module-audit-log.md)
- [Vay/nợ](nghiep-vu-va-ke-hoach-module-vay-no.md), [chia tiền](split_expense_business_analysis.md), [Dashboard/Báo cáo](nghiep-vu-va-dac-ta-module-dashboard-bao-cao.md)
- Backend: `finora_be/src/modules/transactions/`, `finora_be/src/modules/accounts/accounts.service.ts`, `finora_be/src/modules/budgets/budgets.service.ts`.
- Realtime: `finora_be/src/modules/wallets/gateways/wallet.gateway.ts`, listener trong `finora_be/src/modules/wallets/wallets.service.ts` và `finora_be/src/modules/mascots/mascots.service.ts`.
- Scheduler: `finora_be/src/modules/recurring-transactions/schedulers/recurring-transactions.scheduler.ts`, `finora_be/src/modules/budgets/schedulers/budget-period.scheduler.ts`.
- Hạ tầng ảnh/Redis: `finora_be/src/infrastructures/cloudinary/`, `finora_be/src/infrastructures/redis/`.
- Mobile: `finora_mb/lib/features/transactions/`, đặc biệt form, form provider, API service và banner ảnh.
