# MÔ TẢ LUỒNG NGHIỆP VỤ MODULE GIAO DỊCH (TRANSACTION)

Tài liệu này mô tả toàn bộ cách hoạt động của tính năng **Quản lý Giao dịch (Thu – Chi – Chuyển tiền – Hóa đơn)** trong hệ thống **FINORA**, bao gồm cả phần ứng dụng điện thoại (**Flutter - `finora_mb`**) và phần máy chủ xử lý (**Backend - `finora_be`**), viết theo hướng dễ hiểu để người làm sản phẩm, kiểm thử hay lập trình viên mới đều nắm bắt được nhanh.

---

## 1. Tổng quan nghiệp vụ: Module Giao dịch làm gì?

Hãy hình dung **Module Giao dịch** giống như **cuốn sổ cái ghi chép mọi đồng tiền ra vào** của người dùng. Mọi hoạt động liên quan đến tiền trong FINORA đều xoay quanh module này:

1. **Ghi nhận Chi tiêu (`EXPENSE`)**: Khi bạn mua đồ, ăn uống, đổ xăng… hệ thống ghi lại khoản chi, **trừ tiền** khỏi tài khoản tương ứng và **cộng dồn vào mức đã tiêu** của Ngân sách (nếu có).
2. **Ghi nhận Thu nhập (`INCOME`)**: Khi bạn nhận lương, thưởng, được cho tiền… hệ thống ghi lại khoản thu và **cộng thêm tiền** vào tài khoản nhận.
3. **Chuyển tiền nội bộ (`TRANSFER`)**: Chuyển tiền từ tài khoản này sang tài khoản khác của bạn (ví dụ từ Vietcombank sang Tiền mặt). *Lưu ý nghiệp vụ:* trên màn hình Tạo giao dịch có tab "Chuyển khoản", nhưng phía sau sẽ gọi sang module **Chuyển tiền (`/transfers`)** để trừ tiền ví nguồn và cộng tiền ví đích (có hỗ trợ đổi ngoại tệ theo tỷ giá nếu 2 ví khác loại tiền), chứ không tính là chi tiêu hay thu nhập mới.
4. **Xem Sổ giao dịch theo từng ngày (`Daily Grid`)**: Gom toàn bộ giao dịch trong một tháng theo từng ngày, tính sẵn tổng thu, tổng chi và chênh lệch (thu trừ chi) của từng ngày lẫn cả tháng.
5. **Xem chi tiết, Chỉnh sửa & Xóa giao dịch**:
   - **Xem chi tiết**: Xem đầy đủ thông tin, ảnh chụp/hóa đơn OCR (nếu có) và có nút **Chia tiền nhóm (Split Bill)** ngay trên giao dịch chi tiêu.
   - **Chỉnh sửa**: Sửa lại số tiền, loại thu/chi, danh mục, ngày giờ, ghi chú, ảnh… Hệ thống tự động **tính bù trừ lại số dư tài khoản và ngân sách** cho khớp với thông tin mới.
   - **Xóa giao dịch**: Khi xóa, hệ thống không xóa vĩnh viễn ngay mà dùng cơ chế **xóa mềm** (đánh dấu đã xóa để lưu vết an toàn), đồng thời **hoàn trả lại đúng số tiền** vào tài khoản (xóa khoản chi thì cộng lại tiền, xóa khoản thu thì thu hồi lại tiền) và cập nhật lại ngân sách.
6. **Các kênh tạo giao dịch khác kết nối vào Module Transaction**:
   - **Chụp / Tải ảnh hóa đơn**: Tải ảnh lên Cloudinary để đính kèm vào giao dịch (hoặc gửi sang **AI Chat** để AI đọc chữ OCR và điền sẵn phiếu nháp).
   - **Trợ lý AI Nora (Chat / Giọng nói / Quét hóa đơn)**: AI tạo ra một "phiếu nháp chờ duyệt" (`PendingAction`); khi người dùng bấm **Xác nhận**, hệ thống mới chính thức gọi hàm tạo giao dịch thật.
   - **Giao dịch định kỳ, Sổ nợ (Loans), Chia tiền nhóm**: Khi đến kỳ hoặc khi chốt/thanh toán nợ, các module này tự động tạo giao dịch đồng bộ vào sổ.

---

## 2. Sơ đồ luồng tổng thể (Từ App đến Máy chủ)

```mermaid
flowchart TD
    U["Người dùng mở App FINORA"] --> Entry{"Chọn thao tác"}

    Entry -->|"Nút (+) hoặc Thêm giao dịch"| Create["Màn hình Tạo / Sửa giao dịch"]
    Entry -->|"Mở Sổ giao dịch"| List["Màn hình Sổ giao dịch theo ngày"]
    Entry -->|"Quét hóa đơn OCR"| OCR["Chụp/chọn ảnh gửi AI Chat"]
    Entry -->|"Chat hoặc Nói với Nora AI"| AI["AI tạo phiếu nháp chờ xác nhận"]

    Create -->|"Tab Chi tiêu / Thu nhập"| CallTx["Gọi API POST /transactions"]
    Create -->|"Tab Chuyển khoản"| CallTf["Gọi API POST /transfers"]
    OCR -->|"Người dùng bấm Xác nhận trên thẻ AI"| CallTx
    AI -->|"Người dùng bấm Xác nhận"| CallTx

    CallTx --> BECheck["Backend kiểm tra quyền ví, danh mục và số dư"]
    BECheck --> BELock["Khóa tạm tài khoản & cập nhật số dư an toàn"]
    BELock --> BESave["Lưu giao dịch + Cập nhật Ngân sách + Ghi lịch sử"]
    BESave --> BEEvent["Phát tín hiệu cập nhật Tổng tài sản & Thông báo"]
    BEEvent --> Success["App hiện màn hình Thành công & làm mới dữ liệu"]

    List -->|"Chạm vào 1 giao dịch"| Detail["Màn hình Chi tiết giao dịch"]
    Detail -->|"Bấm Sửa"| Edit["Mở lại Form ở chế độ Sửa -> PUT /transactions/:id"]
    Detail -->|"Bấm Xóa & Xác nhận"| Del["Xóa mềm & hoàn tiền -> DELETE /transactions/:id"]
    Detail -->|"Bấm Chia tiền ngay"| Split["Mở bảng Chia tiền nhóm -> POST /transactions/:id/splits"]
```

