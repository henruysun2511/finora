# TÀI LIỆU NGHIỆP VỤ & ĐẶC TẢ CHI TIẾT MODULE CHUYỂN TIỀN & QUY ĐỔI TIỀN TỆ (TRANSFERS & CURRENCY EXCHANGE)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Căn cứ kỹ thuật: Modules `transfers` & `exchange-rates` (`finora_be`) kết hợp `transfers` & `exchange_rates` (`finora_mb`)*

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò
Module **Chuyển tiền giữa các tài khoản & Quy đổi ngoại tệ (Transfers & Currency Exchange)** giải quyết bài toán luân chuyển dòng tiền nội bộ trong hệ sinh thái FINORA:
* **Không làm thay đổi tổng tài sản ròng (Net Worth Neutral)**:
  - Bản chất việc chuyển tiền nội bộ giữa các tài khoản của người dùng (ví dụ: rút tiền từ Techcombank về Tiền mặt, nạp tiền từ MB Bank vào Ví tiết kiệm) **không phải là Thu nhập (`INCOME`) hay Chi tiêu (`EXPENSE`)**.
  - Tổng tài sản ròng của người dùng được bảo toàn (ngoại trừ khoản phí giao dịch `fee` nếu có).
* **Hỗ trợ Đa tiền tệ & Quy đổi Tỷ giá thời gian thực (Multi-Currency & FX Conversion)**:
  - Cho phép luân chuyển tiền giữa các tài khoản có loại tiền tệ khác nhau (ví dụ: từ tài khoản `VND` sang tài khoản `USD`, `EUR`, `JPY`, `GBP`).
  - Hệ thống tự động truy vấn tỷ giá hối đoái thời gian thực, lưu lại tỷ giá tham chiếu (`exchangeRate`) tại thời điểm giao dịch để đảm bảo tính minh bạch và bất biến của sổ cái kế toán.
* **Cơ chế Phí giao dịch độc lập (`fee` & `feeAccountId`)**:
  - Hỗ trợ khấu trừ phí chuyển khoản (ví dụ phí rút tiền ATM, phí liên ngân hàng).
  - Phí có thể trừ trực tiếp vào tài khoản nguồn (`fromAccountId`) hoặc trích từ một tài khoản chỉ định riêng (`feeAccountId`).

---

### 1.2. Luồng Nghiệp vụ Chuyển tiền & Quy đổi Tỷ giá (Mermaid Flowchart)

```mermaid
flowchart TD
    Start(["Người dùng mở form Chuyển tiền"]) --> SelectAcc["Chọn Tài khoản Nguồn & Tài khoản Đích"]
    SelectAcc --> CheckSame{"fromAccount == toAccount ?"}
    CheckSame -->|Đúng| ErrSame["Báo lỗi: Hai tài khoản phải khác nhau"]
    CheckSame -->|Sai| InputAmount["Nhập số tiền chuyển & Phí giao dịch"]

    InputAmount --> CheckCurrency{"fromCurrency == toCurrency ?"}
    
    CheckCurrency -->|Cùng loại tiền tệ| SameCurrFlow["Tỷ giá: 1.0 <br/> toAmount = fromAmount"]
    CheckCurrency -->|Khác loại tiền tệ| FXFlow["Gọi API Quy đổi: GET /exchange-rates/:from/:to <br/> Tính: toAmount = fromAmount * rate"]
    
    SameCurrFlow --> Preview["Hiển thị Preview: Số tiền nhận & Phí"]
    FXFlow --> Preview

    Preview --> Submit["Bấm 'Xác nhận chuyển tiền'"]
    Submit --> CheckPIN{"Người dùng có bật bảo mật PIN?"}
    
    CheckPIN -->|Có| InputPIN["Yêu cầu nhập mã PIN (4-6 số)"]
    InputPIN --> VerifyPIN{"Mã PIN hợp lệ?"}
    VerifyPIN -->|Sai| ErrPIN["Ném InvalidActionPinException"]
    VerifyPIN -->|Đúng| ExecTx
    CheckPIN -->|Không| ExecTx

    subgraph ACID_TX["Database ACID Transaction (Pessimistic Write Lock)"]
        ExecTx["Bắt đầu Transaction"] --> LockAcc["SELECT FOR UPDATE (fromAccount, toAccount, feeAccount)"]
        LockAcc --> CheckBalance{"Số dư fromAccount >= fromAmount (+ fee) ?"}
        CheckBalance -->|Không đủ| RollbackErr["Rollback: InsufficientBalanceException"]
        CheckBalance -->|Đủ| UpdateBal["Trừ tiền fromAccount <br/> Cộng tiền toAccount <br/> Trừ phí feeAccount (nếu có)"]
        UpdateBal --> SaveTransfer["Lưu bản ghi vào bảng 'transfers'"]
    end

    SaveTransfer --> Commit["Commit Transaction"]
    Commit --> PostProcess["Ghi Audit Log & Bắn Socket Realtime Balance Update"]
    PostProcess --> Success(["Hoàn tất: Điều hướng đến Màn hình Thành công / Lịch sử"])
```

