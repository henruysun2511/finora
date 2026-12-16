# TÀI LIỆU NGHIỆP VỤ & KẾ HOẠCH TRIỂN KHAI MODULE CHUYỂN TIỀN GIỮA CÁC TÀI KHOẢN & TỶ GIÁ (TRANSFERS & EXCHANGE RATES)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò

Module hỗ trợ ghi nhận việc luân chuyển tiền giữa các tài khoản trong FINORA và tra cứu tỷ giá phục vụ quy đổi:

1. Chuyển giữa các tài khoản cùng tiền tệ, ví dụ tài khoản ngân hàng sang tiền mặt.
2. Chuyển giữa các tài khoản khác tiền tệ, tính số tiền nhận và lưu tỷ giá áp dụng.
3. Ghi nhận phí chuyển tiền, mặc định trừ tại nguồn hoặc chọn tài khoản trả phí riêng.
4. Xem trước kết quả quy đổi, kiểm tra số dư và xác thực PIN theo cấu hình người dùng.
5. Tra cứu tỷ giá, xem lịch sử và chi tiết các lần chuyển đã ghi nhận.

Đây là **ghi sổ chuyển tiền trong ứng dụng**, không phải lệnh chuyển khoản được gửi đến ngân hàng hoặc sàn ngoại hối. Xác nhận thành công biểu thị số dư và lịch sử FINORA đã được cập nhật.

### 1.2. Phạm vi & Nguyên tắc tài chính

- Tài khoản nguồn và đích phải khác nhau; người thao tác có quyền ghi trên cả hai ví chứa tài khoản.
- Chuyển tiền nội bộ không phải khoản `INCOME`/`EXPENSE` thông thường. Bản ghi được lưu ở `transfers`, không giả lập bằng hai giao dịch thu/chi độc lập.
- Với cùng tiền tệ, tổng số dư hai tài khoản không đổi nếu không có phí. Với ngoại tệ, cần so sánh giá trị theo cùng cơ sở định giá; không cộng trực tiếp các đơn vị VND, USD, EUR.
- Chuyển giữa ví cá nhân và ví chung chỉ bảo toàn trong phạm vi tài khoản được xét. Không mặc định tổng tài sản riêng của từng thành viên ví chung đều bất biến.
- Module hiện có luồng tạo, xem trước, tra cứu và đọc lịch sử; chưa có luồng sửa, xóa hoặc đảo chuyển tiền được triển khai trong Service hiện tại.
- Các mục **Cần hoàn thiện** và **Đề xuất** là yêu cầu chưa được bảo đảm trong mã nguồn. Checkbox đã đánh dấu xác nhận có cấu phần, không xác nhận kiểm thử hoặc triển khai production.

---

## 2. QUY TẮC NGHIỆP VỤ CHI TIẾT (BUSINESS RULES)

### 2.1. Tài khoản, Số tiền & Quyền truy cập

| Nội dung | Quy tắc |
| :--- | :--- |
| Tài khoản nguồn/đích | Tồn tại, chưa lưu trữ, khác nhau và người thao tác có quyền ghi trên cả hai ví |
| Số tiền chuyển | Tính theo tiền tệ nguồn; tối thiểu 0,01, tối đa 2 chữ số thập phân; DTO hiện giới hạn 999.999.999.999,99 |
| Phí | Không âm, tối đa 2 chữ số thập phân; mặc định 0; DTO hiện giới hạn 999.999.999,99 |
| Tiền tệ | Lấy từ tài khoản, không tin mã tiền client tự khai báo để cập nhật số dư |
| Ghi chú | Tùy chọn, trim và tối đa 500 ký tự |
| Ngày chuyển | ISO date nếu truyền; mặc định hiện tại, khác ngày tạo bản ghi |
| Permission hệ thống | Tạo cần `TRANSFERS_CREATE`; đọc/xem trước cần `TRANSFERS_READ`; tra tỷ giá cần `EXCHANGE_RATES_READ` |
| Quyền ví | Chủ ví hoặc thành viên được quyền ghi mới được thực hiện; chỉ có quyền hệ thống chưa đủ |

Số dư kiểm tra tại giao diện chỉ giúp phát hiện lỗi sớm; server phải đọc số dư mới nhất sau khi khóa tài khoản. Không cho chuyển vượt số dư hoặc ghi dở dang một đầu tài khoản.

**Cần hoàn thiện**: Kiểm tra kết quả quy đổi sau làm tròn vẫn dương, hữu hạn và vừa cột tiền; kiểm tra số dư sau cộng tiền không vượt giới hạn DB. Chốt quy tắc ngày tương lai và thống nhất biên ngày/múi giờ khi lọc lịch sử.

### 2.2. Chuyển cùng tiền tệ

Gọi `A` là số tiền chuyển, `F` là phí:

- `exchangeRate = 1`, `toAmount = A`.
- Không cần gọi nhà cung cấp tỷ giá.
- Nếu phí trả từ nguồn: `nguồn sau = nguồn trước - A - F`; `đích sau = đích trước + A`.
- Nếu phí trả từ tài khoản thứ ba: nguồn giảm `A`, đích tăng `A`, tài khoản phí giảm `F`.

Ví dụ nguồn 2.000.000đ, đích 500.000đ, chuyển 300.000đ và phí nguồn 5.000đ: nguồn còn 1.695.000đ, đích 800.000đ; tổng giảm đúng 5.000đ.