---

## 3. Mô tả chi tiết từng luồng nghiệp vụ (Flutter & Backend)

### 3.1. Luồng xem Sổ giao dịch theo ngày (`Daily Grid`)

**Ý nghĩa nghiệp vụ:** Người dùng muốn xem trong tháng này mình đã tiêu và thu những gì, gom gọn theo từng ngày (Hôm nay, Hôm qua, Thứ Hai…) kèm tổng kết đầu trang.

#### Phía Flutter (`finora_mb`):
1. Người dùng mở màn hình `TransactionsScreen` (`/transactions`).
2. Màn hình theo dõi 2 trạng thái chính:
   - Tháng/Năm đang xem (`transactionPeriodProvider`, mặc định là tháng hiện tại).
   - Dữ liệu lưới giao dịch của tháng đó (`dailyGridProvider`).
3. Khi đổi tháng bằng nút `<` / `>` (`TransactionsMonthNavigator`), `transactionPeriodProvider` đổi tháng, `DailyGridNotifier` tự động gọi `TransactionRepository.getDailyGrid(...)` -> `DioTransactionApiService.getDailyGrid(...)` gửi yêu cầu **`GET /transactions/daily-grid?month=...&year=...`**.
4. Dữ liệu trả về được chuyển đổi sang mô hình `MonthlyTransactionSummary` gồm danh sách các ngày (`DailyTransactionGroup`) và hiển thị:
   - Phần đầu trang (`TransactionsBannerHero`): Thặng dư ròng tháng, Tổng thu, Tổng chi, Số giao dịch.
   - Danh sách bên dưới (`DailyTransactionGroupCard` + `TransactionListTile`): Nhóm theo từng ngày; nếu chưa có giao dịch nào thì hiện `TransactionsEmptyState`.
5. *Lưu ý:* Trang chủ (`HomeScreen` / Lịch ảnh chi tiêu) cũng dùng chung API này thông qua `monthlyDailyGridProvider`.

#### Phía Backend (`finora_be`):
1. `TransactionsController.getDailyGrid` nhận yêu cầu kèm kiểm tra đăng nhập (`JwtAuthGuard`) và quyền đọc (`TRANSACTIONS_READ`).
2. `TransactionsService.getDailyGrid` thực hiện:
   - Xác định mốc từ đầu tháng đến cuối tháng (theo UTC) hoặc theo khoảng `startDate` – `endDate` nếu có truyền.
   - Hỏi `AccountsService` danh sách các tài khoản mà người dùng có quyền xem (bao gồm ví cá nhân và ví dùng chung nếu có lọc theo ví).
   - Truy vấn DB qua `TransactionRepository.findForDailyGrid`: lấy các giao dịch chưa bị xóa mềm (`deletedAt IS NULL`), sắp xếp mới nhất lên trên.
   - Gom nhóm theo từng ngày (`YYYY-MM-DD`), tính tổng thu, tổng chi và chênh lệch ròng cho từng ngày và cho cả tháng, rồi trả về qua `TransactionMapper.toResponse`.

---

### 3.2. Luồng Tạo giao dịch mới (Chi tiêu / Thu nhập / Đính kèm ảnh)

```mermaid
sequenceDiagram
    actor User as Người dùng
    participant UI as CreateTransactionScreen (Flutter)
    participant Form as TransactionFormNotifier
    participant API as TransactionApiService (Dio)
    participant Ctrl as TransactionsController (BE)
    participant Svc as TransactionsService (BE)
    participant Acc as Accounts & Budgets (BE)

    opt Đính kèm ảnh chứng từ
        User->>UI: Chọn chụp ảnh hoặc lấy từ thư viện
        UI->>API: POST /cloudinary/upload (tải ảnh)
        API-->>UI: Trả về URL ảnh (hoặc fallback base64)
    end

    User->>UI: Nhập số tiền, chọn loại, danh mục, ví, ngày -> Lưu
    UI->>Form: Gọi submit()
    Form->>Form: Kiểm tra hợp lệ (tiền > 0, đã chọn ví & danh mục)
    Form->>API: POST /transactions
    API->>Ctrl: Gửi payload JSON
    Ctrl->>Svc: createTransaction(userId, dto)
    Svc->>Acc: Kiểm tra quyền ví & khớp loại danh mục
    Note over Svc,Acc: Mở DB Transaction (tất cả thành công hoặc cùng hủy)
    Svc->>Acc: Khóa tài khoản, kiểm tra đủ tiền (nếu Chi), cập nhật số dư
    Svc->>Svc: Lưu bản ghi Transaction vào DB
    Svc->>Acc: Cập nhật mức đã chi của Ngân sách & kiểm tra cảnh báo vượt mức
    Svc-->>Ctrl: Ghi Audit Log + Phát Event đổi Tổng tài sản
    Ctrl-->>API: Trả về TransactionResponseDto (HTTP 201)
    API-->>Form: Cập nhật xong
    Form->>Form: Làm mới danh sách giao dịch, lịch & ngân sách
    Form-->>UI: Điều hướng sang TransactionSuccessScreen
```