---

### 1.3. Nguyên tắc Kế toán Ghi sổ Kép & Bảo toàn Toàn vẹn (ACID & Dual Ledger)
1. **Pessimistic Write Lock (`SELECT FOR UPDATE`)**:
   - Khi thực hiện chuyển tiền, hệ thống khóa ghi trên 2 tài khoản (nguồn và đích) để ngăn ngừa hiện tượng tranh chấp điều kiện race-condition hoặc rút tiền đồng thời.
2. **Khấu trừ Số dư Chính xác**:
   - $\text{Balance}_{\text{from}} = \text{Balance}_{\text{from}} - \text{fromAmount} - (\text{isFeeDeductedFromSource} ? \text{fee} : 0)$
   - $\text{Balance}_{\text{to}} = \text{Balance}_{\text{to}} + \text{toAmount}$
   - Nếu có `feeAccountId` riêng biệt: $\text{Balance}_{\text{fee}} = \text{Balance}_{\text{fee}} - \text{fee}$.
3. **Bất biến Tỷ giá Áp dụng (FX Snapshot)**:
   - Tỷ giá áp dụng (`exchangeRate`) được lưu vĩnh viễn trong bản ghi `Transfer`. Ngay cả khi thị trường ngoại hối biến động sau đó, báo cáo kế toán và lịch sử giao dịch vẫn giữ nguyên giá trị lịch sử ban đầu.

---

## 2. DANH SÁCH TỔNG QUÁT CÁC APIS HỆ THỐNG

```
[Phân hệ Chuyển tiền - /api/v1/transfers]
  ├── POST   /api/v1/transfers          ──► Tạo giao dịch chuyển tiền (Có kiểm tra PIN, số dư, FX)
  ├── POST   /api/v1/transfers/convert  ──► Preview tính toán quy đổi tỷ giá & số tiền nhận trước khi bấm chuyển
  ├── GET    /api/v1/transfers          ──► Lấy lịch sử chuyển tiền có phân trang, lọc theo ví/tài khoản
  └── GET    /api/v1/transfers/:id      ──► Xem chi tiết giao dịch chuyển tiền cụ thể

[Phân hệ Tỷ giá & Ngoại tệ - /api/v1/exchange-rates]
  └── GET    /api/v1/exchange-rates/:from/:to ──► Tra cứu tỷ giá giữa 2 đồng tiền hoặc quy đổi số tiền trực tiếp
```

---

## 3. ĐẶC TẢ CHI TIẾT NGHIỆP VỤ TỪNG API

---

### API 1: `POST /api/v1/transfers` — Tạo giao dịch chuyển tiền giữa 2 tài khoản

* **Mô tả nghiệp vụ**: Thực hiện trích tiền từ tài khoản nguồn và nạp vào tài khoản đích. Hỗ trợ tự động chuyển đổi tiền tệ theo tỷ giá thời gian thực nếu 2 tài khoản khác mã tiền tệ, đồng thời khấu trừ phí giao dịch nếu có.
* **Ngữ cảnh sử dụng trên UI**: Khi người dùng nhấn nút **"Xác nhận chuyển tiền"** trên màn hình `TransferFormScreen`.
* **Xác thực & Quyền**: Yêu cầu Bearer Token (`JwtAuthGuard`) và quyền hệ thống `transfers:create`.