### 2.3. Chuyển khác tiền tệ & Tỷ giá áp dụng

- Chiều tỷ giá: `rate` là số đơn vị tiền đích cho **1 đơn vị tiền nguồn**.
- `toAmount = round2(fromAmount × rate)`; `inverseRate = 1 / rate`.
- Đổi chiều nguồn/đích phải lấy lại tỷ giá theo chiều mới; không tái sử dụng số tiền nhận hoặc preview cũ.
- Tỷ giá và số tiền nhận thực tế được tính lại ở server khi xác nhận, không nhận kết quả client làm giá trị ghi sổ.
- Lưu snapshot `fromAmount`, `fromCurrency`, `toAmount`, `toCurrency`, `exchangeRate` trong Transfer. Tỷ giá thị trường thay đổi không được viết lại giao dịch cũ.

Ví dụ **giả định** tỷ giá 1 USD = 25.000 VND: chuyển 100 USD thì nhận 2.500.000 VND trước khi xét phí. Đây là ví dụ tính toán, không phải tỷ giá hiện hành.

**Cần hoàn thiện**: Chọn số chữ số thập phân theo tiền tệ thay vì mặc định 2 cho mọi đồng tiền; bảo đảm giá trị tỷ giá lưu `decimal(24,12)` đủ để đối chiếu số tiền lịch sử. Không mặc định giá trị tài sản quy đổi luôn bất biến tuyệt đối khi có làm tròn, phí hoặc cơ sở định giá khác.

### 2.4. Xem trước & Chống chấp nhận tỷ giá ngoài ý muốn

- Preview chỉ tính tiền nhận, không giữ tiền, không khóa tỷ giá, không tạo Transfer.
- Khi đổi tài khoản hoặc số tiền, preview cũ hết hiệu lực và cần tính lại.
- Backend có trường `expectedToAmount`: nếu được gửi, server so sánh với tiền nhận mới ở độ chính xác 2 chữ số; khác nhau thì từ chối để người dùng xem lại.
- Trường này **tùy chọn**, không phải cơ chế giữ báo giá. Nếu client bỏ qua, server hiện vẫn chuyển theo kết quả vừa tính lại.
- Tra cứu quy đổi theo mã tiền không kiểm tra số dư tài khoản; preview theo tài khoản có kiểm tra tài khoản/quyền nhưng không bảo đảm đủ số dư đến lúc xác nhận, cũng chưa tính đầy đủ phí.

**Cần hoàn thiện**: DTO mobile `CreateTransferRequest` hiện chưa gửi `expectedToAmount`; form chuyển riêng cũng chưa thu PIN hoặc chọn phí dù backend có hỗ trợ. Cần đồng bộ cả form chuyển riêng và tab chuyển tiền trong form thu chi, không chỉ hoàn thiện một điểm vào.

### 2.5. Phí & Tài khoản trả phí

- Không chọn tài khoản phí: trừ phí ở nguồn; Transfer hiện lưu `feeAccountId = null`, nghĩa nghiệp vụ là dùng tài khoản nguồn.
- Chọn nguồn làm tài khoản phí: trừ `A + F` ở nguồn, không trừ phí lần thứ hai.
- Chọn tài khoản thứ ba: nguồn cần đủ `A`, tài khoản phí cần đủ `F`.
- Nếu tài khoản phí chính là đích, code hiện kiểm tra đích đủ phí **trước khi cộng tiền nhận**, rồi mới trừ phí và cộng tiền. Không mặc định có thể dùng ngay tiền đang nhận để trả phí.
- Phải kiểm tra quyền ghi và tiền tệ của tài khoản trả phí; không được phép trừ tiền từ tài khoản không thuộc phạm vi người thao tác.

**Cần hoàn thiện**:

- Luồng hiện khóa và kiểm tra tồn tại/lưu trữ của tài khoản phí, nhưng chưa thấy kiểm tra quyền ghi ví phí khi khác nguồn/đích. Cần bổ sung trước khi mở lựa chọn này rộng rãi.
- Chưa có `feeCurrency` snapshot; chưa có quy đổi phí riêng. Cần chốt phí tính theo đồng tiền tài khoản nào, hiển thị rõ và từ chối cấu hình không hợp lệ; không trừ cùng một số `F` như thể USD và VND tương đương.
- Phí hiện được trừ trực tiếp vào số dư và lưu trên Transfer; chưa thấy tạo giao dịch EXPENSE phí hoặc đồng bộ ngân sách phí. Báo cáo cần tính phí đúng một lần theo quy tắc thống nhất.

### 2.6. Nguồn tỷ giá, Cache & Dữ liệu ước tính

Thứ tự xử lý backend hiện tại:

1. Chuẩn hóa mã tiền bằng trim/chữ hoa; kiểm tra mẫu 3 chữ cái.
2. Nếu cùng mã thì trả tỷ giá 1:1, không gọi mạng.
3. Đọc cache Redis, nếu không lấy được thì thử Map trong bộ nhớ tiến trình.
4. Cache có cặp tiền và còn hạn: dùng `source = cache`, `isEstimated = false`.
5. Không có cache hợp lệ: gọi nguồn tỷ giá ngoài, lưu bảng theo tiền cơ sở và trả `source = live`.
6. Không lấy được tỷ giá mới nhưng có cache cũ phù hợp: dùng `source = cache`, `isEstimated = true`.
7. Không có tỷ giá thực tế mới hoặc cache cũ: báo không khả dụng, không tự lấy tỷ giá tĩnh để ghi sổ.