#### Phía Flutter (`finora_mb`):
1. Người dùng có thể vào màn hình `CreateTransactionScreen` (`/transactions/create`) từ:
   - Nút `+` ở thanh điều hướng (`QuickAddModal` -> "Nhập thủ công").
   - Nút `+` trên đầu Sổ giao dịch (`TransactionsScreen`).
   - Sau khi chụp ảnh hóa đơn ở `ReceiptCaptureScreen` (ảnh được truyền qua để gắn sẵn vào giao dịch).
2. Trên màn hình tạo:
   - Chọn loại giao dịch qua `TransactionTypeToggle`: **CHI TIÊU**, **THU NHẬP**, hoặc **CHUYỂN KHOẢN**.
   - Nếu muốn đính kèm ảnh (`ReceiptTopBanner`): có thể mở `ReceiptCaptureScreen` để chụp mới hoặc chọn ảnh từ thư viện, tải lên endpoint `ApiConstants.cloudinaryUpload` để lấy `photoUrl` (nếu upload lỗi sẽ dùng tạm chuỗi ảnh mã hóa base64 để không làm gián đoạn thao tác).
   - Nhập số tiền (có nút cộng nhanh `QuickAmountChips`: +50k, +100k, +200k, +500k), chọn Danh mục (`CategoryQuickChips`), chọn Tài khoản (`TransactionAccountSelector` - tự động chọn tài khoản đầu tiên nếu chưa chọn), chọn ngày giờ, tên giao dịch, địa điểm, ghi chú và các tùy chọn nâng cao (ẩn khỏi báo cáo, ẩn số tiền trong ví chung, chia sẻ lên bảng tin `FRIENDS` hay giữ riêng tư `PRIVATE`).
3. Khi bấm **Lưu giao dịch**:
   - `TransactionFormNotifier.submit()` kiểm tra điều kiện cơ bản (số tiền > 0, có tài khoản, có danh mục).
   - Nếu chọn **Chi tiêu / Thu nhập**: đóng gói `CreateTransactionInput.toTransactionJson()` và gọi **`POST /transactions`**.
   - Nếu chọn **Chuyển khoản**: đóng gói `CreateTransactionInput.toTransferJson()` và gọi **`POST /transfers`**.
   - Sau khi lưu thành công: tự động làm mới dữ liệu ở `dailyGridProvider`, `monthlyDailyGridProvider`, `dashboardCalendarByMonthProvider`, `budgetListProvider`, `budgetDetailProvider`, rồi chuyển sang màn hình kết quả `TransactionSuccessScreen` (`/transactions/success`).

#### Phía Backend (`finora_be`):
1. `TransactionsController.createTransaction` nhận DTO (`CreateTransactionDto`), kiểm tra đăng nhập và quyền `TRANSACTIONS_CREATE`.
2. `TransactionsService.createTransaction` thực hiện lần lượt:
   - **Bước 1 – Kiểm tra đầu vào**: Gọi `AccountsService.validateAccountForTransaction` (tài khoản tồn tại, chưa bị lưu trữ/khóa và user có quyền ghi) và `CategoriesService.validateCategoryForTransaction` (danh mục hợp lệ và đúng loại: không thể dùng danh mục Thu cho khoản Chi và ngược lại).
   - **Bước 2 – Đặt tên dự phòng**: Nếu người dùng bỏ trống tên giao dịch, hệ thống tự lấy ghi chú (cắt tối đa 100 ký tự) hoặc tên danh mục.
   - **Bước 3 – Giao dịch cơ sở dữ liệu an toàn (`dataSource.transaction`)**:
     - Gọi `AccountsService.executeTransactionBalance`: khóa dòng tài khoản đó trong tích tắc (**Pessimistic Lock**) để tránh hai thao tác bấm cùng lúc làm sai số dư. Nếu là `EXPENSE` mà số dư nhỏ hơn số tiền chi -> báo lỗi không đủ tiền ngay; nếu đủ -> trừ tiền (hoặc cộng tiền nếu là `INCOME`).
     - Lưu bản ghi `Transaction` vào bảng `transactions`. Nếu có `photoUrl` mà chưa truyền `photoType`, mặc định gắn `PhotoType.RECEIPT`.
     - Gọi `BudgetsService.syncTransactionChange`: nếu là khoản chi (`EXPENSE`) nằm trong thời gian áp dụng của ngân sách nào thì cộng vào ngân sách đó và thu thập cảnh báo vượt hạn mức (nếu có).
   - **Bước 4 – Hậu xử lý sau khi lưu**:
     - Gửi thông báo cảnh báo ngân sách (nếu vượt ngưỡng).
     - Ghi nhật ký hệ thống (`AuditLogsService.recordLog`) với hành động `CREATE`.
     - Phát 2 sự kiện nội bộ (`EVENT_NET_WORTH_CHANGED` và `EVENT_WALLET_BALANCE_UPDATED`) để cập nhật tổng tài sản và thông báo biến động số dư ví.

---

### 3.3. Luồng Chuyển khoản từ màn hình Tạo giao dịch

- Khi ở `CreateTransactionScreen` và chọn tab **CHUYỂN KHOẢN**:
  - Giao diện ẩn chọn danh mục, hiển thị thêm ô **Phí chuyển tiền** và 2 khung chọn: **Tài khoản chuyển đi** & **Tài khoản nhận tiền**.
  - Kiểm tra tài khoản nguồn và đích không được trùng nhau.
  - Khi bấm Lưu, Flutter gọi `POST /transfers` (xử lý bởi `TransfersController` và `TransfersService`).
  - Tại Backend (`TransfersService.createTransfer`):
    1. Kiểm tra mã PIN bảo mật (nếu người dùng có bật).
    2. Kiểm tra quyền hợp lệ của 2 tài khoản.
    3. Nếu 2 tài khoản khác loại tiền tệ (ví dụ VND sang USD), gọi `ExchangeRatesService.convert` để lấy tỷ giá quy đổi.
    4. Trong 1 giao dịch DB an toàn: trừ tiền + phí ở tài khoản nguồn, cộng tiền đã quy đổi ở tài khoản đích, và lưu vào bảng `transfers`.
    5. Ghi Audit Log và phát sự kiện biến động số dư cho cả 2 ví.

