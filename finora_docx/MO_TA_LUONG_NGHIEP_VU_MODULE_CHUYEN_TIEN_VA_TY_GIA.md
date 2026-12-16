# MÔ TẢ LUỒNG NGHIỆP VỤ MODULE CHUYỂN TIỀN GIỮA CÁC TÀI KHOẢN & TỶ GIÁ (TRANSFERS & EXCHANGE RATES)

Tài liệu này mô tả toàn bộ cách hoạt động của hai module phối hợp chặt chẽ với nhau trong **FINORA**:
1. **Chuyển tiền nội bộ (`transfers`)**: Điều chuyển tiền giữa 2 tài khoản/ví của người dùng (cùng loại tiền hoặc khác loại tiền).
2. **Quy đổi tiền tệ & Tỷ giá (`exchange_rates` / `exchange-rates`)**: Tra cứu tỷ giá thời gian thực, quy đổi nhanh giữa các đồng tiền và cấp tỷ giá chính xác cho nghiệp vụ chuyển tiền đa tiền tệ.

Nội dung được viết theo văn phong dễ hiểu, tránh thuật ngữ phức tạp, bao gồm cả **Flutter (`finora_mb`)** và **Backend (`finora_be`)**.

---

## 1. Tổng quan nghiệp vụ: Hai module này phối hợp với nhau như thế nào?

Trong thực tế, người dùng thường có nhiều nguồn tiền khác nhau: *Tiền mặt (VND)*, *Thẻ ngân hàng Vietcombank (VND)*, *Ví ngoại tệ (USD / EUR / JPY…)* hoặc *Ví dùng chung*.

1. **Chuyển tiền giữa các tài khoản (`Transfers`)**:
   - Không phải là chi tiêu mất đi hay thu nhập mới kiếm được — đó chỉ là **dời tiền từ túi trái sang túi phải** (`Tài khoản nguồn -> Tài khoản đích`).
   - Nếu 2 tài khoản **cùng loại tiền** (VD: VND -> VND): trừ đúng số tiền (cộng phí nếu có) ở tài khoản nguồn, cộng đúng số tiền đó vào tài khoản đích.
   - Nếu 2 tài khoản **khác loại tiền** (VD: VND -> USD): hệ thống tự động gọi sang module **Tỷ giá** để xem tỷ giá hôm nay, tính trước cho bạn xem sẽ nhận được bao nhiêu ngoại tệ (`Convert Preview`), và khi bấm chuyển thì **lưu lại đúng tỷ giá đã áp dụng lúc chuyển** để sau này đối soát không bị lệch theo biến động thị trường.
2. **Tỷ giá & Quy đổi tiền tệ (`Exchange Rates`)**:
   - Cung cấp màn hình **Quy đổi tiền tệ & Tỷ giá** độc lập để người dùng tính nhẩm chuyển đổi giữa các đồng tiền, xem bảng tỷ giá phổ biến so với VND, đổi loại tiền tệ mặc định của ứng dụng, và có nút chuyển thẳng sang màn hình Chuyển tiền.
   - Ở phía máy chủ, module sử dụng cơ chế **lấy tỷ giá đa tầng (Cache -> API trực tuyến -> Dự phòng)** để đảm bảo app luôn chạy mượt, không bao giờ bị lỗi dù API bên ngoài chậm hay mất mạng.

---

## 2. Sơ đồ luồng tổng thể