| Trường | Ý nghĩa cần hiển thị đúng |
| :--- | :--- |
| `source = live` | Vừa lấy được từ nhà cung cấp; không chứng minh là giá ngân hàng hoặc dữ liệu giao dịch theo từng tick |
| `source = cache` | Đọc từ cache; cần đọc thêm `isEstimated` để phân biệt còn hạn/hết hạn |
| `isEstimated = true` | Dữ liệu dự phòng cũ hoặc fallback phía mobile, cần thể hiện rõ trước xác nhận |
| `updatedAt` | Backend hiện gắn thời gian tải cache, chưa đọc mốc cập nhật thị trường từ nhà cung cấp |

**Cần hoàn thiện**:

- Hiện kiểm tra định dạng mã tiền chưa tương đương danh sách tiền tệ được hỗ trợ; xác thực `rate > 0`, hữu hạn và đủ cặp tiền từ response/cache.
- Backend hiện có thể dùng cache quá hạn để tạo chuyển tiền, chưa có giới hạn tuổi tối đa hoặc bước chấp thuận dữ liệu cũ. Cần chốt chính sách này.
- Preview Transfer chưa truyền timestamp tỷ giá dù service tỷ giá có `updatedAt`; Transfer cũng chưa lưu nguồn, thời gian báo giá và cờ ước tính. Cần bổ sung nếu muốn truy vết đầy đủ chất lượng tỷ giá đã áp dụng.
- Badge mobile không được chỉ dựa vào `rateSource = cache` rồi bỏ qua `isEstimated`, vì cache cũ cũng có cùng source.

### 2.7. Phân biệt tỷ giá backend và tiện ích mobile

- Tiện ích Exchange Rates trên mobile có bảng tỷ giá VND dự phòng tĩnh khi tra cứu lỗi, với `source = fallback`, `isEstimated = true`.
- Fallback này phục vụ hiển thị/tính tham khảo; không được coi là tỷ giá đã được backend chấp nhận để ghi chuyển tiền.
- Chỉ số biến động 24 giờ trong repository mobile hiện lấy từ bảng `_referenceChanges` cố định, không phải dữ liệu biến động thị trường được tính từ lịch sử.
- Với tiền không có dữ liệu, không hiển thị giá trị mặc định 1 như tỷ giá thật. Tên nguồn, mốc thời gian và nhãn tham khảo phải phản ánh dữ liệu thực tế.
- Backend hiện **không có fallback tĩnh** như mô tả trong tài liệu cũ. Giữ phân biệt này khi viết UI và nghiệm thu offline.

### 2.8. PIN & Bảo mật thao tác

- Luồng tạo gọi `SettingsService.verifyActionPin` trước khi cập nhật số dư.
- Nếu cấu hình yêu cầu PIN và có PIN hash, thiếu PIN hoặc PIN sai thì chặn giao dịch.
- DTO nhận PIN dạng chuỗi 4–6 chữ số; Settings so sánh bcrypt hash, theo dõi số lần sai và khóa tạm qua Redis hoặc bộ nhớ dự phòng.
- Không lưu PIN trong Transfer, audit payload hoặc log; không đưa PIN vào URL.

**Cần hoàn thiện**: Xử lý rõ cấu hình yêu cầu PIN nhưng thiếu hash; code hiện bỏ qua xác thực khi không có hash. Mobile cần nhận biết trạng thái PIN, hỏi PIN và hiển thị lỗi khóa đúng, không cho người dùng bấm thử lặp khi đã bị khóa.

### 2.9. Lịch sử, Quyền xem & Chống chuyển trùng

- Lịch sử hiện hỗ trợ lọc tài khoản nguồn/đích, tài khoản liên quan, thời gian và phân trang; sắp theo ngày chuyển rồi ngày tạo giảm dần.
- Được xem Transfer nếu có quyền đọc tài khoản nguồn **hoặc** đích. Người chỉ được xem tài khoản phí hiện chưa nằm trong điều kiện truy vấn này.
- Mapper hiện không trả số dư tài khoản trong chi tiết Transfer; không dùng số dư hiện tại để giả lập số dư lịch sử sau chuyển.
- Cần rà soát thông tin tài khoản đầu bên kia khi hai ví có tập thành viên khác nhau; quyền đọc một đầu không mặc nhiên cấp quyền xem toàn bộ ví còn lại.
- Khóa tài khoản ngăn số dư bị ghi đè nhưng không ngăn hai request hợp lệ chuyển cùng số tiền hai lần. Luồng Transfer hiện chưa thấy khóa idempotency riêng; cần thiết kế và kiểm thử phía server.
- Mất mạng sau commit: tải lại trạng thái/lịch sử hoặc đối chiếu khóa yêu cầu trước khi gửi lại. Không mặc định lỗi socket hay timeout có nghĩa tiền chưa ghi sổ.

---