#### Input Specification (`CreateTransferDto`)
| Trường dữ liệu | Kiểu | Bắt buộc | Mặc định | Ràng buộc nghiệp vụ & Mô tả |
| :--- | :--- | :---: | :---: | :--- |
| `fromAccountId` | UUID | Có | - | ID tài khoản nguồn trích tiền. Phải thuộc quyền sở hữu của người dùng. |
| `toAccountId` | UUID | Có | - | ID tài khoản đích nhận tiền. Phải khác `fromAccountId`. |
| `amount` | Number | Có | - | Số tiền chuyển (> 0, tối đa 2 chữ số thập phân, theo đơn vị của `fromAccount`). |
| `fee` | Number | Không | `0` | Phí chuyển khoản ($\ge 0$). |
| `feeAccountId` | UUID | Không | `fromAccountId` | ID tài khoản thanh toán tiền phí. Mặc định trích từ `fromAccountId`. |
| `note` | String | Không | - | Ghi chú chuyển tiền (Tối đa 500 ký tự). |
| `transferDate` | ISO String | Không | Hiện tại | Thời điểm giao dịch phát sinh. |
| `pin` | String | Không | - | Mã PIN xác thực 4-6 chữ số (Bắt buộc nếu user bật bảo vệ giao dịch). |

#### Logic xử lý Step-by-Step Backend
1. **Kiểm tra PIN bảo mật**:
   - Gọi `SettingsService.verifyActionPin(userId, dto.pin)`. Nếu user đã bật bảo mật mà không gửi PIN hoặc PIN sai $\rightarrow$ Ném `InvalidActionPinException` (400).
2. **Xác thực Tài khoản nguồn & đích (`validateTransferAccounts`)**:
   - Nếu `fromAccountId === toAccountId` $\rightarrow$ Ném `TransferToSameAccountException` (400).
   - Truy vấn thông tin `fromAccount` và `toAccount` kèm kiểm tra quyền sở hữu của `userId`.
   - Nếu tài khoản không tồn tại hoặc bị xóa $\rightarrow$ Ném `AccountNotFoundException` (404).
   - Nếu người dùng không có quyền truy cập vào ví chứa tài khoản $\rightarrow$ Ném `AccountAccessDeniedException` (403).
3. **Tính toán Tỷ giá & Số tiền nhận (`toAmount`)**:
   - Nếu `fromAccount.currency == toAccount.currency`:
     - $\text{exchangeRate} = 1.0$
     - $\text{toAmount} = \text{dto.amount}$
   - Nếu `fromAccount.currency != toAccount.currency`:
     - Gọi `ExchangeRatesService.convert(dto.amount, fromCurrency, toCurrency)`.
     - Nhận về `fx.rate` và `fx.convertedAmount`.
     - $\text{exchangeRate} = \text{fx.rate}$
     - $\text{toAmount} = \text{fx.convertedAmount}$
4. **Thực thi trong Database Transaction ACID (`executeTransferBalances`)**:
   - Áp dụng `SELECT FOR UPDATE` trên các tài khoản liên quan.
   - Kiểm tra số dư tài khoản nguồn: $\text{balance}_{\text{from}} \ge \text{amount} + (\text{feeAccountId} == \text{fromAccountId} ? \text{fee} : 0)$. Nếu không đủ $\rightarrow$ Ném `InsufficientBalanceException` (400).
   - Nếu có `feeAccountId` riêng biệt: Kiểm tra số dư tài khoản phí $\ge \text{fee}$.
   - Trừ tiền tài khoản nguồn, cộng tiền tài khoản đích, trừ tiền tài khoản phí (nếu có).
   - Tạo bản ghi mới trong bảng `transfers` lưu đầy đủ snapshot: `fromAmount`, `fromCurrency`, `toAmount`, `toCurrency`, `exchangeRate`, `fee`, `transferDate`.
5. **Ghi Audit Log & Phát sự kiện Realtime**:
   - Ghi nhật ký vào `audit_logs` với action `CREATE`, entity `TRANSFER`.
   - Bắn sự kiện WebSocket `EVENT_WALLET_BALANCE_UPDATED` để cập nhật số dư tức thì trên màn hình các thiết bị khác.
   - Bắn sự kiện `EVENT_NET_WORTH_CHANGED` để đồng bộ lại tài sản ròng.

#### Output Specification (`TransferResponseDto`)
```json
{
  "statusCode": 201,
  "message": "Chuyển tiền thành công",
  "data": {
    "id": "c1d2e3f4-a5b6-7c8d-9e0f-1a2b3c4d5e6f",
    "fromAccountId": "8a3e9c1e-6f6d-4a54-9b3f-2d6a0f0e8c11",
    "toAccountId": "9b4f0d2f-7a7e-5b65-0c4a-3e7b1a1f9d22",
    "fromAccount": {
      "id": "8a3e9c1e-6f6d-4a54-9b3f-2d6a0f0e8c11",
      "name": "Tài khoản MB Bank",
      "currency": "VND",
      "balance": 15000000
    },
    "toAccount": {
      "id": "9b4f0d2f-7a7e-5b65-0c4a-3e7b1a1f9d22",
      "name": "Ví PayPal USD",
      "currency": "USD",
      "balance": 650.50
    },
    "fromAmount": 2545000,
    "fromCurrency": "VND",
    "toAmount": 100.00,
    "toCurrency": "USD",
    "exchangeRate": 0.00003929,
    "fee": 5000,
    "feeAccountId": "8a3e9c1e-6f6d-4a54-9b3f-2d6a0f0e8c11",
    "note": "Nạp tiền PayPal đi du lịch",
    "transferDate": "2026-11-27T14:30:00.000Z",
    "createdAt": "2026-11-27T14:30:00.000Z"
  }
}
```