```mermaid
flowchart TD
    User["Người dùng trên App FINORA"] --> Entry{"Chọn tính năng"}

    Entry -->|"Mở Quy đổi tiền tệ & Tỷ giá"| FXScreen["Màn hình ExchangeRatesScreen"]
    Entry -->|"Mở Chuyển tiền nội bộ hoặc Tab Chuyển khoản"| TfScreen["Màn hình TransferFormScreen / Tab Chuyển khoản"]
    Entry -->|"Xem Lịch sử chuyển tiền"| TfHist["Màn hình TransferHistoryScreen -> TransferDetailScreen"]

    FXScreen -->|"Nhập số tiền / Đổi cặp tiền"| FXApi["Gọi GET /exchange-rates/:from/:to?amount=..."]
    FXScreen -->|"Bấm Chuyển tiền vào ví đa tiền tệ"| TfScreen

    TfScreen -->|"Chọn TK nguồn & đích + Nhập số tiền"| CheckDiff{"2 tài khoản khác loại tiền?"}
    CheckDiff -->|"Có (VD: VND -> USD)"| Preview["Gọi POST /transfers/convert để xem trước số tiền nhận"]
    Preview --> Submit
    CheckDiff -->|"Không (Cùng tiền tệ)"| Submit["Bấm Xác nhận chuyển -> Gọi POST /transfers"]

    FXApi --> ResolveFX["Backend giải quyết tỷ giá: Cache 1h -> API ngoài -> Dự phòng"]
    Submit --> VerifyPIN["Backend kiểm tra mã PIN bảo mật (nếu bật) & quyền 2 tài khoản"]
    VerifyPIN -->|"Khác tiền tệ"| ResolveFX
    ResolveFX --> LockAcc["Khóa các tài khoản theo thứ tự ID chống treo (Deadlock)"]
    VerifyPIN -->|"Cùng tiền tệ"| LockAcc

    LockAcc --> UpdateBal["Kiểm tra đủ tiền -> Trừ TK nguồn (+ phí) & Cộng TK đích"]
    UpdateBal --> SaveRec["Lưu bảng transfers + Ghi Audit Log + Phát tín hiệu cập nhật số dư"]
    SaveRec --> RefreshApp["App làm mới Ví, Dashboard & Lịch sử chuyển tiền"]
```

---

## 3. Luồng nghiệp vụ chi tiết: Module Tỷ giá (`Exchange Rates`)

### 3.1. Phía Flutter (`finora_mb`)

Người dùng truy cập màn hình **Quy đổi tiền tệ & Tỷ giá** (`ExchangeRatesScreen`, route `/exchange-rates`):

1. **Bộ quy đổi trực tiếp (`CurrencyConverterCard`)**:
   - Người dùng nhập số tiền và chọn 2 đồng tiền nguồn/đích qua `CurrencyPickerBottomSheet`.
   - Để tránh gọi API liên tục khi đang gõ số, `CurrencyConverterNotifier` chờ **300ms** sau khi ngừng gõ (*debounce*) mới gọi `ExchangeRateRepository.convertCurrency(...)` -> **`GET /exchange-rates/:from/:to?amount=...`**.
   - **Nút Đảo chiều (`SwapCurrencyButton`)**: Khi bấm nút mũi tên xoay 180°, app **lấy ngay tỷ giá nghịch đảo hiện có (`inverseRate`) để tính hiển thị tức thì** cho mượt mắt, rồi mới âm thầm gọi lại API xác nhận con số chuẩn.
2. **Bảng tỷ giá phổ biến hôm nay (`PopularRatesTable`)**:
   - `PopularRatesNotifier` tải tỷ giá của các đồng tiền phổ biến (USD, EUR, JPY, GBP, SGD, AUD, CNY, KRW, CAD, THB…) quy đổi ra **VND**.
   - Khi chạm vào một dòng bất kỳ (ví dụ `USD/VND`), dòng đó được đưa thẳng lên Bộ quy đổi ở phía trên.
3. **Nút hành động nhanh (`TransferWalletCtaButton`)**:
   - Nút **"CHUYỂN TIỀN VÀO VÍ ĐA TIỀN TỆ"** đưa người dùng đi thẳng tới màn hình Chuyển tiền (`/transfer`).
4. **Cài đặt tiền tệ mặc định (`DefaultCurrencyCard`)**:
   - Cho phép chọn lại đồng tiền hiển thị mặc định của toàn bộ ứng dụng thông qua `defaultCurrencyProvider`.
5. **Dự phòng mất mạng ở phía App**:
   - Trong `ExchangeRateRepositoryImpl`, nếu mất mạng khi quy đổi sang `VND`, app có sẵn bảng tỷ giá tham chiếu cục bộ (`_fallbackVndRates`) để hiển thị ước tính tạm (`isEstimated: true`) thay vì báo lỗi trắng màn hình.

### 3.2. Phía Backend (`finora_be`) — Cơ chế lấy tỷ giá 4 lớp

Khi nhận yêu cầu **`GET /exchange-rates/:from/:to`** (có thể kèm `?amount=...`), `ExchangeRatesController` chuyển sang `ExchangeRatesService`:

1. **Kiểm tra hợp lệ**: Mã tiền tệ phải đúng chuẩn 3 chữ cái (VD: `USD`, `VND`, `EUR`). Nếu `from == to`, trả ngay tỷ giá `1` (`source: 'live'`).
2. **Thác tìm kiếm tỷ giá (`resolveRate`) theo 4 lớp ưu tiên**:
   - **Lớp 1 – Bộ nhớ đệm còn hạn (`Cache`)**: Tìm theo key `fx:rates:{base}` trong **Redis** (hoặc bản lưu tạm trong RAM server `localCache` nếu không có Redis). Mặc định tỷ giá được giữ trong **1 giờ (`CACHE_TTL_SECONDS = 3600`)**. Nếu còn hạn -> trả về ngay với `source: 'cache'`, `isEstimated: false`.
   - **Lớp 2 – Gọi API tỷ giá trực tuyến (`Live`)**: Nếu cache hết hạn, gọi API ngoài (mặc định `https://open.er-api.com/v6/latest/{base}`, giới hạn chờ tối đa 5 giây). Lấy được dữ liệu sẽ lưu ngược vào Redis & RAM cache, rồi trả về `source: 'live'`, `isEstimated: false`.
   - **Lớp 3 – Dự phòng cấp 1 (Cache cũ)**: Nếu API ngoài bị lỗi hoặc quá giờ chờ, nhưng server vẫn còn dữ liệu cache cũ -> dùng tạm cache cũ và đánh dấu `source: 'cache'`, **`isEstimated: true`** (tỷ giá ước tính).
   - **Lớp 4 – Dự phòng cấp 2 (Bảng tỷ giá cố định quy chiếu qua USD)**: Nếu không có cả cache lẫn mạng, dùng bảng `FALLBACK_RATES_TO_USD` tính tỷ giá chéo qua đồng USD (`(USD -> target) / (USD -> base)`), trả về `source: 'fallback'`, **`isEstimated: true`**.

---

## 4. Luồng nghiệp vụ chi tiết: Module Chuyển tiền (`Transfers`)

### 4.1. Luồng Xem trước quy đổi (`Convert Preview`) & Tạo giao dịch Chuyển tiền

```mermaid
sequenceDiagram
    actor User as Người dùng
    participant UI as TransferFormScreen (Flutter)
    participant API as TransferApiService (Dio)
    participant Ctrl as TransfersController (BE)
    participant Svc as TransfersService (BE)
    participant FX as ExchangeRatesService (BE)
    participant Acc as AccountsService (BE)

    User->>UI: Chọn TK nguồn, TK đích, nhập số tiền
    opt 2 tài khoản khác loại tiền tệ
        UI->>API: POST /transfers/convert (sau 300ms ngừng gõ)
        API->>Ctrl: convertCurrency()
        Ctrl->>Svc: convertPreview()
        Svc->>Acc: Kiểm tra quyền 2 tài khoản
        Svc->>FX: convert(amount, fromCurrency, toCurrency)
        FX-->>Svc: Tỷ giá + số tiền dự kiến nhận
        Svc-->>UI: Hiển thị thẻ ConvertPreviewCard
    end

    User->>UI: Bấm nút Chuyển tiền
    UI->>API: POST /transfers
    API->>Ctrl: transferMoney()
    Ctrl->>Svc: createTransfer(userId, dto)
    Svc->>Svc: Kiểm tra mã PIN bảo mật (nếu user bật)
    Svc->>Acc: Kiểm tra 2 TK khác nhau, chưa khóa, có quyền ghi
    opt 2 tài khoản khác tiền tệ
        Svc->>FX: Lấy tỷ giá chốt & tính toAmount
    end
    Note over Svc,Acc: Mở DB Transaction ACID
    Svc->>Acc: Khóa các TK theo thứ tự UUID tăng dần -> Trừ TK nguồn (+ phí) & Cộng TK đích
    Svc->>Svc: Lưu bản ghi Transfer kèm exchangeRate đã chốt
    Svc-->>Ctrl: Ghi Audit Log + Phát Event cập nhật Tổng tài sản & Số dư 2 ví
    Ctrl-->>UI: Trả TransferResponseDto (HTTP 201)
    UI->>UI: Làm mới danh sách chuyển tiền, Ví & Dashboard rồi đóng form
```