## 3. BẢNG TỔNG HỢP NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Ngoại lệ / Tình huống | HTTP hiện tại | Xử lý |
| :--- | :---: | :--- |
| `AccountSameSourceAndDestinationException` | 400 | Chọn hai tài khoản khác nhau |
| `AccountNotFoundException` | 404 | Không tìm thấy một tài khoản liên quan |
| `AccountArchivedException` | 409 | Bỏ lưu trữ hoặc chọn tài khoản khác |
| `AccountInsufficientBalanceException` | 422 | Không đủ tiền chuyển/phí; không ghi dở dang |
| `TransferNotFoundException` | 404 | Không tìm thấy bản ghi chuyển tiền |
| `TransferAccessDeniedException` / thiếu quyền ví | 403 | Không được xem hoặc thực hiện thao tác |
| `UnsupportedCurrencyException` | 400 | Mã tiền sai định dạng theo kiểm tra hiện tại |
| Không có tỷ giá mới/cache cũ | 503 | Dừng quy đổi, cho thử lại; không tự gán tỷ giá 1 |
| `expectedToAmount` khác kết quả mới | 400 | Xem lại preview và xác nhận lại |
| `PinRequiredException` / `InvalidPinException` | 400 | Yêu cầu PIN hoặc nhập lại theo số lần còn lại |
| `PinLockoutException` | 403 | Chờ hết thời gian khóa theo Settings |
| JWT thiếu/hết hạn / thiếu permission | 401 / 403 | Đăng nhập hoặc từ chối thao tác |
| Request trùng / quote hết hạn | Cần thiết kế | Trả kết quả cũ hoặc yêu cầu xem lại theo cơ chế được chọn |

Service chuyển hiện thực thi qua AccountsService nên dùng exception thực tế của Accounts, không suy diễn mọi lỗi đều là exception riêng khai báo trong Transfers. Redis/nguồn tỷ giá lỗi không mặc định có nghĩa giao dịch đã ghi sổ thất bại.

---

## 4. LUỒNG NGHIỆP VỤ & TÍCH HỢP LIÊN MODULE

### 4.1. Sơ đồ Xem trước chuyển tiền

```mermaid
flowchart TD
    A([Chọn tài khoản nguồn và đích]) --> B[Nhập số tiền chuyển]
    B --> C{Hai tài khoản khác nhau, được phép dùng và số tiền hợp lệ?}
    C -->|Không| D[Hiển thị lỗi, giữ dữ liệu form]
    C -->|Có| E{Cùng tiền tệ?}
    E -->|Có| F[Tỷ giá 1, tiền nhận bằng tiền chuyển]
    E -->|Không| G[Lấy tỷ giá và quy đổi tại server]
    G --> H{Có dữ liệu tỷ giá?}
    H -->|Không| D
    H -->|Có| I[Nhận tiền quy đổi, nguồn và cờ ước tính]
    F --> J[Hiển thị tiền chuyển, tiền nhận và phí dự kiến]
    I --> J
    J --> K([Chờ người dùng xác nhận])
    K -->|Đổi số tiền hoặc tài khoản| B
```

Preview chưa giữ số dư, chưa khóa tỷ giá và chưa ghi Transfer. Phí/mốc báo giá cần được bổ sung đầy đủ khi đồng bộ giao diện.

### 4.2. Sơ đồ Tra cứu tỷ giá với Redis & Fallback

```mermaid
flowchart TD
    A([Yêu cầu tỷ giá nguồn sang đích]) --> B[Chuẩn hóa và kiểm tra mã tiền]
    B --> C{Cùng mã tiền?}
    C -->|Có| D([Trả tỷ giá 1])
    C -->|Không| E[Đọc Redis theo tiền cơ sở]
    E --> F{Lấy được cache?}
    F -->|Không| G[Thử Map trong bộ nhớ]
    F -->|Có| H{Cache có cặp tiền và còn hạn?}
    G --> H
    H -->|Có| I([Trả cache, isEstimated false])
    H -->|Không| J[Gọi nhà cung cấp tỷ giá với timeout]
    J --> K{Có tỷ giá đích từ response?}
    K -->|Có| L[Lưu bảng tỷ giá vào Redis và bộ nhớ]
    L --> M([Trả live, isEstimated false])
    K -->|Không hoặc gọi lỗi| N{Có cache cũ của cặp tiền?}
    N -->|Có| O([Trả cache cũ, isEstimated true])
    N -->|Không| P([Báo không có tỷ giá, dừng quy đổi])
```

Sơ đồ thể hiện thứ tự chọn kết quả. Code hiện lưu bảng mới vào cache trước khi kiểm tra có mã đích; cần kiểm thử dữ liệu thiếu/sai và chỉ ghi cache đã xác thực. Cache cũ hết hạn không được bảo đảm còn tồn tại trong Redis vì TTL đã xóa; fallback thường phụ thuộc bản trong bộ nhớ của tiến trình đang chạy.

### 4.3. Sơ đồ Xác nhận chuyển tiền & Cập nhật số dư

```mermaid
flowchart TD
    A([Người dùng xác nhận chuyển]) --> B[Kiểm tra JWT, permission và PIN theo cấu hình]
    B --> C{PIN và quyền hợp lệ?}
    C -->|Không| D[Trả lỗi, không ghi chuyển tiền]
    C -->|Có| E[Kiểm tra tài khoản nguồn và đích, tính lại tỷ giá]
    E --> F{Có tiền nhận hợp lệ và khớp expectedToAmount nếu gửi?}
    F -->|Không| G[Yêu cầu xem lại hoặc thử tra tỷ giá]
    F -->|Có| H[Kiểm tra quyền và tiền tệ tài khoản phí - cần hoàn thiện]
    H --> I[Bắt đầu transaction DB]
    subgraph TRANSFER_TX [Một transaction cho mọi số dư và Transfer]
        I --> J[Loại ID trùng, sắp xếp và khóa các tài khoản]
        J --> K{Tài khoản còn hợp lệ và đủ tiền chuyển, phí?}
        K -->|Không| L[ROLLBACK]
        K -->|Có| M[Trừ nguồn, cộng đích và trừ phí đúng một lần]
        M --> N[Lưu Transfer và snapshot tỷ giá]
        N --> O{Mọi bước ghi thành công?}
        O -->|Không| L
        O -->|Có| P[COMMIT]
    end
    L --> D
    P --> Q[Audit và phát sự kiện thay đổi số dư, tài sản]
    Q --> R([Trả kết quả, làm mới tài khoản và lịch sử])
```