---

### 3.4. Luồng Xem chi tiết giao dịch & Chia tiền nhóm (Split Bill)

#### Phía Flutter (`finora_mb`):
1. Từ Sổ giao dịch (hoặc nơi khác có mã giao dịch), chạm vào giao dịch để đi tới `/transactions/:id` (`TransactionDetailScreen`).
2. Màn hình dùng `transactionDetailFutureProvider(transactionId)` gọi **`GET /transactions/:id`** để lấy dữ liệu mới nhất từ server.
3. Giao diện hiển thị 4 phần chính:
   - `TransactionDetailHeroCard`: Biểu tượng danh mục, tên giao dịch, số tiền lớn theo màu (Đỏ cho Chi, Xanh lá cho Thu, Xanh dương cho Chuyển).
   - `TransactionDetailInfoCard`: Trạng thái, nguồn tạo (Thủ công / AI Nora / Quét hóa đơn / Open Banking), tài khoản, ngày giờ, địa điểm, ghi chú, quyền riêng tư.
   - `TransactionDetailSplitCard` *(chỉ hiện với giao dịch Chi tiêu > 0)*: Bấm nút **"Chia tiền ngay"** sẽ mở `SplitBillBottomSheet` cho phép chọn bạn bè, chia đều (`equal`) hoặc nhập tay từng người (`custom`), rồi gọi **`POST /transactions/:id/splits`**.
   - `TransactionDetailReceiptCard` *(chỉ hiện khi có ảnh `photoUrl` hoặc dữ liệu hóa đơn `receipt`)*: Hiển thị tên cửa hàng/địa chỉ (nếu quét OCR), ảnh chứng từ (bấm vào để phóng to xem toàn màn hình) và bảng kê chi tiết món hàng / thuế / tip nếu có.

#### Phía Backend (`finora_be`):
- `TransactionsController.getTransactionById` (`GET /transactions/:id`) tìm giao dịch theo ID (kèm quan hệ `account`, `category`, `receipt`), kiểm tra giao dịch có nằm trong các tài khoản người dùng được phép xem không (`getUserAccessibleAccountIds`). Nếu không có quyền -> báo `TransactionAccessDeniedException`.
-Ngoài ra Backend còn có API **`GET /transactions/receipts/:id`** để lấy riêng chi tiết một hóa đơn OCR (`Receipt`).

---

### 3.5. Luồng Chỉnh sửa giao dịch (Edit Flow)

```mermaid
flowchart LR
    A["Chi tiết giao dịch"] -->|"Bấm Sửa hoặc Chỉnh sửa"| B["Mở CreateTransactionScreen với existingTransaction"]
    B --> C["Điền sẵn dữ liệu cũ lên form"]
    C --> D["Người dùng sửa & bấm Cập nhật"]
    D --> E["Gọi PUT /transactions/:id"]
    E --> F{"Tiền, Loại thu/chi hoặc Tài khoản có đổi?"}
    F -->|"Không đổi"| G["Chỉ cập nhật tên, ngày, ghi chú, danh mục, ảnh..."]
    F -->|"Có đổi"| H["Khóa tài khoản cũ & mới theo thứ tự chống kẹt (Deadlock)"]
    H --> I["Tính phần chênh lệch hoặc hoàn tiền ví cũ & áp dụng ví mới"]
    G --> J["Đồng bộ lại Ngân sách & Ghi Audit Log UPDATE"]
    I --> J
    J --> K["App đóng màn hình Sửa & làm mới Chi tiết + Sổ giao dịch"]
```

#### Phía Flutter (`finora_mb`):
1. Trên `TransactionDetailScreen`, bấm nút **Sửa** (góc trên phải) hoặc **Chỉnh sửa** (nút xanh ở dưới).
2. Hàm `_handleEdit` điều hướng tới `RoutePaths.createTransaction` và truyền đối tượng `TransactionItem` qua `extra`.
3. `app_router.dart` nhận `extra` kiểu `TransactionItem` và truyền vào `CreateTransactionScreen(existingTransaction: ...)`.
4. `CreateTransactionScreen` bật chế độ sửa (`isEditMode == true`), đổi tiêu đề thành **"Chỉnh sửa giao dịch"**, điền sẵn số tiền, tên, ghi chú, địa điểm vào các ô nhập và gọi `TransactionFormNotifier.initWithTransaction(tx)` để nạp sẵn danh mục, tài khoản, ngày, ảnh, quyền riêng tư…
5. Khi bấm **"Cập nhật giao dịch ✓"**, Flutter gọi `TransactionFormNotifier.update(id)` -> **`PUT /transactions/:id`**.
6. Thành công -> đóng màn hình sửa (`Navigator.pop(updatedTx)`), `_handleEdit` ở màn hình Chi tiết nhận kết quả và tự động làm mới:
   - Chi tiết giao dịch (`transactionDetailFutureProvider`)
   - Sổ giao dịch (`dailyGridProvider`, `monthlyDailyGridProvider`)
   - Lịch trang chủ (`dashboardCalendarByMonthProvider`)
   - Ngân sách (`budgetListProvider`, `budgetDetailProvider`).