#### Chi tiết phía Flutter (`finora_mb`):
1. Người dùng có thể mở `TransferFormScreen` (`/transfer`, có thể truyền sẵn `fromAccountId` hoặc `fromWalletId`), hoặc chọn tab **CHUYỂN KHOẢN** ngay trong màn hình `CreateTransactionScreen` (cả hai đều gửi về cùng API `POST /transfers`).
2. Trên `TransferFormScreen`:
   - Chọn **Tài khoản nguồn** và **Tài khoản đích** qua `AccountPickerSheet` (gom nhóm theo từng Ví, tự loại trừ tài khoản kia để không chọn trùng). Có nút đảo nhanh 2 tài khoản ở giữa (`_swapAccounts`).
   - Nhập số tiền: hệ thống kiểm tra nhanh ngay trên giao diện xem số dư tài khoản nguồn có đủ không (đổi màu đỏ cảnh báo nếu vượt số dư).
   - Nếu 2 tài khoản **khác tiền tệ**, `convertPreviewProvider` tự động gọi **`POST /transfers/convert`** (sau 300ms ngừng gõ) và hiển thị thẻ `ConvertPreviewCard` cho biết tỷ giá áp dụng, tỷ giá nghịch đảo, nguồn tỷ giá và số tiền ước tính tài khoản đích sẽ nhận được.
3. Khi bấm thực hiện chuyển:
   - `TransferActionsNotifier.create` gọi **`POST /transfers`**.
   - Thành công -> tự động làm mới (`invalidate`) dữ liệu ở `transferListProvider`, `walletsOverviewProvider`, `dashboardOverviewProvider`, `dashboardCashFlowProvider`.

#### Chi tiết phía Backend (`finora_be`):
1. `TransfersController.transferMoney` yêu cầu quyền `TRANSFERS_CREATE`.
2. `TransfersService.createTransfer` xử lý theo thứ tự an toàn tài chính:
   - **Bước 1 – Bảo mật PIN**: Gọi `SettingsService.verifyActionPin` để kiểm tra mã PIN hành động (nếu người dùng có bật chế độ bảo vệ giao dịch).
   - **Bước 2 – Xác thực tài khoản**: `AccountsService.validateTransferAccounts` kiểm tra:
     - Tài khoản nguồn và đích không được trùng nhau.
     - Cả 2 đều tồn tại và chưa bị lưu trữ (`isArchived = false`).
     - Người dùng phải có **quyền ghi (`write`)** trên cả ví nguồn và ví đích.
   - **Bước 3 – Quy đổi tiền tệ (nếu cần)**: Nếu `fromAccount.currency != toAccount.currency`, gọi `ExchangeRatesService.convert` để lấy `exchangeRate` và `toAmount`. Nếu cùng tiền tệ thì `exchangeRate = 1` và `toAmount = amount`.
   - **Bước 4 – Cập nhật số dư trong 1 giao dịch DB ACID (`executeTransferBalances`)**:
     - Gom danh sách tài khoản cần khóa (`fromAccountId`, `toAccountId`, và `feeAccountId` nếu chọn tài khoản chịu phí riêng) rồi **sắp xếp theo thứ tự UUID tăng dần** trước khi khóa (`Pessimistic Lock`). Cách làm này ngăn chặn tuyệt đối lỗi treo chéo (*Deadlock*) khi có 2 người chuyển tiền ngược chiều nhau cùng một lúc.
     - Kiểm tra số dư tài khoản nguồn phải lớn hơn hoặc bằng `số tiền chuyển + phí` (hoặc trừ phí ở `feeAccountId` nếu tách riêng).
     - Lưu số dư mới của các tài khoản và lưu bản ghi `Transfer` vào bảng `transfers`.
   - **Bước 5 – Ghi vết & Thông báo**:
     - Ghi Audit Log (`CREATE`, `TRANSFER`).
     - Phát `EVENT_NET_WORTH_CHANGED` và 2 sự kiện `EVENT_WALLET_BALANCE_UPDATED` (1 biến động trừ tiền ở ví nguồn, 1 biến động cộng tiền ở ví đích).

---

### 4.2. Luồng Xem Lịch sử & Chi tiết giao dịch chuyển tiền

1. **Lịch sử chuyển tiền (`TransferHistoryScreen`, route `/transfers`)**:
   - Dùng `transferListProvider` gọi **`GET /transfers`** (hỗ trợ phân trang 20 dòng/lần, cuộn xuống cuối tự động tải thêm `loadMore()`, kéo xuống làm mới `refresh()`, và lọc theo 1 tài khoản cụ thể `accountIdFilter`).
   - Mỗi dòng hiển thị qua `TransferHistoryItem`: từ tài khoản nào -> sang tài khoản nào, ngày chuyển, số tiền nguồn (và số tiền đích quy đổi nếu khác loại tiền).
   - Ở Backend (`TransferRepository.findPaged`), hệ thống chỉ trả về những giao dịch mà tài khoản nguồn **hoặc** tài khoản đích thuộc quyền truy cập của người dùng.