Mọi lỗi kỹ thuật trong transaction phải rollback. Sau commit, lỗi audit/socket cần được xử lý riêng để không khiến client hiểu sai và chuyển lại. Cơ chế chống request trùng, kiểm tra quyền tài khoản phí và chấp thuận tỷ giá cũ là phần cần hoàn thiện.

### 4.4. Sơ đồ Xem lịch sử và chi tiết

```mermaid
flowchart TD
    A([Mở lịch sử chuyển tiền]) --> B[Lấy tập tài khoản được quyền đọc]
    B --> C[Lọc Transfer có nguồn hoặc đích thuộc tập hợp lệ]
    C --> D[Áp dụng bộ lọc thời gian, tài khoản và phân trang]
    D --> E[Hiển thị tiền nguồn, tiền nhận, tỷ giá và phí đã lưu]
    E --> F[Chọn một lần chuyển]
    F --> G{Có quyền đọc ít nhất một đầu tài khoản?}
    G -->|Không| H([Từ chối xem])
    G -->|Có| I([Hiển thị snapshot lịch sử, không tính lại bằng tỷ giá mới])
```

Không bổ sung luồng sửa/xóa giả định cho bản ghi đã chuyển. Nếu cần đảo chuyển, phải thiết kế nghiệp vụ riêng bảo đảm đủ số dư, phí, tỷ giá lịch sử và truy vết.

### 4.5. Tích hợp liên module

| Module | Trách nhiệm & Ranh giới |
| :--- | :--- |
| Accounts / Wallets | Quyền nguồn/đích/phí, lưu trữ tài khoản, khóa và cộng/trừ số dư |
| Exchange Rates | Chuẩn hóa chiều tỷ giá, lấy nguồn/cache, quy đổi và cung cấp chất lượng dữ liệu |
| Settings | Xác thực PIN, theo dõi thử sai và khóa tạm |
| Transactions | Cung cấp tab chuyển như điểm vào; không ghi thêm thu/chi trùng với Transfer |
| Dashboard / Reports | Loại luân chuyển nội bộ khỏi thu nhập/chi tiêu thường; ghi nhận phí và định giá đa tiền tệ nhất quán |
| Budgets | Không tính tiền luân chuyển là chi tiêu; cần chính sách riêng nếu phí ảnh hưởng ngân sách |
| Wallet Realtime / Mascots | Nhận sự kiện sau ghi sổ, cập nhật số dư ví và phản ứng với thay đổi tài sản |
| Audit Logs | Ghi người thực hiện, hai đầu, phí, thời gian và snapshot; không lưu PIN |

---

## 5. CÔNG NGHỆ SỬ DỤNG & VAI TRÒ TRONG MODULE

### 5.1. Tổng hợp công nghệ

| Công nghệ / Cơ chế | Phạm vi thực tế | Giá trị |
| :--- | :--- | :--- |
| NestJS, DTO validation, JWT và permission động | Trực tiếp | Tổ chức nghiệp vụ và kiểm tra quyền/dữ liệu |
| PostgreSQL + TypeORM + transaction ACID | Trực tiếp | Mọi tài khoản và bản ghi chuyển cùng commit/rollback |
| Pessimistic Write Lock | Trực tiếp qua AccountsService | Bảo vệ số dư khi các request cùng tác động tài khoản |
| Redis với ioredis và local Map | Trực tiếp trong Exchange Rates; gián tiếp qua Settings | Cache tỷ giá, giảm gọi nguồn ngoài; hỗ trợ hạn chế thử PIN |
| Fetch + AbortController | Trực tiếp trong Exchange Rates | Gọi nguồn tỷ giá ngoài với timeout |
| bcrypt | Gián tiếp qua Settings | So sánh PIN với hash thay vì lưu PIN thô |
| EventEmitter2 + Socket.IO | Phát nội bộ rồi chuyển qua WalletsModule | Đồng bộ số dư sau chuyển tới thiết bị được phép |
| Flutter Riverpod, Dio và debounce | Trực tiếp trên mobile | Quản lý preview/form/lịch sử và giảm yêu cầu khi nhập |
| Cron job / queue bền vững | Chưa thấy trong hai module này | Không coi là cơ chế tự cập nhật định kỳ hoặc retry đã có |

### 5.2. Transaction ACID & Khóa nhiều tài khoản

AccountsService tập hợp nguồn, đích và tài khoản phí, loại ID trùng rồi sắp xếp trước khi khóa bằng `SELECT FOR UPDATE`. Sau khóa, kiểm tra tồn tại/lưu trữ và số dư, cập nhật mọi tài khoản qua cùng manager dùng để lưu Transfer.