---

### API 2: `POST /api/v1/transfers/convert` — Preview tính toán quy đổi trước khi chuyển

* **Mô tả nghiệp vụ**: Cho phép client gửi thông tin dự kiến chuyển tiền (nguồn, đích, số tiền) để backend tính toán số tiền đích sẽ nhận được, tỷ giá tham chiếu và kiểm tra tính khả thi trước khi người dùng bấm xác nhận.
* **Ngữ cảnh sử dụng trên UI**: Kích hoạt tự động (Debounce 300ms) khi người dùng đang nhập số tiền trên `TransferFormScreen` hoặc khi chọn tài khoản khác loại tiền tệ.

#### Input Specification (`ConvertCurrencyDto`)
| Trường dữ liệu | Kiểu | Bắt buộc | Mô tả |
| :--- | :--- | :---: | :--- |
| `fromAccountId` | UUID | Có | ID tài khoản nguồn |
| `toAccountId` | UUID | Có | ID tài khoản đích |
| `amount` | Number | Có | Số tiền dự kiến chuyển (> 0) |

#### Output Specification (`ConvertPreviewResponseDto`)
```json
{
  "statusCode": 200,
  "message": "Tính toán tỷ giá quy đổi thành công",
  "data": {
    "fromCurrency": "VND",
    "toCurrency": "USD",
    "originalAmount": 2545000,
    "convertedAmount": 100.00,
    "exchangeRate": 0.00003929,
    "inverseRate": 25450,
    "rateTimestamp": "2026-11-27T14:25:00.000Z",
    "isEstimated": false
  }
}
```

---

### API 3: `GET /api/v1/transfers` — Lấy danh sách lịch sử chuyển tiền

* **Mô tả nghiệp vụ**: Truy vấn danh sách các giao dịch chuyển tiền đã thực hiện, hỗ trợ phân trang và lọc theo tài khoản.
* **Ngữ cảnh sử dụng trên UI**: Màn hình `TransferHistoryScreen` hoặc xem lịch sử luân chuyển tiền bên trong `WalletDetailScreen`.

#### Input Query Parameters (`TransferQueryDto`)
| Tham số | Kiểu | Bắt buộc | Mặc định | Mô tả |
| :--- | :--- | :---: | :---: | :--- |
| `walletId` | UUID | Không | - | Lọc theo ví nguồn/đích |
| `accountId` | UUID | Không | - | Lọc các giao dịch có liên quan đến tài khoản này (làm nguồn HOẶC đích) |
| `fromDate` | ISO Date | Không | - | Lọc từ ngày |
| `toDate` | ISO Date | Không | - | Lọc đến ngày |
| `page` | Number | Không | `1` | Trang hiện tại (tối thiểu 1) |
| `limit` | Number | Không | `20` | Số lượng mục trên trang (1 - 100) |

---

### API 4: `GET /api/v1/exchange-rates/:from/:to` — Tra cứu tỷ giá & Quy đổi tiền tệ

* **Mô tả nghiệp vụ**: Cung cấp tiện ích tra cứu tỷ giá giữa 2 đồng tiền bất kỳ theo chuẩn ISO 4217 (USD, VND, EUR, JPY, GBP, SGD...). Nếu truyền thêm tham số `amount`, hệ thống trả về kết quả quy đổi trực tiếp.
* **Cơ chế Caching 2 tầng (High Performance 2-tier Cache)**:
  - **Tầng 1 (Redis)**: Tỷ giá được cache với TTL 3600 giây (`CACHE_TTL_SECONDS = 3600`).
  - **Tầng 2 (Local In-Memory Cache)**: Dự phòng khi Redis bị gián đoạn.
  - **Fallback tĩnh**: Nếu mất kết nối mạng quốc tế, hệ thống tự động fallback về bảng tỷ giá cơ sở `FALLBACK_RATES_TO_USD` để đảm bảo app không bị crash.