2. **Chi tiết chuyển tiền (`TransferDetailScreen`, route `/transfers/:id`)**:
   - Dùng `transferDetailProvider(transferId)` gọi **`GET /transfers/:id`** (đồng thời có thể hiển thị ngay dữ liệu truyền tạm `initialTransfer` trong lúc chờ tải).
   - Hiển thị rõ: số tiền chuyển, số tiền quy đổi nhận được (nếu khác tiền tệ), tỷ giá áp dụng (`1 USD = ...`), tài khoản trích tiền, tài khoản thụ hưởng, phí giao dịch (nếu > 0), ghi chú và mã giao dịch.

---

## 5. Danh sách API chính của hai Module

| Module | Chức năng | Method & Endpoint (Backend) | Quyền yêu cầu |
| :--- | :--- | :--- | :--- |
| **Transfers** | Tạo giao dịch chuyển tiền giữa 2 TK | `POST /transfers` | `TRANSFERS_CREATE` |
| **Transfers** | Xem trước tỷ giá & số tiền quy đổi trước khi chuyển | `POST /transfers/convert` | `TRANSFERS_READ` |
| **Transfers** | Lấy lịch sử chuyển tiền (phân trang, lọc theo TK/ngày) | `GET /transfers` | `TRANSFERS_READ` |
| **Transfers** | Xem chi tiết 1 giao dịch chuyển tiền | `GET /transfers/:id` | `TRANSFERS_READ` |
| **Exchange Rates** | Lấy tỷ giá cặp tiền (thêm `?amount=` để quy đổi luôn) | `GET /exchange-rates/:from/:to` | `EXCHANGE_RATES_READ` |

---

## 6. Danh sách các file liên quan & Vai trò từng file

### 6.1. Module Chuyển tiền (`Transfers`)

#### A. Phía Flutter (`finora_mb/lib/features/transfers/`)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `presentation/screens/transfer_form_screen.dart` | **Màn hình Chuyển tiền nội bộ**: Chọn TK nguồn/đích, nút đảo chiều, nhập số tiền, tự động hiện thẻ xem trước quy đổi nếu khác tiền tệ, nhập ghi chú/ngày và bấm chuyển. |
| `presentation/screens/transfer_history_screen.dart` | **Màn hình Lịch sử chuyển tiền**: Danh sách các lần điều chuyển nội bộ, hỗ trợ cuộn tải thêm, kéo làm mới và lọc theo tài khoản. |
| `presentation/screens/transfer_detail_screen.dart` | **Màn hình Chi tiết giao dịch chuyển tiền**: Hiện số tiền chuyển, số tiền nhận quy đổi, tỷ giá đã chốt, TK nguồn/đích, phí và ghi chú. |
| `presentation/widgets/account_picker_sheet.dart` | Bảng trượt chọn Tài khoản nguồn hoặc đích, phân nhóm theo từng Ví và tự ẩn tài khoản còn lại để tránh chọn trùng. |
| `presentation/widgets/convert_preview_card.dart` | Thẻ hiển thị kết quả xem trước quy đổi tỷ giá khi chuyển giữa 2 tài khoản khác loại tiền. |
| `presentation/widgets/transfer_history_item.dart` | Một dòng tóm tắt giao dịch chuyển tiền trong danh sách lịch sử. |
| `presentation/providers/transfer_providers.dart` | Cung cấp `TransferApiService` và `TransferRepository` cho toàn module. |
| `presentation/providers/transfer_actions_provider.dart` | Thực hiện tạo chuyển tiền (`create`), tự làm mới cache Ví/Dashboard/Lịch sử, và tải chi tiết 1 chuyển tiền (`transferDetailProvider`). |
| `presentation/providers/transfer_list_provider.dart` | Quản lý danh sách lịch sử chuyển tiền (phân trang, tải thêm, lọc theo `accountId`). |
| `presentation/providers/convert_preview_provider.dart` | Tự động gọi API xem trước quy đổi khi chọn 2 tài khoản khác tiền tệ và số tiền > 0. |
| `domain/models/transfer.dart` & `transfer_account.dart` | Mô hình đại diện cho 1 giao dịch chuyển tiền và thông tin rút gọn của tài khoản nguồn/đích. |
| `domain/models/convert_preview.dart` | Mô hình chứa kết quả xem trước tỷ giá và số tiền ước tính nhận được. |
| `domain/repositories/transfer_repository.dart` | Bản hợp đồng quy định các hàm nghiệp vụ chuyển tiền cho tầng UI. |
| `data/dto/create_transfer_request.dart` & `convert_currency_request.dart` | Đóng gói dữ liệu gửi lên API tạo chuyển tiền và xem trước quy đổi. |
| `data/services/transfer_api_service.dart` | Trực tiếp gọi HTTP API bằng `Dio` tới `/transfers`, `/transfers/convert`, `/transfers/:id`. |
| `data/repositories/transfer_repository_impl.dart` | Kết nối `TransferApiService` với các mô hình Domain. |