Thứ tự khóa nhất quán giúp giảm deadlock, không phải cam kết loại bỏ mọi deadlock trong toàn hệ thống. Không gọi nhà cung cấp tỷ giá khi đang giữ khóa tài khoản; code hiện tính tỷ giá trước transaction. Cần có chính sách quote còn hiệu lực khi thời gian chờ khóa kéo dài.

Số tiền lưu `decimal(15,2)`, tỷ giá `decimal(24,12)`; phép tính Service vẫn dùng Number/round2. Cần kiểm chứng tràn số, sai số và số tiền nhận quá nhỏ sau làm tròn. Khóa DB không thay thế idempotency của yêu cầu chuyển.

### 5.3. Redis Cache: TTL, Tính sẵn sàng & Giới hạn

- Khóa cache: `fx:rates:<BASE>`, lưu bảng tỷ giá theo tiền cơ sở cùng timestamp.
- TTL mặc định **3.600 giây**, cấu hình bằng `EXCHANGE_RATE_CACHE_TTL_SECONDS`; không mặc định đây là giá cập nhật mỗi giây.
- Mỗi lần lấy thành công lưu Redis và Map trong ExchangeRatesService. Redis lỗi/không sẵn sàng thì có thể tiếp tục dùng Map của tiến trình nếu có dữ liệu.
- Map trong ExchangeRatesService không có cơ chế dọn hết hạn tương đương TTL của Redis; Service kiểm tra tuổi dữ liệu khi đọc và có thể dùng bản cũ dưới nhãn ước tính.
- Local Map không chia sẻ giữa các instance và mất khi restart. Một instance mới chưa có cache không bảo đảm có tỷ giá offline.
- Chưa thấy single-flight/khóa chống nhiều request cùng tải tỷ giá khi cache hết hạn. Có thể bổ sung gộp request theo base khi có nhu cầu thực tế, giữ thời gian chờ hữu hạn.

Redis không giữ số dư chuẩn và không phải khóa tài khoản chuyển tiền; PostgreSQL vẫn chịu trách nhiệm ghi sổ.

### 5.4. Nguồn tỷ giá ngoài & Timeout

Mã cấu hình hiện đặt URL mặc định `https://open.er-api.com/v6/latest`, có thể thay bằng `EXCHANGE_RATE_API_URL`. Đây là cấu hình trong dự án, không phải cam kết về giá trị tỷ giá hay tần suất cập nhật của dịch vụ bên ngoài.

`fetch` dùng AbortController với timeout mặc định **5.000ms**, cấu hình bằng `EXCHANGE_RATE_TIMEOUT_MS`; kiểm tra HTTP, `result` và trường `rates`. Cần bổ sung kiểm tra dữ liệu từng rate, thời gian nguồn và xử lý giới hạn gọi nếu có. `API_KEY` được khai báo trong config nhưng chưa thấy truyền vào request fetch hiện tại; không coi việc có biến cấu hình là đã hỗ trợ nhà cung cấp yêu cầu key.

### 5.5. EventEmitter2 + Socket.IO: Đồng bộ sau chuyển

```mermaid
sequenceDiagram
    participant T as TransfersService
    participant DB as PostgreSQL
    participant E as EventEmitter2
    participant W as WalletsService
    participant G as WalletGateway
    participant C as Client được phép
    T->>DB: Cập nhật số dư và lưu Transfer
    DB-->>T: COMMIT thành công
    T->>E: net_worth.changed
    T->>E: wallet.balance_updated cho nguồn và đích
    E->>W: handleWalletBalanceUpdated
    W->>W: Tính lại tổng số dư ví và thông tin người thao tác
    W->>G: broadcastBalanceUpdated
    G-->>C: wallet:balance_updated trong phòng ví
    C->>C: Làm mới số dư và lịch sử liên quan
```

Gateway dùng namespace `/wallets`, phòng `wallet_<walletId>` và JWT. Code chuyển hiện phát cho nguồn và đích, chưa phát riêng tài khoản phí thứ ba. Trường loại sự kiện hiện dùng chuỗi `expense`/`income` để mô tả chiều tiền; không có nghĩa đã sinh Transaction thu/chi tương ứng.

EventEmitter2 nằm trong tiến trình, không có đảm bảo lưu/phát lại như queue bền vững. Socket.IO không bảo đảm client offline đã nhận; khi kết nối lại phải tải trạng thái chuẩn. Cần rà soát giới hạn dữ liệu khi payload hai đầu được gửi tới ví có thành viên khác nhau.

### 5.6. Riverpod & Debounce trên mobile

Form chuyển riêng và bộ quy đổi có debounce **300ms**; Riverpod quản lý preview, thao tác và lịch sử, Dio gọi backend. Sau tạo, action provider có invalidate lịch sử chuyển, tổng quan ví và một số thống kê Dashboard.

Cần xử lý response đến sai thứ tự: preview cũ không được ghi đè khi đã đổi cặp tài khoản hoặc số tiền. Khi bấm Xác nhận phải lấy giá trị input mới nhất, không dùng số tiền đang chờ Timer. Kiểm tra loading/error và dữ liệu preview phải khớp trước khi gửi expectedToAmount.

### 5.7. Cron job & Queue: Phạm vi chưa triển khai

Chưa thấy scheduler `@Cron` hoặc producer/consumer queue trong Transfers/Exchange Rates. TTL hết hạn không tự chạy job tải tỷ giá: request tiếp theo mới kích hoạt lấy dữ liệu mới. Cũng chưa có lịch tự chuyển tiền hoặc hàng đợi retry chuyển trong hai module này.