#### Input Specification
- **Path Parameters**:
  - `from`: Mã tiền tệ gốc (3 ký tự in hoa, ví dụ: `USD`, `VND`).
  - `to`: Mã tiền tệ đích (3 ký tự in hoa, ví dụ: `VND`, `EUR`).
- **Query Parameters**:
  - `amount` (Tùy chọn): Số tiền cần quy đổi.

#### Output Response (`ExchangeRateResponseDto` / `ConvertCurrencyResponseDto`)
```json
{
  "statusCode": 200,
  "message": "Tính toán quy đổi tiền tệ thành công",
  "data": {
    "from": "USD",
    "to": "VND",
    "rate": 25450,
    "inverseRate": 0.00003929,
    "amount": 100,
    "convertedAmount": 2545000,
    "updatedAt": "2026-11-27T14:20:00.000Z",
    "source": "live",
    "isEstimated": false
  }
}
```

---

## 4. MA TRẬN XỬ LÝ LỖI & MÃ NGOẠI LỆ (EXCEPTION HANDLING)

| Mã lỗi HTTP | Tên Exception Class | Nguyên nhân phát sinh | Thông điệp phản hồi người dùng |
| :---: | :--- | :--- | :--- |
| **400** | `TransferToSameAccountException` | `fromAccountId === toAccountId` | Tài khoản nguồn và đích không được trùng nhau. |
| **400** | `InsufficientBalanceException` | Số dư tài khoản nguồn < số tiền chuyển (+ phí) | Số dư tài khoản nguồn không đủ để thực hiện chuyển tiền. |
| **400** | `InvalidActionPinException` | Nhập sai mã PIN bảo mật giao dịch | Mã PIN bảo mật không chính xác. Vui lòng thử lại. |
| **400** | `UnsupportedCurrencyException` | Mã tiền tệ không đúng định dạng 3 ký tự ISO | Mã tiền tệ không được hỗ trợ hoặc không hợp lệ. |
| **403** | `AccountAccessDeniedException` | User không có quyền trên tài khoản chuyển | Bạn không có quyền truy cập hoặc thực hiện giao dịch trên tài khoản này. |
| **404** | `AccountNotFoundException` | Không tìm thấy tài khoản nguồn/đích | Tài khoản nguồn hoặc tài khoản đích không tồn tại trên hệ thống. |
| **404** | `TransferNotFoundException` | Truy vấn `id` giao dịch chuyển tiền không tồn tại | Không tìm thấy thông tin giao dịch chuyển tiền này. |

---

## 5. BẢNG ÁNH XẠ MÃ NGUỒN (SOURCE CODE TRACEABILITY)

| Thành phần | Đường dẫn Mobile (`finora_mb`) | Đường dẫn Backend (`finora_be`) |
| :--- | :--- | :--- |
| **Form chuyển tiền** | [`transfer_form_screen.dart`](file:///f:/Project/FINORA/finora_mb/lib/features/transfers/presentation/screens/transfer_form_screen.dart) | [`transfers.controller.ts`](file:///f:/Project/FINORA/finora_be/src/modules/transfers/transfers.controller.ts) |
| **Dịch vụ chuyển tiền** | [`transfer_api_service.dart`](file:///f:/Project/FINORA/finora_mb/lib/features/transfers/data/services/transfer_api_service.dart) | [`transfers.service.ts`](file:///f:/Project/FINORA/finora_be/src/modules/transfers/transfers.service.ts) |
| **Entity / Model** | [`transfer.dart`](file:///f:/Project/FINORA/finora_mb/lib/features/transfers/domain/models/transfer.dart) | [`transfer.entity.ts`](file:///f:/Project/FINORA/finora_be/src/modules/transfers/entities/transfer.entity.ts) |
| **Bộ quy đổi tỷ giá** | [`exchange_rates_screen.dart`](file:///f:/Project/FINORA/finora_mb/lib/features/exchange_rates/presentation/screens/exchange_rates_screen.dart) | [`exchange-rates.service.ts`](file:///f:/Project/FINORA/finora_be/src/modules/exchange-rates/exchange-rates.service.ts) |
| **Card Preview FX** | [`convert_preview_card.dart`](file:///f:/Project/FINORA/finora_mb/lib/features/transfers/presentation/widgets/convert_preview_card.dart) | [`convert-preview-response.dto.ts`](file:///f:/Project/FINORA/finora_be/src/modules/transfers/dto/response/convert-preview-response.dto.ts) |