#### B. Phía Backend (`finora_be/src/modules/transfers/`)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `transfers.module.ts` | Đăng ký module Transfers, kết nối với `AccountsModule`, `ExchangeRatesModule`, `AuditLogsModule`, `SettingsModule`. |
| `transfers.controller.ts` | Tiếp nhận 4 endpoint: `POST /transfers`, `POST /transfers/convert`, `GET /transfers`, `GET /transfers/:id`. |
| `transfers.service.ts` | **Trung tâm nghiệp vụ chuyển tiền**: kiểm tra PIN, xác thực 2 tài khoản, gọi quy đổi tỷ giá nếu khác tiền, cập nhật số dư an toàn trong DB transaction, ghi Audit Log và phát sự kiện. |
| `repositories/transfer.repository.ts` | Truy vấn bảng `transfers` (tìm theo ID, lấy lịch sử phân trang theo quyền tài khoản nguồn/đích). |
| `entities/transfer.entity.ts` | Định nghĩa bảng `transfers` (TK nguồn, TK đích, TK chịu phí, phí, số tiền & tiền tệ đi/đến, tỷ giá áp dụng, ngày chuyển, ghi chú). |
| `mapper/transfer.mapper.ts` | Chuyển đổi entity `Transfer` và kết quả xem trước FX thành response JSON trả về cho App. |
| `dto/request/*.ts` (`create-transfer.dto.ts`, `convert-currency.dto.ts`, `transfer-query.dto.ts`) | Kiểm tra hợp lệ dữ liệu đầu vào (UUID 2 tài khoản, số tiền > 0, phí >= 0, PIN nếu có, bộ lọc). |
| `dto/response/*.ts` (`transfer-response.dto.ts`, `convert-preview-response.dto.ts`) | Định nghĩa dữ liệu trả về cho giao dịch chuyển tiền và bảng xem trước quy đổi. |
| `transfers.constant.ts` & `exceptions/transfer.exception.ts` | Mã lỗi và ngoại lệ khi không tìm thấy hoặc không có quyền xem giao dịch chuyển tiền. |

---

### 6.2. Module Tỷ giá & Quy đổi tiền tệ (`Exchange Rates`)