Nếu bổ sung retry thông báo đáng tin cậy, có thể dùng transactional outbox + worker/queue, còn cập nhật số dư tiếp tục tuân theo giao dịch DB và idempotency. Đây là hướng mở rộng, không phải công nghệ đã triển khai.

---

## 6. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### Giai đoạn 1: Chuẩn hóa nghiệp vụ và dữ liệu

- [x] Đã có Transfer Entity, DTO, Mapper, Repository, Service và luồng tỷ giá.
- [x] Đã lưu hai số tiền, hai tiền tệ, tỷ giá và phí; tỷ giá có cột decimal độ chính xác cao.
- [ ] Chốt tiền tệ phí, tài khoản phí là đích, tuổi tối đa tỷ giá cũ và cách xác nhận báo giá thay đổi.
- [ ] Kiểm tra độ chính xác theo từng đồng tiền, tiền nhận bằng 0, giới hạn rate/amount/số dư sau cập nhật.
- [ ] Bổ sung nguồn, timestamp và cờ ước tính vào preview/snapshot nếu cần truy vết.
- [ ] Thống nhất ngày chuyển, múi giờ và khoảng lọc lịch sử; không tự mở luồng sửa/xóa khi chưa đặc tả đảo chuyển.

### Giai đoạn 2: Quyền, PIN & Toàn vẹn chuyển tiền

- [x] Đã kiểm tra quyền ghi nguồn/đích, PIN theo Settings, transaction DB và khóa nhiều tài khoản có thứ tự.
- [ ] Bổ sung quyền ghi tài khoản phí, kiểm tra đồng tiền phí và thông tin được chia sẻ giữa các ví.
- [ ] Thêm idempotency phía server để retry sau timeout không chuyển hai lần.
- [ ] Xử lý cấu hình yêu cầu PIN nhưng không có hash theo chính sách rõ ràng; không ghi PIN trong audit.
- [ ] Kiểm thử quyền bị thu hồi/tài khoản lưu trữ giữa bước preview và commit, cùng tình huống chờ khóa kéo dài.

### Giai đoạn 3: Tỷ giá & Khả năng dự phòng

- [x] Đã có Redis/local cache, TTL, timeout nguồn ngoài và cache cũ gắn nhãn ước tính.
- [ ] Xác thực tiền tệ hỗ trợ, rate dương/hữu hạn, mốc cập nhật và nội dung cache trước khi dùng.
- [ ] Chốt chặn hoặc yêu cầu chấp thuận khi dùng cache quá hạn để ghi sổ.
- [ ] Rà soát cache stampede, giới hạn bộ nhớ và cấu hình TTL/timeout không hợp lệ.
- [ ] Phân biệt fallback tĩnh/chỉ số thay đổi cố định phía mobile với dữ liệu thị trường thực tế.
- [ ] Không dùng giá mặc định 1 cho cặp tiền thiếu dữ liệu; phản ánh lỗi tra cứu rõ ràng.

### Giai đoạn 4: Tích hợp, Audit & Realtime

- [x] Đã có ghi audit thủ công và phát sự kiện tài sản/số dư nguồn, đích sau transaction.
- [ ] Chuẩn hóa audit sang `@Auditable` tại Controller theo hướng dẫn backend, loại ghi trùng và che PIN.
- [ ] Cập nhật cả ví/tài khoản phí thứ ba khi có phát sinh phí.
- [ ] Phân biệt Transfer với INCOME/EXPENSE trong listener, UI và báo cáo; phí tính đúng một lần.
- [ ] Lỗi hậu xử lý sau commit không làm client hiểu sai kết quả hoặc gửi lại chuyển tiền.

### Giai đoạn 5: Mobile UI & Xem trước

- [x] Đã có form chuyển riêng, lịch sử, chi tiết và tiện ích tỷ giá.
- [ ] Đồng bộ form chuyển riêng và tab chuyển trong form thu chi về PIN, phí, tiền tệ và số tiền nhận.
- [ ] Truyền expectedToAmount từ preview hợp lệ; lấy lại preview khi tỷ giá thay đổi.
- [ ] Hiển thị tuổi/nguồn tỷ giá và nhãn isEstimated, kể cả source cache.
- [ ] Hủy/bỏ qua response preview cũ; xử lý debounce đang chờ khi submit.
- [ ] Làm mới đầy đủ số dư ba tài khoản, hai hoặc ba ví, lịch sử và các báo cáo liên quan.
- [ ] Giữ input khi lỗi mạng, tắt bấm lặp và hướng dẫn đối soát trạng thái sau timeout.

### Giai đoạn 6: Kiểm thử & Nghiệm thu

- [x] Đã có test Service/Controller ở `test/transfers/` và `test/exchange-rates/`.
- [ ] Bổ sung unit test phí cùng nguồn/đích/thứ ba, quyền tài khoản phí và expectedToAmount.
- [ ] Kiểm thử tích hợp DB cho chuyển ngược chiều đồng thời, thiếu phí, rollback và retry trùng.
- [ ] Kiểm thử Redis mất kết nối, cache cũ, nguồn ngoài timeout/sai response và không có dữ liệu.
- [ ] Kiểm thử PIN thiếu/sai/khóa, preview sai thứ tự và hai điểm vào trên mobile.
- [ ] Chạy build/test backend và kiểm tra Flutter theo phạm vi thay đổi, ghi kết quả trước nghiệm thu.