#### Phía Backend (`finora_be`):
1. `TransactionsController.updateTransaction` (`PUT /transactions/:id`) kiểm tra quyền `TRANSACTIONS_UPDATE`.
2. `TransactionsService.updateTransaction` thực hiện:
   - Kiểm tra quyền ghi ở tài khoản cũ; nếu có đổi sang `accountId` mới thì kiểm tra tiếp quyền ghi ở tài khoản mới.
   - Kiểm tra danh mục mới (nếu có thay đổi `categoryId` hoặc `type`).
   - So sánh xem **số tiền (`amount`)**, **loại thu/chi (`type`)** hoặc **tài khoản (`accountId`)** có thay đổi hay không (`isBalanceAffected`).
   - Nếu có thay đổi tiền/loại/tài khoản: gọi `AccountsService.adjustTransactionBalance`:
     - Nếu **cùng 1 tài khoản**: tính đúng phần chênh lệch (ví dụ trước chi 100k, nay sửa thành 150k -> chỉ trừ thêm 50k; kiểm tra tránh âm tiền).
     - Nếu **đổi sang tài khoản khác**: khóa cả 2 tài khoản theo thứ tự ID tăng dần (tránh tình trạng 2 giao dịch khóa chéo nhau gây treo máy/Deadlock), hoàn tiền lại tài khoản cũ và trừ/cộng tiền trên tài khoản mới.
   - Cập nhật thông tin giao dịch vào DB và đồng bộ lại Ngân sách (`budgetsService.syncTransactionChange(previousImpact, nextImpact)` để trừ tác động cũ, cộng tác động mới).
   - Ghi Audit Log `UPDATE` (lưu cả `oldValue` và `newValue`) và phát sự kiện nếu số dư có thay đổi.

---

### 3.6. Luồng Xóa giao dịch (Soft Delete & Hoàn tiền)

#### Phía Flutter (`finora_mb`):
1. Trên `TransactionDetailScreen`, bấm **Xóa giao dịch**.
2. Hiện hộp thoại xác nhận `showConfirmDialog` thông báo rõ: số dư tài khoản và hạn mức ngân sách sẽ được tự động hoàn tác.
3. Khi xác nhận, Flutter gọi `repo.deleteTransaction(transactionId)` -> **`DELETE /transactions/:id`**, sau đó làm mới lại toàn bộ `dailyGridProvider`, lịch trang chủ và ngân sách, hiển thị thông báo thành công và quay về màn hình trước.

#### Phía Backend (`finora_be`):
1. `TransactionsController.deleteTransaction` kiểm tra quyền `TRANSACTIONS_DELETE`.
2. `TransactionsService.deleteTransaction` kiểm tra quyền ghi trên tài khoản chứa giao dịch, sau đó trong 1 DB transaction:
   - Gọi `AccountsService.revertTransactionBalance`:
     - Nếu giao dịch bị xóa là **Chi tiêu (`EXPENSE`)**: cộng trả lại tiền cho tài khoản (`balance + amount`).
     - Nếu giao dịch bị xóa là **Thu nhập (`INCOME`)**: trừ lại số tiền đã cộng trước đó (`balance - amount`, có kiểm tra số dư không âm).
   - Gọi `BudgetsService.syncTransactionChange(previousImpact, null)` để gỡ bỏ khoản chi này khỏi tiến độ ngân sách.
   - Gọi `TransactionRepository.softDelete`: đánh dấu ngày xóa (`deletedAt`) chứ không xóa mất dòng dữ liệu trong bảng.
3. Ghi Audit Log `DELETE` và phát sự kiện cập nhật tổng tài sản / biến động số dư ví.

---

### 3.7. Luồng Quét hóa đơn (OCR) & Ghi chép qua AI Chat

Ngoài cách bấm tay vào form `CreateTransactionScreen`, người dùng còn 2 đường tắt thông minh:
1. **Quét hóa đơn (`ScanReceiptScreen` -> `/transactions/scan`)**:
   - Người dùng chọn ảnh hóa đơn từ camera hoặc thư viện.
   - App gọi `aiChatNotifierProvider.notifier.sendMediaMessage(...)` để gửi ảnh sang module AI Chat.
   - AI (VietOCR + Gemini) đọc tên cửa hàng, ngày, tổng tiền, danh sách món, tạo bản ghi `Receipt` và trả về một **thẻ giao dịch nháp (`PendingAction`)** ngay trong khung chat.
   - Khi người dùng bấm **Xác nhận** trên thẻ chat, `AiChatService` (Backend) gọi `TransactionsService.createTransaction(...)` kèm `receiptId` và `photoUrl`, lúc này giao dịch mới chính thức ghi vào sổ và trừ tiền ví.
2. **Chụp ảnh hóa đơn nhanh (`ReceiptCaptureScreen` -> `/transactions/capture`)**:
   - Giao diện máy ảnh chuyên dụng (phong cách chụp nhanh), chụp xong tự động tải ảnh lên Cloudinary, rồi đẩy thẳng `photoUrl` sang `CreateTransactionScreen` (hoặc trả URL về cho màn hình Tạo/Sửa đang mở).

---

## 4. Danh sách API chính của Module