#### A. Phía Flutter (`finora_mb/lib/features/exchange_rates/`)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `presentation/screens/exchange_rates_screen.dart` | **Màn hình Quy đổi tiền tệ & Tỷ giá**: Ghép bộ quy đổi trực tiếp, bảng tỷ giá phổ biến, nút chuyển sang Ví đa tiền tệ và cài đặt tiền tệ mặc định. |
| `presentation/widgets/currency_converter_card.dart` | Khối nhập số tiền và hiển thị kết quả quy đổi theo thời gian thực kèm thông báo nguồn tỷ giá (`live` / `cache` / `fallback`). |
| `presentation/widgets/currency_picker_bottom_sheet.dart` | Bảng tìm kiếm và chọn loại tiền tệ (VND, USD, EUR, JPY…). |
| `presentation/widgets/swap_currency_button.dart` | Nút xoay 180° đảo chiều nhanh 2 đồng tiền đang quy đổi. |
| `presentation/widgets/popular_rates_table.dart` | Bảng liệt kê tỷ giá các ngoại tệ phổ biến so với VND kèm % biến động tham chiếu; chạm vào để chọn nhanh cặp tiền. |
| `presentation/widgets/transfer_wallet_cta_button.dart` | Nút bấm mở nhanh màn hình Chuyển tiền nội bộ (`/transfer`). |
| `presentation/widgets/default_currency_card.dart` | Thẻ xem và đổi đơn vị tiền tệ mặc định của người dùng. |
| `presentation/providers/exchange_rate_providers.dart` | Cung cấp `ExchangeRateApiService` và `ExchangeRateRepository`. |
| `presentation/providers/currency_converter_provider.dart` & `currency_converter_state.dart` | Quản lý trạng thái bộ quy đổi (chờ 300ms khi gõ, đảo chiều tức thì, gọi API cập nhật). |
| `presentation/providers/popular_rates_provider.dart` | Tải và làm mới danh sách tỷ giá các ngoại tệ phổ biến so với VND. |
| `domain/models/exchange_rate.dart`, `currency_conversion_result.dart`, `currency_item.dart` | Các mô hình biểu diễn tỷ giá, kết quả quy đổi và danh mục tiền tệ hỗ trợ. |
| `domain/repositories/exchange_rate_repository.dart` | Bản hợp đồng định nghĩa các thao tác lấy tỷ giá và quy đổi tiền. |
| `data/dto/exchange_rate_response_dto.dart` & `convert_currency_response_dto.dart` | Chuyển đổi JSON tỷ giá/quy đổi từ Backend sang mô hình Flutter. |
| `data/services/exchange_rate_api_service.dart` | Gọi HTTP API bằng `Dio` tới `GET /exchange-rates/:from/:to`. |
| `data/repositories/exchange_rate_repository_impl.dart` | Thực thi `ExchangeRateRepository` và dự phòng bảng tỷ giá VND cục bộ nếu mất mạng. |

#### B. Phía Backend (`finora_be/src/modules/exchange-rates/` & Cấu hình)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `exchange-rates.module.ts` | Đăng ký và xuất (`export`) `ExchangeRatesService` để `TransfersModule` (và các module khác) sử dụng. |
| `exchange-rates.controller.ts` | Tiếp nhận API `GET /exchange-rates/:from/:to` (tự động nhận biết có `?amount=` hay không để trả tỷ giá hoặc kết quả quy đổi). |
| `exchange-rates.service.ts` | **Trung tâm xử lý tỷ giá**: quản lý cache 2 tầng (Redis + RAM), gọi API tỷ giá mở bên ngoài và kích hoạt 2 tầng dự phòng nếu mất kết nối. |
| `exchange-rates.constant.ts` & `src/config/exchange-rate.config.ts` | Khai báo URL API tỷ giá mặc định (`open.er-api.com`), thời gian lưu cache (1 giờ), timeout (5 giây) và bảng tỷ giá dự phòng quy chiếu qua USD (`FALLBACK_RATES_TO_USD`). |
| `dto/request/exchange-rate-query.dto.ts` & `dto/response/exchange-rate-response.dto.ts` | Kiểm tra tham số `?amount=` và định nghĩa cấu trúc JSON tỷ giá/quy đổi trả về. |
| `exceptions/exchange-rate.exception.ts` | Báo lỗi rõ ràng khi mã tiền tệ không đúng chuẩn ISO 3 ký tự. |

#### C. Các Module liên kết trực tiếp khác
| File / Module | Vai trò khi phối hợp |
| :--- | :--- |
| `finora_be/src/modules/accounts/accounts.service.ts` | Xác thực quyền ghi cả 2 ví (`validateTransferAccounts`) và khóa tài khoản theo thứ tự UUID tăng dần để trừ/cộng số dư an toàn (`executeTransferBalances`). |
| `finora_be/src/modules/settings/settings.service.ts` | Kiểm tra mã PIN bảo mật (`verifyActionPin`) trước khi cho phép chuyển tiền. |
| `finora_be/src/modules/audit-logs/audit-logs.service.ts` | Ghi nhật ký mỗi giao dịch chuyển tiền thành công. |
| `finora_mb/lib/features/transactions/presentation/screens/create_transaction_screen.dart` | Tích hợp tab **Chuyển khoản** gọi trực tiếp vào `POST /transfers` thông qua `TransactionApiService.createTransfer`. |
| `finora_mb/lib/app/router/app_router.dart` & `route_names.dart` | Khai báo route `/transfer`, `/transfers`, `/transfers/:id` và `/exchange-rates`. |