---

## 7. KỊCH BẢN NGHIỆM THU QUAN TRỌNG (ACCEPTANCE CRITERIA)

| STT | Kịch bản | Kết quả kỳ vọng |
| :---: | :--- | :--- |
| 1 | Cùng tiền tệ, không phí | Nguồn giảm A, đích tăng A, tổng không đổi; một Transfer |
| 2 | Phí tại nguồn | Nguồn giảm A + F; đích tăng A; phí chỉ trừ một lần |
| 3 | Phí tài khoản thứ ba | Cả ba số dư và Transfer cùng commit hoặc cùng rollback |
| 4 | Chỉ nguồn đủ A nhưng không đủ A + F | Bị từ chối nếu phí nguồn, không cập nhật một phần |
| 5 | Tài khoản phí đủ tiền nhưng ngoài quyền ghi | Bị từ chối trước ghi sổ |
| 6 | Tài khoản phí là đích | Tuân theo chính sách đã thống nhất, không vô tình trừ phí hai lần |
| 7 | Cùng ID nguồn/đích hoặc tài khoản lưu trữ | Báo lỗi, không đổi số dư |
| 8 | Đổi USD sang VND theo tỷ giá giả định | Đúng chiều rate và tiền nhận; lưu snapshot đúng |
| 9 | Chỉ mở bộ quy đổi/preview | Không tạo Transfer, không đổi số dư |
| 10 | Tỷ giá thay đổi sau preview, có expectedToAmount | Từ chối và yêu cầu xem lại; không ghi theo tiền nhận chưa chấp thuận |
| 11 | Redis có cache còn hạn | Không cần gọi nguồn ngoài; nguồn cache, không ước tính |
| 12 | Redis lỗi, local cache phù hợp | Tiếp tục theo tuổi/chất lượng cache được phép |
| 13 | Nguồn ngoài lỗi, chỉ còn cache hết hạn | Gắn isEstimated, xử lý theo chính sách tuổi tối đa/chấp thuận |
| 14 | Nguồn ngoài lỗi và không có cache | Báo không khả dụng, không dùng bảng tĩnh mobile để ghi sổ |
| 15 | Nguồn trả rate bằng 0, âm, vô hạn hoặc thiếu mã tiền | Từ chối dữ liệu sai, không ghi vào cache/số dư |
| 16 | Nhiều request chuyển ngược chiều | Không mất cập nhật; tổng tiền/phí đúng và xử lý lỗi khóa phù hợp |
| 17 | Lỗi lưu Transfer sau khi cập nhật số dư | Rollback mọi tài khoản |
| 18 | Timeout sau commit, người dùng thử lại | Đối soát/idempotency trả kết quả cũ, không chuyển lần hai |
| 19 | PIN thiếu, sai hoặc đang khóa | Chặn chuyển, không ghi PIN vào log/lịch sử |
| 20 | Người dùng chỉ có quyền đọc một đầu | Trả lịch sử trong phạm vi cho phép, không lộ số dư/tài sản ví khác |
| 21 | Đổi tài khoản/số tiền nhanh, preview cũ trả chậm | Chỉ hiển thị và xác nhận preview khớp input mới nhất |
| 22 | Tỷ giá mới sau nhiều ngày | Lịch sử vẫn hiển thị snapshot lúc chuyển, không tính lại |
| 23 | Báo cáo kỳ có chuyển nội bộ và phí | Không tăng thu/chi giả; ghi nhận phí đúng một lần |
| 24 | Mobile offline dùng fallback tĩnh | Hiển thị tham khảo và ước tính; không thông báo đã chuyển thành công |

---

## 8. TÀI LIỆU & MÃ NGUỒN THAM CHIẾU

- [Tài liệu chuyển tiền và quy đổi tiền tệ ban đầu](nghiep-vu-va-dac-ta-module-chuyen-tien-va-quy-doi-tien-te.md)
- [Quản lý giao dịch thu chi](nghiep-vu-va-ke-hoach-module-giao-dich-thu-chi.md)
- [Ví chung realtime](nghiep-vu-va-ke-hoach-module-vi-chung-realtime.md), [Ngân sách](nghiep-vu-va-ke-hoach-module-ngan-sach.md)
- [Dashboard/Báo cáo](nghiep-vu-va-dac-ta-module-dashboard-bao-cao.md), [Audit Log](nghiep-vu-va-ke-hoach-module-audit-log.md), [Settings](settings.md)
- Backend: `finora_be/src/modules/transfers/`, `finora_be/src/modules/exchange-rates/`, `finora_be/src/modules/accounts/accounts.service.ts`.
- Cấu hình/cache: `finora_be/src/config/exchange-rate.config.ts`, `finora_be/src/infrastructures/redis/redis.service.ts`.
- PIN/realtime: `finora_be/src/modules/settings/settings.service.ts`, `finora_be/src/modules/wallets/wallets.service.ts`, `finora_be/src/modules/wallets/gateways/wallet.gateway.ts`.
- Mobile: `finora_mb/lib/features/transfers/`, `finora_mb/lib/features/exchange_rates/`, `finora_mb/lib/features/transactions/`.
- Kiểm thử: `finora_be/test/transfers/`, `finora_be/test/exchange-rates/`.