| Chức năng | Method & Endpoint (Backend) | Quyền yêu cầu | Ghi chú |
| :--- | :--- | :--- | :--- |
| Tạo giao dịch Thu/Chi | `POST /transactions` | `TRANSACTIONS_CREATE` | Tự trừ/cộng số dư ví & cập nhật ngân sách |
| Xem danh sách phân trang & lọc | `GET /transactions` | `TRANSACTIONS_READ` | Lọc theo tài khoản, danh mục, loại, ngày, visibility |
| Xem sổ giao dịch theo ngày | `GET /transactions/daily-grid` | `TRANSACTIONS_READ` | Gom theo từng ngày trong tháng kèm thống kê |
| Xem chi tiết giao dịch | `GET /transactions/:id` | `TRANSACTIONS_READ` | Trả về kèm thông tin tài khoản, danh mục, hóa đơn |
| Xem chi tiết hóa đơn OCR | `GET /transactions/receipts/:id` | `TRANSACTIONS_READ` | Xem thông tin cửa hàng, thuế, tip, dữ liệu OCR |
| Cập nhật giao dịch | `PUT /transactions/:id` | `TRANSACTIONS_UPDATE` | Tự bù trừ lại chênh lệch số dư ví & ngân sách |
| Xóa giao dịch (xóa mềm) | `DELETE /transactions/:id` | `TRANSACTIONS_DELETE` | Tự hoàn tác số dư ví & ngân sách |
| Chuyển tiền nội bộ | `POST /transfers` | `TRANSFERS_CREATE` | Gọi khi chọn tab Chuyển khoản trong Form |
| Tải ảnh hóa đơn lên mây | `POST /cloudinary/upload` *(qua `ApiConstants.cloudinaryUpload`)* | Đã đăng nhập | Lấy `photoUrl` để gắn vào giao dịch |
| Chia tiền hóa đơn cho bạn bè | `POST /transactions/:id/splits` | Đã đăng nhập | Gọi từ `SplitBillBottomSheet` ở chi tiết giao dịch |

---

## 5. Danh sách các file liên quan & Vai trò từng file

### 5.1. Phía Flutter (`finora_mb`)

#### A. Lớp Màn hình (Screens) — `lib/features/transactions/presentation/screens/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `transactions_screen.dart` | **Màn hình Sổ giao dịch**: Hiển thị banner tổng kết thu/chi ròng của tháng, thanh chuyển tháng và danh sách giao dịch gom theo từng ngày. |
| `create_transaction_screen.dart` | **Màn hình Thêm / Chỉnh sửa giao dịch**: Form chính cho cả 2 chế độ (tạo mới và sửa). Cho chọn Thu/Chi/Chuyển khoản, đính kèm ảnh, nhập tiền, chọn danh mục, ví, ngày giờ và cài đặt riêng tư/báo cáo. |
| `transaction_detail_screen.dart` | **Màn hình Chi tiết giao dịch**: Xem đầy đủ thông tin một giao dịch, ảnh/bảng kê hóa đơn OCR, mở chia tiền nhóm, bấm Sửa hoặc Xóa giao dịch. |
| `transaction_success_screen.dart` | **Màn hình Thông báo thành công**: Hiện ngay sau khi tạo giao dịch xong, tóm tắt số tiền/thời gian, cho phép sao chép mã giao dịch hoặc bấm chia tiền nhóm luôn. |
| `receipt_capture_screen.dart` | **Màn hình Chụp ảnh hóa đơn**: Giao diện camera chụp chứng từ, tự tải ảnh lên Cloudinary rồi chuyển sang màn hình Tạo giao dịch hoặc trả về URL ảnh. |
| `scan_receipt_screen.dart` | **Màn hình Quét hóa đơn (OCR)**: Chọn ảnh hóa đơn rồi gửi sang AI Chat để AI tự động bóc tách cửa hàng, số tiền và đề xuất giao dịch. |

#### B. Lớp Thành phần giao diện con (Widgets) — `lib/features/transactions/presentation/widgets/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `transactions_banner_hero.dart` | Banner đầu trang Sổ giao dịch hiển thị thặng dư ròng, tổng thu, tổng chi và tổng số giao dịch trong tháng. |
| `transactions_month_navigator.dart` | Thanh điều hướng `< Tháng X, YYYY >` để chuyển qua lại giữa các tháng. |
| `daily_transaction_group_card.dart` | Thẻ nhóm các giao dịch trong cùng 1 ngày (tiêu đề ngày + tổng thu/chi trong ngày + danh sách các dòng bên trong). |
| `transaction_list_tile.dart` | Một dòng giao dịch thu gọn trong danh sách (icon danh mục, tên, giờ, số tiền đổi màu theo loại). |
| `transactions_empty_state.dart` | Giao diện hiển thị khi tháng đó chưa có giao dịch nào kèm nút tạo mới. |
| `month_stat_banner.dart` | Thẻ thống kê nhanh thu/chi/chênh lệch tháng (widget dùng lại nếu cần hiển thị tóm tắt tháng). |
| `transaction_type_toggle.dart` | Cụm 3 nút chuyển loại giao dịch: `CHI TIÊU` / `THU NHẬP` / `CHUYỂN KHOẢN`. |
| `receipt_top_banner.dart` | Khối banner trên đầu màn hình Tạo giao dịch để chụp ảnh hoặc chọn ảnh hóa đơn từ thư viện và xem trước ảnh. |
| `receipt_attachment_picker.dart` | Hộp chọn ảnh đính kèm hóa đơn (camera/thư viện) và upload lên Cloudinary. |
| `quick_amount_chips.dart` | Hàng nút cộng tiền nhanh (`+50.000`, `+100.000`, `+200.000`, `+500.000`). |
| `financial_numpad.dart` | Bàn phím số tài chính chuyên dụng (có phím `000`, xóa, lưu nhanh). |
| `category_quick_chips.dart` | Danh sách danh mục gợi ý nhanh theo loại Thu/Chi và nút mở bảng chọn toàn bộ danh mục. |
| `transaction_account_selector.dart` | Khung chọn tài khoản/ví nguồn (hoặc ví đích khi chuyển khoản), hiển thị tên và số dư. |
| `transaction_detail_hero_card.dart` | Khối đầu màn hình Chi tiết (icon lớn, tên giao dịch, số tiền nổi bật). |
| `transaction_detail_info_card.dart` | Khối bảng thông tin chi tiết (trạng thái, nguồn tạo, tài khoản, thời gian, địa điểm, ghi chú, quyền riêng tư). |
| `transaction_detail_balance_card.dart` | Thẻ hiển thị số dư tài khoản sau khi phát sinh giao dịch (`balanceAfter`). |
| `transaction_detail_receipt_card.dart` | Khối hiển thị thông tin cửa hàng OCR, ảnh hóa đơn phóng to và bảng kê chi tiết món/thuế/tip. |
| `transaction_detail_split_card.dart` | Khối giới thiệu & nút "Chia tiền ngay" trên màn hình Chi tiết giao dịch. |
| `split_bill_bottom_sheet.dart` | Bảng trượt từ dưới lên để chọn bạn bè, chia đều hoặc tùy chỉnh số tiền rồi gửi API tạo phiên chia tiền. |

#### C. Lớp Quản lý trạng thái (Providers) — `lib/features/transactions/presentation/providers/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `transaction_providers.dart` | Khai báo các provider kết nối `TransactionApiService`, `TransactionRepository`, và `transactionDetailFutureProvider` để tải chi tiết 1 giao dịch. |
| `transaction_list_provider.dart` | Quản lý tháng đang xem (`transactionPeriodProvider`), dữ liệu Sổ giao dịch (`dailyGridProvider`) và dữ liệu lưới theo tháng bất kỳ (`monthlyDailyGridProvider`). |
| `transaction_form_state.dart` | Định nghĩa toàn bộ các trường dữ liệu tạm thời đang nhập trên form (loại, số tiền, ví, danh mục, ngày, ảnh, trạng thái loading, lỗi…). |
| `transaction_form_provider.dart` | Bộ não xử lý của Form: nạp sẵn dữ liệu khi sửa (`initWithTransaction`), kiểm tra hợp lệ, gọi tạo mới (`submit()`), gọi cập nhật (`update()`) và tự động làm mới Sổ giao dịch, Lịch trang chủ, Ngân sách, Chi tiết giao dịch. |

#### D. Lớp Dữ liệu & Mô hình (Domain & Data) — `lib/features/transactions/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `transactions.dart` | File gom xuất (barrel file) giúp các nơi khác import gọn module transaction. |
| `domain/models/transaction_enums.dart` | Định nghĩa các giá trị cố định: `TransactionType` (expense, income, transfer) và `TransactionStatus` (confirmed, pending, cancelled). |
| `domain/models/transaction_item.dart` | Mô hình đại diện cho 1 giao dịch đầy đủ dùng xuyên suốt trong App. |
| `domain/models/create_transaction_input.dart` | Gói dữ liệu đầu vào khi tạo giao dịch hoặc chuyển khoản, tự chuyển thành JSON gửi lên server. |
| `domain/models/daily_transaction_group.dart` | Mô hình gom nhóm các giao dịch trong 1 ngày. |
| `domain/models/monthly_transaction_summary.dart` | Mô hình tổng kết cả tháng (tổng thu, tổng chi, ròng, danh sách các ngày). |
| `domain/models/receipt_model.dart` | Mô hình thông tin hóa đơn OCR (tên cửa hàng, thuế, tip, danh sách món hàng). |
| `domain/repositories/transaction_repository.dart` | Bản hợp đồng (interface) quy định các thao tác dữ liệu giao dịch mà tầng UI được gọi. |
| `data/dto/transaction_response_dto.dart` | Chuyển đổi dữ liệu JSON một giao dịch từ server thành `TransactionItem` cho App dùng. |
| `data/dto/daily_grid_response_dto.dart` | Chuyển đổi dữ liệu JSON lưới ngày từ server và Việt hóa nhãn ngày (`Hôm nay`, `Hôm qua`, `Thứ Hai`…). |
| `data/services/transaction_api_service.dart` | Trực tiếp gọi các API HTTP bằng `Dio` (`/transactions`, `/transactions/daily-grid`, `/transactions/:id`, `/transactions/receipts/:id`, `/transfers`) và xử lý lỗi mạng. |
| `data/repositories/transaction_repository_impl.dart` | Thực thi `TransactionRepository`, nối `TransactionApiService` với mô hình Domain (và trả về dữ liệu rỗng an toàn khi tải danh sách bị lỗi/offline). |

#### E. File Điều hướng & Kết nối ngoài module (Flutter)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `lib/app/router/route_names.dart` | Khai báo tên và đường dẫn URL cho các màn hình (`/transactions`, `/transactions/create`, `/transactions/:id`, `/transactions/success`, `/transactions/scan`, `/transactions/capture`). |
| `lib/app/router/app_router.dart` | Cấu hình chuyển trang, truyền tham số đầu vào (ví dụ truyền `TransactionItem` vào `CreateTransactionScreen` khi Sửa, hoặc truyền `photoUrl` từ chụp ảnh). |
| `lib/app/router/quick_add_modal.dart` | Menu bấm nút `+` nổi ở thanh dưới cùng để mở nhanh Quét hóa đơn, Giọng nói AI hoặc Nhập thủ công. |

---

### 5.2. Phía Backend (`finora_be`)

#### A. Các file trong Module Transactions — `src/modules/transactions/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `transactions.module.ts` | Đăng ký module Transactions với NestJS, khai báo bảng `Transaction`, `Receipt` và kết nối với `AccountsModule`, `CategoriesModule`, `BudgetsModule`, `AuditLogsModule`. |
| `transactions.controller.ts` | Cổng tiếp nhận HTTP API (`/transactions`, `/transactions/daily-grid`, `/transactions/receipts/:id`, `/transactions/:id`), kiểm tra đăng nhập JWT và phân quyền (`TRANSACTIONS_READ/CREATE/UPDATE/DELETE`). |
| `transactions.service.ts` | **Trung tâm xử lý nghiệp vụ**: điều phối kiểm tra tài khoản/danh mục, khóa ví cập nhật số dư, lưu DB trong 1 phiên an toàn, đồng bộ ngân sách, ghi nhật ký kiểm toán, phát sự kiện thay đổi tài sản, gom nhóm Daily Grid và cung cấp hàm dùng chung cho các module khác (`createSyncTransaction`, `findFriendsFeed`…). |
| `repositories/transaction.repository.ts` | Thực hiện các câu truy vấn DB trên bảng `transactions`: tìm theo ID, lọc phân trang, truy vấn lưới theo ngày, lấy bài đăng bảng tin bạn bè, và xóa mềm (`softDelete`). |
| `repositories/receipt.repository.ts` | Truy vấn DB trên bảng `receipts` (tìm hóa đơn OCR theo ID hoặc theo tài khoản). |
| `entities/transaction.entity.ts` | Định nghĩa cấu trúc bảng `transactions` trong PostgreSQL (liên kết tài khoản, người tạo, danh mục, hóa đơn OCR, số tiền, loại, nguồn, ảnh, vị trí, ngày phát sinh, quyền hiển thị…). |
| `entities/receipt.entity.ts` | Định nghĩa cấu trúc bảng `receipts` lưu ảnh hóa đơn, tên cửa hàng, tổng tiền, thuế, tip và dữ liệu JSON gốc từ OCR. |
| `mapper/transaction.mapper.ts` | Bộ chuyển đổi hai chiều: biến dữ liệu gửi lên (`CreateTransactionDto`) thành dữ liệu lưu DB, và biến bản ghi DB thành dữ liệu sạch (`TransactionResponseDto`) trả cho App. |
| `dto/request/create-transaction.dto.ts` | Quy tắc kiểm tra dữ liệu đầu vào khi tạo giao dịch (bắt buộc `accountId`, `categoryId` dạng UUID, `amount > 0`, `type` là `EXPENSE`/`INCOME`…). |
| `dto/request/update-transaction.dto.ts` | Kế thừa từ `CreateTransactionDto` nhưng cho phép gửi lên từng phần (`PartialType`) khi chỉnh sửa. |
| `dto/request/transaction-query.dto.ts` | Bộ lọc khi lấy danh sách phân trang (`page`, `limit`, `accountId`, `categoryId`, `type`, `startDate`, `endDate`, `visibility`). |
| `dto/request/daily-grid-query.dto.ts` | Bộ lọc khi xem sổ theo ngày (`month`, `year`, `walletId`, `accountId`, `categoryId`, `type`, khoảng ngày). |
| `dto/response/transaction-response.dto.ts` | Khuôn dạng JSON trả về cho 1 giao dịch. |
| `dto/response/daily-transaction-grid-response.dto.ts` | Khuôn dạng JSON trả về cho Sổ giao dịch theo ngày (kỳ, tổng kết, danh sách từng ngày). |
| `dto/response/receipt-response.dto.ts` | Khuôn dạng JSON trả về cho chi tiết hóa đơn OCR. |
| `enums/transaction-source.enum.ts` | Nguồn phát sinh: `MANUAL`, `CHAT_TEXT`, `VOICE`, `RECEIPT_SCAN`, `BANK_NOTIFICATION`, `RECURRING`. |
| `enums/transaction-status.enum.ts` | Trạng thái giao dịch: `PENDING_CONFIRMATION`, `CONFIRMED`, `REJECTED`. |
| `enums/photo-type.enum.ts` | Phân loại ảnh đính kèm: `RECEIPT` (hóa đơn) hoặc `MOMENT` (ảnh khoảnh khắc). |
| `transactions.constant.ts` | Khai báo các mã lỗi chuẩn của module Transaction. |
| `exceptions/transaction.exception.ts` | Các lớp ngoại lệ báo lỗi nghiệp vụ rõ ràng (không tìm thấy giao dịch, không có quyền truy cập, không tìm thấy hóa đơn…). |

#### B. Các Module Backend khác liên kết trực tiếp với Transaction
| Module / File | Vai trò khi phối hợp với Transaction |
| :--- | :--- |
| `src/modules/accounts/accounts.service.ts` | Kiểm tra quyền tài khoản và thực hiện cộng/trừ/hoàn tác/điều chỉnh số dư an toàn bằng **Pessimistic Lock** (`executeTransactionBalance`, `adjustTransactionBalance`, `revertTransactionBalance`). |
| `src/modules/categories/categories.service.ts` | Kiểm tra danh mục có tồn tại và khớp với loại Thu/Chi hay không (`validateCategoryForTransaction`). |
| `src/modules/budgets/budgets.service.ts` | Đồng bộ số tiền đã chi vào các Ngân sách đang hoạt động mỗi khi tạo/sửa/xóa giao dịch chi tiêu (`syncTransactionChange`) và gửi cảnh báo vượt hạn mức. |
| `src/modules/transfers/` (`transfers.controller.ts`, `transfers.service.ts`) | Xử lý tab **Chuyển khoản** (`POST /transfers`), quy đổi tỷ giá ngoại tệ và trừ/cộng 2 tài khoản cùng lúc. |
| `src/modules/ai-chat/ai-chat.service.ts` | Tạo giao dịch tự động từ chat/giọng nói/quét hóa đơn OCR sau khi người dùng xác nhận phiếu nháp (`PendingAction`). |
| `src/modules/recurring-transactions/recurring-transactions.service.ts` | Tự động tạo giao dịch định kỳ theo lịch đã hẹn. |
| `src/modules/loans/loans.service.ts` | Tự động tạo giao dịch đồng bộ khi phát sinh hoặc thanh toán khoản vay/cho vay. |
| `src/modules/feeds/feed.service.ts` | Lấy các giao dịch có `visibility = FRIENDS` để hiển thị lên Bảng tin bạn bè. |
| `src/modules/audit-logs/audit-logs.service.ts` | Ghi lại lịch sử Tạo / Sửa / Xóa giao dịch để phục vụ đối soát và kiểm tra. |
