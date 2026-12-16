# TÀI LIỆU NGHIỆP VỤ & KẾ HOẠCH TRIỂN KHAI MODULE CHIA GIAO DỊCH VỚI BẠN BÈ (SPLIT EXPENSES)

---

## 1. TỔNG QUAN HỆ THỐNG & NGUYÊN TẮC NGHIỆP VỤ

### 1.1. Bản chất & Vai trò

Module **Chia giao dịch với bạn bè** hỗ trợ một người đã thanh toán hóa đơn đứng ra phân bổ chi phí, lấy ý kiến bạn bè và theo dõi phần tiền cần thu lại.

1. Chọn một giao dịch chi tiêu đã ghi nhận, chia đều hoặc nhập số tiền cho từng người.
2. Gửi yêu cầu để bạn bè đồng ý, từ chối hoặc đề xuất mức chia khác.
3. Cho chủ phiên điều chỉnh phân bổ và yêu cầu mọi người xác nhận lại.
4. Chỉ cho phép chốt khi toàn bộ bạn bè đồng ý; tạo khoản phải thu để theo dõi hoàn trả.
5. Theo dõi các phiên mình đã chi, mình được chia và các yêu cầu đang chờ phản hồi.

Ví dụ: An đã thanh toán 300.000đ cho bữa ăn ba người. Sau khi chia đều và chốt, An chịu 100.000đ, có hai khoản phải thu 100.000đ từ Bình và Chi. Giao dịch chi 300.000đ ban đầu vẫn giữ nguyên.

### 1.2. Phạm vi & Các tác nhân

| Tác nhân | Trách nhiệm / Quyền |
| :--- | :--- |
| Chủ giao dịch / Chủ phiên | Người tạo giao dịch gốc; tạo phiên, điều chỉnh phân bổ, chốt hoặc hủy phiên chưa chốt |
| Bạn bè tham gia | Xem phiên được mời; phản hồi phần chia của chính mình |
| Hệ thống | Kiểm tra điều kiện, tính phân bổ, quản lý đồng thuận, tạo công nợ và gửi thông báo |

- Phạm vi hiện tại là chia **giao dịch `EXPENSE` với bạn bè đã có tài khoản FINORA**; không áp dụng cho thu nhập hoặc chuyển tiền.
- Người có quyền xem giao dịch trong ví chung chưa mặc nhiên được chia giao dịch của người khác: Service hiện yêu cầu `transaction.createdBy` là người khởi tạo phiên.
- Mỗi giao dịch gắn một phiên chia theo ràng buộc duy nhất `transactionId`.
- Phiên chia không thực hiện chuyển khoản ngân hàng. Chốt phiên chỉ ghi nhận công nợ, không thu tiền thật từ tài khoản bạn bè.
- Các mục **Cần hoàn thiện** phân biệt yêu cầu nghiệp vụ chưa được bảo đảm trong mã nguồn; checklist đã đánh dấu chỉ xác nhận đã có cấu phần, không thay thế kết quả kiểm thử.

---

## 2. QUY TẮC NGHIỆP VỤ CHI TIẾT (BUSINESS RULES)

### 2.1. Điều kiện khởi tạo phiên chia

- Giao dịch gốc tồn tại, chưa bị xóa mềm, có loại `EXPENSE` và thuộc người tạo phiên.
- Giao dịch chưa có phiên chia. Phiên `cancelled` vẫn là bản ghi gắn với giao dịch; hiện không tự cho tạo lại phiên mới.
- Danh sách gửi lên gồm ít nhất 1 và tối đa **50 người bạn**, chưa tính chủ phiên được hệ thống thêm riêng.
- Không chọn chính mình, không trùng người; tất cả phải có quan hệ bạn bè hợp lệ qua `FriendsService.areFriends`.
- Tổng tiền lấy từ giao dịch gốc; ví lấy từ tài khoản thanh toán gốc. Client không tự quyết định một tổng tiền khác với hóa đơn.
- Ngoài JWT và permission hệ thống `SPLIT_EXPENSES_*`, mọi hành động phải kiểm tra người dùng có đúng vai trò trong phiên.

**Cần hoàn thiện**: Kiểm tra quyền ví hiện tại và tài khoản gốc trong các thao tác quan trọng, đặc biệt khi chủ đã rời ví hoặc giao dịch vừa bị sửa/xóa. Kiểm tra `createdBy` đơn lẻ chưa thay thế được quyền truy cập tài sản tại thời điểm chốt.

### 2.2. Quy tắc phân bổ & Làm tròn

Gọi `T` là tổng hóa đơn, `O` là phần chủ phiên, `Fᵢ` là phần từng bạn:

`O + ΣFᵢ = T`

| Cách chia | Quy tắc hiện tại |
| :--- | :--- |
| Chia đều (`equal`) | `n = số bạn + 1`; mỗi bạn nhận `floor(T / n)`; chủ chịu phần cơ bản cộng toàn bộ tiền dư |
| Tùy chỉnh (`custom`) | Nhập số tiền dương cho từng bạn; phần chủ tự tính bằng `T - tổng phần bạn`, không âm |
| Theo phần trăm (`percentage`) | Có trong enum/DTO nhưng Service hiện chưa có thuật toán phần trăm riêng; đang đi vào nhánh nhập tiền như custom |

Ví dụ chia 100.000đ cho chủ và hai bạn: mỗi bạn **33.333đ**, chủ **33.334đ**. Quy tắc trong code hiện tại cộng tiền dư cho **chủ phiên**, khác mô tả tài liệu cũ cộng cho người cuối.

- Phần của chủ có thể bằng 0 nếu bạn bè chịu toàn bộ hóa đơn; phần bạn trong chia tùy chỉnh phải lớn hơn 0.
- Không cho tổng phần bạn vượt tổng hóa đơn; không tin kết quả tính riêng ở giao diện, server phải kiểm tra lại.
- Khi điều chỉnh, danh sách bạn phải khớp danh sách ban đầu; không thêm/bớt người qua hành động điều chỉnh số tiền hiện có.

**Cần hoàn thiện**:

- Chặn `percentage` cho tới khi có thuật toán và giao diện thống nhất, hoặc triển khai rõ cách chuyển phần trăm thành tiền.
- Tính theo đơn vị tiền nhỏ nhất phù hợp từng tiền tệ, không dùng phép làm tròn số nguyên VND cho mọi đồng tiền.
- Chặn trường hợp chia đều hóa đơn quá nhỏ làm phần bạn bằng 0; thống nhất giới hạn số lẻ, số tiền tối đa và phép tính chính xác.
- Khi điều chỉnh cần kiểm tra người dùng trùng lặp bằng tập ID; chỉ so số lượng và kiểm tra từng ID nằm trong phiên chưa đủ.

### 2.3. Trạng thái phiên & Trạng thái người tham gia

| Trạng thái phiên | Ý nghĩa |
| :--- | :--- |
| `pending` | Đang lấy ý kiến; còn chờ phản hồi, từ chối hoặc đề xuất |
| `all_accepted` | Tất cả bạn bè đã đồng ý, sẵn sàng để chủ chốt |
| `confirmed` | Chủ đã chốt và tạo công nợ; chưa đồng nghĩa mọi người đã trả tiền |
| `cancelled` | Chủ đã hủy phiên chưa chốt; không tiếp tục phản hồi/điều chỉnh/chốt |

| Trạng thái người tham gia | Ý nghĩa |
| :--- | :--- |
| `pending` | Chưa phản hồi mức phân bổ hiện tại |
| `accepted` | Đồng ý mức phân bổ hiện tại |
| `rejected` | Từ chối mức phân bổ |
| `proposed` | Đề nghị một mức tiền khác để chủ xem xét |

Chủ được tạo thành một bản ghi tham gia riêng với `accepted`, `isSettled = true`; không tự phản hồi qua luồng bạn bè. Cờ đã thanh toán của chủ thể hiện chủ đã chi tiền ban đầu, không phải một khoản thu hồi.

```mermaid
stateDiagram-v2
    [*] --> pending: Tạo phiên
    pending --> pending: Từ chối hoặc đề xuất
    pending --> all_accepted: Tất cả bạn bè đồng ý
    all_accepted --> pending: Một người đổi sang từ chối hoặc đề xuất
    all_accepted --> pending: Chủ điều chỉnh phân bổ
    pending --> pending: Chủ điều chỉnh và gửi lại
    all_accepted --> confirmed: Chủ chốt và tạo công nợ thành công
    pending --> cancelled: Chủ hủy
    all_accepted --> cancelled: Chủ hủy
    confirmed --> [*]
    cancelled --> [*]
```

Trạng thái `confirmed` kết thúc thương lượng; việc thanh toán tiếp tục qua khoản nợ liên kết. Chưa có quy trình mở lại phiên đã chốt hoặc khôi phục phiên hủy trong phạm vi hiện tại.

### 2.4. Phản hồi & Đề xuất lại số tiền

- Chỉ bạn có trong phiên mới được phản hồi phần của mình; chủ không phản hồi thay bạn.
- **Đồng ý**: Đánh dấu `accepted`, không cộng/trừ tiền tài khoản và chưa tự tạo công nợ.
- **Từ chối**: Đánh dấu `rejected`, phiên quay về `pending`; không hủy toàn bộ phiên và không xóa bạn khỏi danh sách.
- **Đề xuất**: Số tiền phải `> 0` và `< tổng hóa đơn`; ghi `proposedAmount`, tùy chọn lời nhắn tối đa 500 ký tự.
- Đề xuất không tự thay `assignedAmount`. Chủ xem xét rồi điều chỉnh toàn bộ phân bổ để giữ đúng tổng.
- Chốt bị chặn nếu còn bất kỳ bạn nào `pending`, `rejected` hoặc `proposed`.

**Cần hoàn thiện**: Lưu phản hồi và tính lại đồng thuận trong cùng transaction với khóa/version của phiên; đọc lại trạng thái tất cả bạn để tránh hai phản hồi đồng thời làm sai `all_accepted`. Khi đổi từ đề xuất sang đồng ý/từ chối cần quy định xóa dữ liệu đề xuất cũ, tránh hiển thị thông tin đã hết hiệu lực.

### 2.5. Điều chỉnh phân bổ & Xác nhận lại

- Chỉ chủ thực hiện khi phiên chưa chốt và chưa hủy.
- Giữ nguyên tập bạn tham gia, nhập lại số tiền từng bạn và tính phần chủ theo số dư phân bổ.
- Service chuyển kiểu chia thành `custom`, trạng thái phiên thành `pending`; **toàn bộ bạn phải phản hồi lại**, kể cả người trước đó đã đồng ý.
- Phần chủ được cập nhật nhưng vẫn `accepted`; gửi thông báo mức chia mới cho bạn bè sau khi lưu thành công.

**Cần hoàn thiện**: Reset `proposedAmount` bằng giá trị null được lưu xuống DB. Gán `undefined` như code hiện tại có thể khiến TypeORM bỏ qua cột, giữ đề xuất cũ. Đồng thuận cần gắn với phiên bản phân bổ để request phản hồi từ màn hình cũ không được áp vào mức tiền mới.

### 2.6. Chốt phiên & Hạch toán công nợ

Chủ chỉ chốt khi tất cả bạn bè đồng ý với **cùng phiên bản phân bổ hiện tại**. Trong một transaction DB:

1. Kiểm tra lại phiên chưa chốt/hủy, tổng phân bổ còn hợp lệ và giao dịch nguồn còn phù hợp.
2. Tạo một khoản `LoanType.LENT` cho mỗi bạn trong sổ của chủ: số tiền gốc/số còn lại bằng phần được chia, trạng thái `ACTIVE`, đối tác là bạn đó.
3. Gắn `loanId` vào bản ghi tham gia và chuyển phiên thành `confirmed`.
4. Sau commit mới gửi thông báo xác nhận; lỗi tạo một khoản nợ phải rollback toàn bộ.

Nguyên tắc tài chính:

- Giao dịch chi ban đầu giữ nguyên số tiền và số dư đã trừ; không tạo thêm một khoản chi tương tự khi chốt.
- Khoản nợ tạo lúc chốt có `affectsBalance = false` vì chủ đã thanh toán trước đó.
- Không tự tạo khoản `BORROWED` hoặc trừ tiền trong tài khoản bạn bè. Bạn bè xem phần phải trả từ phiên, không mặc nhiên có quyền ghi vào sổ của chủ.
- Service hiện tạo Loan trực tiếp bằng `EntityManager`, không đi qua toàn bộ nghiệp vụ `LoansService.createLoan`.

**Cần hoàn thiện**: Khóa phiên, đọc lại người tham gia và chống chốt trùng ngay trong transaction. Service hiện đọc/kiểm tra trước transaction, chưa khóa dòng phiên; hai request có thể cùng tạo nợ. Cần kiểm tra tài khoản gốc tồn tại thay vì dùng `walletId` làm giá trị thay thế `accountId`.

### 2.7. Thanh toán, Số nợ còn lại & Báo cáo

- `accepted` là đồng ý chia; `confirmed` là chốt công nợ; `isSettled` là trạng thái thanh toán. Không dùng ba khái niệm thay thế nhau.
- Khi chủ nhận tiền hoàn trả, ghi nhận qua module Vay/nợ với khoản Loan liên kết. Nếu thực sự nhận tiền và `affectsBalance = true`, luồng thu hồi nợ mới cộng số dư tài khoản chủ và ghi nhận giao dịch tương ứng.
- Bạn bè không tự ghi payment vào sổ của chủ nếu không có quyền ví đó. Việc họ ghi sổ riêng là nghiệp vụ độc lập, không tự chứng minh chủ đã nhận tiền.
- Trả một phần giảm `loan.remainingAmount`; trả hết mới cập nhật người tham gia thành `isSettled = true`.

**Cần hoàn thiện**:

- Chưa thấy luồng cập nhật `SplitParticipant.isSettled` từ thanh toán Loan trong code đã đối chiếu. Cần đồng bộ cùng transaction hoặc cơ chế có thể đối soát; không chỉ chỉnh cờ UI.
- Thống kê hiện cộng `assignedAmount` của người chưa settled, không lấy `remainingAmount`. Vì vậy trả một phần có thể vẫn hiển thị nguyên số nợ; cần sửa nguồn tính tổng.
- Loan có mặc định VND, nhưng luồng chốt chưa gán tiền tệ từ giao dịch; nội dung thông báo cũng ghi cứng VND. Cần truyền tiền tệ gốc và tách/quy đổi khi tổng hợp nhiều tiền tệ.
- Báo cáo dòng tiền giữ khoản chi gốc và khoản thu hồi thực tế. Nếu báo cáo muốn phản ánh phần chi cá nhân sau chia, phải có quy tắc riêng để tránh vừa trừ phần bạn vừa cộng thu hồi lần nữa. Ngân sách không tự giảm khi bạn đồng ý hoặc khi chốt.

### 2.8. Hủy phiên & Bảo vệ giao dịch nguồn

- Chỉ chủ được hủy khi phiên `pending` hoặc `all_accepted`; lưu `cancelled`, giữ lịch sử phân bổ và phản hồi.
- Hủy phiên chưa chốt không hoàn lại khoản chi gốc, không điều chỉnh số dư và không tạo/xóa khoản nợ.
- Không hủy phiên đã `confirmed` bằng luồng hiện tại. Nếu cần đảo nghiệp vụ đã chốt phải thiết kế riêng với công nợ, lịch sử trả tiền và quyền liên quan.
- Không mặc định cho sửa tổng tiền, đổi tài khoản hoặc xóa giao dịch gốc khi còn phiên đang hoạt động/đã chốt. Cần quy tắc chặn hoặc xử lý đồng bộ rõ ràng.
- Khóa ngoại `ON DELETE CASCADE` chỉ áp dụng xóa vật lý. Xóa mềm giao dịch gốc không tự hủy phiên hoặc gửi thông báo; mô tả tự hủy dựa trên cascade trong tài liệu cũ cần được thay bằng xử lý nghiệp vụ rõ ràng.

### 2.9. Quyền xem & Thông báo

- Chỉ chủ và người tham gia xem được phiên; thành viên ví không có tên trong phiên không mặc nhiên được xem chi tiết chia.
- Bạn bè được xem nội dung cần cho thương lượng, không được xem số dư, toàn bộ giao dịch hoặc hóa đơn nhạy cảm khác của chủ.
- Quyền xem phiên chia không đồng nghĩa quyền đọc giao dịch nguồn qua module Transactions; cần DTO chia riêng cho thông tin được phép.
- Service hiện gửi thông báo yêu cầu mới, phản hồi, điều chỉnh, xác nhận và hủy qua NotificationsModule.
- Từ chối và hủy hiện dùng loại thông báo `SPLIT_PROPOSAL`; cần phân biệt nội dung/điều hướng phù hợp, không diễn giải mọi thông báo loại này là đề xuất tiền.
- Hủy kết bạn/chặn sau khi đã có nghĩa vụ tài chính không được tự xóa công nợ. Cần chốt chính sách quyền xem và tương tác với phiên đang thương lượng.

---

## 3. BẢNG TỔNG HỢP NGOẠI LỆ NGHIỆP VỤ (EXCEPTIONS)

| Ngoại lệ / Tình huống | HTTP hiện tại | Cách xử lý |
| :--- | :---: | :--- |
| `SplitExpenseNotFoundException` | 404 | Không tìm thấy phiên hoặc đã xóa |
| `SplitAlreadyExistsException` | 409 | Giao dịch đã có phiên, không tạo trùng |
| `InvalidSplitTransactionTypeException` | 400 | Chỉ cho chia giao dịch chi tiêu |
| `CannotSplitWithSelfException` | 400 | Bỏ chính chủ khỏi danh sách bạn gửi lên |
| `NotFriendsException` | 400 | Chọn lại bạn bè hợp lệ |
| `InvalidSplitTotalAmountException` | 400 | Điều chỉnh tổng phần bạn không vượt hóa đơn |
| `NotSplitOwnerException` | 403 | Chặn người không phải chủ điều chỉnh/chốt/hủy |
| `NotSplitParticipantException` | 403 | Chặn đọc/phản hồi ngoài phạm vi |
| `SplitConsensusNotReachedException` | 400 | Chờ đồng thuận, hiển thị số người chờ/đề xuất/từ chối |
| `SplitAlreadyConfirmedException` | 400 | Phiên đã chốt, không tiếp tục thương lượng |
| `SplitAlreadyCancelledException` | 400 | Phiên đã hủy, không thao tác tiếp |
| `InvalidSplitActionException` | 400 | Danh sách trùng/sai, số tiền không hợp lệ hoặc hành động không phù hợp |
| JWT không hợp lệ / thiếu permission | 401 / 403 | Đăng nhập lại hoặc từ chối hành động |
| Xung đột phiên bản phân bổ | Đề xuất 409 | Tải lại phiên mới nhất trước khi phản hồi |
| Lỗi DB trong lúc chốt | Theo lỗi hệ thống | Rollback phiên, Loan và liên kết; không tạo công nợ dở dang |

---

## 4. LUỒNG NGHIỆP VỤ & TÍCH HỢP LIÊN MODULE

Các bước ghi **cần bổ sung** trong sơ đồ là yêu cầu chưa được bảo đảm bởi code hiện tại. Sự kiện/thông báo sau commit không thuộc nhánh rollback dữ liệu tài chính.

### 4.1. Sơ đồ Tạo phiên chia giao dịch

```mermaid
flowchart TD
    A([Chọn giao dịch chi tiêu đã thanh toán]) --> B[Chọn bạn bè và cách chia]
    B --> C{Chia đều hay tùy chỉnh?}
    C -->|Chia đều| D[Tính phần mỗi bạn và cộng tiền dư vào phần chủ]
    C -->|Tùy chỉnh| E[Nhập phần từng bạn, tự tính phần chủ]
    D --> F[Hiển thị tổng phân bổ và gửi yêu cầu]
    E --> F
    F --> G{Đúng chủ, giao dịch hợp lệ, chưa có phiên và bạn bè hợp lệ?}
    G -->|Không| H[Trả lỗi và giữ dữ liệu form]
    G -->|Có| I{Phân bổ hợp lệ và bảo toàn tổng tiền?}
    I -->|Không| H
    I -->|Có| J[Bắt đầu transaction DB]
    J --> K[Lưu phiên pending và các bạn pending]
    K --> L[Thêm phần chủ accepted, isSettled true]
    L --> M{Lưu thành công?}
    M -->|Không| N[ROLLBACK]
    N --> H
    M -->|Có| O[COMMIT]
    O --> P[Gửi thông báo yêu cầu cho từng bạn]
    P --> Q([Mở chi tiết phiên, chờ phản hồi])
```

Không thay đổi số dư hoặc tạo khoản nợ trong luồng này. Ràng buộc unique trên giao dịch cần xử lý cả trường hợp hai request tạo phiên đồng thời.

### 4.2. Sơ đồ Phản hồi & Đồng thuận

```mermaid
flowchart TD
    A([Bạn mở yêu cầu chia tiền]) --> B{Đúng người tham gia và phiên chưa chốt hoặc hủy?}
    B -->|Không| C[Không cho phản hồi]
    B -->|Có| D[Kiểm tra phiên bản phân bổ và khóa phiên - cần bổ sung]
    D --> E{Chọn phản hồi}
    E -->|Đồng ý| F[Lưu accepted cho phần hiện tại]
    E -->|Từ chối| G[Lưu rejected và lời nhắn]
    E -->|Đề xuất| H{Số tiền đề xuất lớn hơn 0 và nhỏ hơn tổng?}
    H -->|Không| I[Yêu cầu sửa số tiền]
    I --> E
    H -->|Có| J[Lưu proposed, số tiền đề xuất và lời nhắn]
    F --> K[Tính lại trạng thái toàn bộ bạn trong cùng transaction - cần bổ sung]
    G --> K
    J --> K
    K --> L{Tất cả bạn bè accepted?}
    L -->|Có| M[Phiên all_accepted]
    L -->|Không| N[Phiên pending]
    M --> O[Sau lưu thành công: thông báo chủ và tải lại phiên]
    N --> O
    O --> P([Chờ chủ chốt hoặc điều chỉnh])
```

### 4.3. Sơ đồ Điều chỉnh phân bổ

```mermaid
flowchart TD
    A([Chủ xem phản hồi và đề xuất]) --> B[Nhập mức phân bổ mới cho cùng tập bạn]
    B --> C{Đúng chủ, phiên còn mở, danh sách và tổng tiền hợp lệ?}
    C -->|Không| D[Trả lỗi, không thay đổi phiên]
    C -->|Có| E[Bắt đầu transaction, khóa hoặc version phiên - cần bổ sung]
    E --> F[Đổi kiểu custom, phiên pending]
    F --> G[Cập nhật phần bạn, reset pending và xóa đề xuất cũ]
    G --> H[Cập nhật phần chủ, giữ accepted]
    H --> I{Lưu thành công?}
    I -->|Không| J[ROLLBACK]
    J --> D
    I -->|Có| K[COMMIT]
    K --> L[Gửi thông báo mức mới cho tất cả bạn]
    L --> M([Toàn bộ bạn xác nhận lại])
```

Việc reset đề xuất cũ cần lưu null thực sự; phản hồi ở phiên bản cũ phải bị từ chối sau khi phân bổ mới có hiệu lực.

### 4.4. Sơ đồ Chốt phiên & Tạo công nợ

```mermaid
flowchart TD
    A([Chủ bấm Chốt phiên]) --> B{Đúng chủ và phiên chưa chốt hoặc hủy?}
    B -->|Không| C[Trả lỗi và tải lại dữ liệu]
    B -->|Có| D[Bắt đầu transaction DB]
    subgraph CONFIRM [Chốt và tạo công nợ trong cùng transaction]
        D --> E[Khóa phiên, đọc lại phân bổ và giao dịch nguồn - cần bổ sung]
        E --> F{Nguồn hợp lệ và tất cả bạn đồng ý phiên bản hiện tại?}
        F -->|Không| G[ROLLBACK]
        F -->|Có| H[Tạo một Loan LENT cho mỗi bạn, affectsBalance false]
        H --> I[Gắn loanId cho từng người và đánh dấu phiên confirmed]
        I --> J{Tất cả bản ghi lưu thành công?}
        J -->|Không| G
        J -->|Có| K[COMMIT]
    end
    G --> C
    K --> L[Gửi thông báo chốt và làm mới sổ nợ]
    L --> M([Theo dõi tiền cần thu qua các Loan liên kết])
```

Chốt không trừ thêm tiền chủ, không trừ tiền bạn và không tạo giao dịch chi lần hai. Khóa phiên/chống tạo nợ trùng là phần cần hoàn thiện, không chỉ dựa vào nút loading trên mobile.

### 4.5. Sơ đồ Hủy phiên

```mermaid
flowchart TD
    A([Chủ chọn Hủy phiên]) --> B{Xác nhận hủy?}
    B -->|Không| C([Giữ nguyên phiên])
    B -->|Có| D{Đúng chủ và phiên pending hoặc all_accepted?}
    D -->|Không| E[Từ chối thao tác]
    D -->|Có| F[Khóa hoặc kiểm tra version khi lưu - cần bổ sung]
    F --> G{Phiên vẫn chưa chốt hoặc hủy?}
    G -->|Không| E
    G -->|Có| H[Lưu cancelled, giữ lịch sử]
    H --> I[Gửi thông báo hủy tới bạn bè]
    I --> J([Đóng thương lượng, giữ nguyên giao dịch gốc])
```

### 4.6. Tích hợp liên module

| Module | Trách nhiệm & Ranh giới |
| :--- | :--- |
| Transactions | Cung cấp giao dịch gốc, số tiền, tài khoản; phối hợp chặn sửa/xóa làm sai phiên chia |
| Friends | Kiểm tra quan hệ bạn bè khi tạo; xác định chính sách khi hủy kết bạn/chặn sau đó |
| Wallets / Accounts | Xác thực quyền tài sản tại thời điểm thao tác; số dư không đổi chỉ vì thương lượng hoặc chốt |
| Loans | Lưu khoản phải thu và lịch sử thanh toán; đồng bộ remainingAmount/isSettled về phiên |
| Notifications | Lưu và đẩy thông báo yêu cầu/phản hồi/chốt/hủy tới đúng người nhận |
| Messages | Trao đổi thêm khi có bất đồng; tin nhắn không tự thay thế phản hồi được lưu trong phiên |
| Reports / Budgets | Phân biệt dòng tiền gốc, khoản phải thu và khoản tiền thực thu; tránh tính tác động hai lần |
| Audit Logs | Cần tích hợp truy vết thay đổi phân bổ, phản hồi, chốt và hủy theo cơ chế chuẩn |

---

## 5. CÔNG NGHỆ SỬ DỤNG & VAI TRÒ TRONG MODULE

### 5.1. Tổng hợp công nghệ

| Công nghệ / Cơ chế | Phạm vi sử dụng | Giá trị |
| :--- | :--- | :--- |
| NestJS, class-validator, JWT, permission động | Trực tiếp | Phân tầng xử lý, kiểm tra dữ liệu và quyền hệ thống kết hợp vai trò phiên |
| PostgreSQL + TypeORM, transaction ACID | Trực tiếp | Lưu phiên/người tham gia, điều chỉnh phân bổ và tạo Loan đồng bộ |
| Unique constraint và khóa ngoại | Trực tiếp | Một phiên cho một giao dịch, một dòng cho một người trong phiên, liên kết công nợ |
| Khóa dòng / optimistic version trên phiên | Cần bổ sung | Chống phản hồi cũ, điều chỉnh/chốt/hủy đồng thời và tạo nợ lặp |
| Socket.IO | Gián tiếp qua NotificationsModule | Đẩy thông báo cá nhân cho chủ và bạn bè |
| Flutter + Riverpod + Dio | Trực tiếp trên mobile | Quản lý form, hành động bất đồng bộ, gọi backend và làm mới màn hình |
| Redis / queue / cron job | Chưa thấy dùng trực tiếp trong module | Không coi là cơ chế đã có để khóa phiên, retry thông báo hoặc tự chốt |

### 5.2. PostgreSQL + TypeORM: Toàn vẹn phiên chia và công nợ

- `expense_splits`: Liên kết giao dịch, ví, chủ, tổng tiền, cách chia và trạng thái; `transactionId` unique.
- `split_participants`: Lưu phần từng người, phản hồi, đề xuất, ghi chú, `loanId`, `isSettled`; unique trên cặp `(splitId, userId)`.
- Tiền dùng cột `decimal(15,2)` và DecimalTransformer; phép tính trong Service hiện dùng Number/`round2`, cần kiểm chứng sai số ở biên và từng đồng tiền.
- Tạo phiên, điều chỉnh và chốt dùng `DataSource.transaction` với cùng manager cho các bản ghi liên quan.

Transaction ACID không tự ngăn việc hai request đều đọc phiên chưa chốt trước khi cùng mở transaction. Cần khóa dòng phiên hoặc kiểm tra version **bên trong transaction**, rồi đọc lại đồng thuận. Ràng buộc unique của Participant không tự ngăn tạo nhiều Loan cho một lần chốt nếu mỗi request đều sinh ID Loan mới.

### 5.3. Socket.IO: Thông báo cá nhân thay đổi phiên chia

```mermaid
sequenceDiagram
    participant S as SplitExpensesService
    participant N as NotificationsService
    participant DB as Cơ sở dữ liệu
    participant G as NotificationGateway
    participant U as Client người nhận
    S->>S: Hoàn tất lưu thay đổi nghiệp vụ
    S->>N: createNotification với người nhận và splitId
    N->>N: Kiểm tra tùy chọn nhận thông báo
    alt Cho phép nhận
        N->>DB: Lưu thông báo và lấy số chưa đọc
        N->>G: sendNotificationToUser
        G-->>U: notification:received
        G-->>U: notification:unread_count
        U->>U: Điều hướng hoặc tải lại chi tiết phiên
    else Tắt loại thông báo
        N-->>S: Không tạo thông báo
    end
```

- Gateway dùng namespace `/notifications`, xác thực JWT, phòng cá nhân `user:<userId>`.
- Chưa thấy gateway/phòng riêng cho phiên chia hoặc sự kiện như `split:updated` trong module; thông báo không đồng nghĩa màn hình chi tiết trên mọi thiết bị tự cập nhật.
- `sendNotificationSafe` bắt lỗi và ghi log để lỗi gửi thông báo không làm thất bại nghiệp vụ đã lưu.
- Thông báo được lưu DB nếu cài đặt người nhận cho phép, rồi đẩy qua socket. Chưa có bằng chứng ở luồng này về push hệ điều hành qua FCM/APNs; không đồng nhất Socket.IO với push khi app đã tắt.
- Chưa có queue retry bền vững cho thông báo lỗi. Client cần tải lại phiên khi mở thông báo, quay lại màn hình hoặc kết nối lại.

### 5.4. Flutter Riverpod: Trạng thái thương lượng trên mobile

Mobile có màn hình chọn hóa đơn, danh sách phiên, chi tiết; giao diện nhập chia còn sử dụng `split_bill_bottom_sheet.dart` trong feature Transactions. Các provider quản lý danh sách, tổng quan, chi tiết và trạng thái thực hiện hành động.

Sau phản hồi/chốt/hủy, code đã có refresh/invalidate một số provider. Cần rà soát thêm khi tạo/điều chỉnh/thanh toán để cập nhật tổng quan, sổ nợ, giao dịch liên quan và thiết bị của người khác. Danh sách hiện tải trang đầu giới hạn 50 phiên; cần cơ chế tải thêm để không bỏ sót phiên cũ.

Nút loading ngăn bấm lặp tại thiết bị nhưng không thay thế idempotency hoặc kiểm soát đồng thời phía server. UI phải hiển thị rõ ai còn chờ, ai đề xuất và vì sao chưa được chốt.

### 5.5. Redis, Cron job & Queue: Ranh giới hiện tại

- Qua code Module/Service/Repository của Split Expenses, chưa thấy dùng trực tiếp Redis, `@Cron`, producer/consumer Bull/BullMQ hoặc EventEmitter2 riêng.
- Không có lịch tự chốt phiên, tự chấp thuận bạn bè, hết hạn lời mời hoặc tự nhắc tiền được xác nhận trong module hiện tại. Những chức năng đó cần đặc tả riêng nếu bổ sung.
- Cron của Giao dịch định kỳ hoặc Ngân sách không thay thế quy trình đồng thuận của phiên chia.
- Nếu cần đảm bảo thông báo được gửi lại sau sự cố, có thể mở rộng theo transactional outbox + worker/queue. Đây là đề xuất, không phải phần đã triển khai.
- PostgreSQL là nguồn dữ liệu chuẩn cho phiên và nợ; không chuyển trạng thái đồng thuận hoặc số nợ sang cache để làm nguồn quyết định chốt.

---

## 6. KẾ HOẠCH TRIỂN KHAI KỸ THUẬT (ACTIONABLE CHECKLIST)

### Giai đoạn 1: Chuẩn hóa quy tắc và mô hình dữ liệu

- [x] Đã có Entity phiên/người tham gia, enum, DTO, Mapper và ràng buộc unique trong Entity.
- [ ] Thống nhất quy tắc dư thuộc chủ trên cả backend, mobile và tài liệu cũ.
- [ ] Chặn hoặc triển khai đầy đủ chia theo phần trăm; không coi enum là chức năng đã hoàn chỉnh.
- [ ] Chuẩn hóa tiền tệ, độ chính xác, giới hạn số tiền và trường hợp phần bạn bằng 0.
- [ ] Chốt chính sách tạo lại phiên hủy, quan hệ bạn bè thay đổi và sửa/xóa giao dịch nguồn.
- [ ] Thêm phiên bản phân bổ hoặc cơ chế tương đương để xác nhận đúng mức tiền đã xem.
- [ ] Kiểm tra migration/schema thực tế khớp Entity trước khi thay đổi ràng buộc.

### Giai đoạn 2: Đồng thời & Tính toàn vẹn

- [x] Đã có transaction DB cho tạo phiên, điều chỉnh phân bổ và chốt tạo Loan.
- [ ] Khóa/version phiên trong mọi hành động ảnh hưởng trạng thái; dùng thứ tự khóa nhất quán.
- [ ] Gộp lưu phản hồi và tính lại đồng thuận trong một transaction.
- [ ] Chống chốt trùng và xử lý tạo phiên trùng ở cả kiểm tra nghiệp vụ lẫn lỗi unique DB.
- [ ] Kiểm tra danh sách ID duy nhất khi điều chỉnh; reset proposedAmount bằng null thực sự.
- [ ] Từ chối phản hồi dựa trên phân bổ cũ và xử lý xung đột điều chỉnh/chốt/hủy.

### Giai đoạn 3: Công nợ & Nguồn giao dịch

- [x] Luồng chốt đã tạo Loan LENT với `affectsBalance = false` và gắn `loanId`.
- [ ] Gán tiền tệ đúng từ giao dịch, kiểm tra tài khoản tồn tại; bỏ fallback walletId vào accountId.
- [ ] Kiểm tra lại quyền ví, giao dịch chưa xóa, số tiền và tài khoản nguồn trước chốt.
- [ ] Đồng bộ `isSettled` khi Loan trả hết; tổng quan lấy số nợ còn lại khi trả một phần.
- [ ] Ngăn sửa/xóa Loan liên kết làm mồ côi dữ liệu phiên hoặc làm sai nghĩa vụ đã chốt.
- [ ] Bảo vệ giao dịch nguồn khi có phiên mở/đã chốt, không dựa vào cascade của xóa vật lý.
- [ ] Thống nhất quy tắc Báo cáo/Ngân sách cho chi nhóm và thu hồi tiền để tránh tính hai lần.

### Giai đoạn 4: Thông báo, Quyền & Audit

- [x] Đã có JWT, permission hệ thống, kiểm tra chủ/người tham gia và thông báo qua NotificationsModule.
- [ ] Bổ sung audit theo cơ chế `@Auditable` tại Controller cho các hành động thay đổi dữ liệu, theo hướng dẫn backend hiện hành.
- [ ] Phân biệt thông báo từ chối/hủy/đề xuất; dùng đúng tiền tệ và điều hướng về phiên tương ứng.
- [ ] Rà soát dữ liệu chia sẻ để không lộ số dư hoặc giao dịch ngoài phạm vi.
- [ ] Kiểm thử thông báo tắt/lỗi và client kết nối lại; không tạo lại công nợ do lỗi hậu xử lý.
- [ ] Quyết định nhu cầu tự làm mới chi tiết qua socket trước khi thêm sự kiện hoặc hạ tầng mới.

### Giai đoạn 5: Mobile UI & Trải nghiệm đồng thuận

- [x] Đã có màn hình danh sách, chọn giao dịch, chi tiết và bộ provider hành động.
- [ ] Chỉ hiển thị giao dịch phù hợp để tạo phiên: đúng chủ, EXPENSE, chưa có phiên.
- [ ] Hiển thị phần chủ, phần từng bạn, tổng còn lại và tiền tệ; đối chiếu với kết quả server.
- [ ] Sau điều chỉnh, thể hiện rõ mọi bạn cần xác nhận lại; không giữ nhãn đồng ý cũ.
- [ ] Phân biệt “Đã đồng ý”, “Đã chốt”, “Đã trả một phần” và “Đã thanh toán”.
- [ ] Làm mới danh sách/tổng quan/chi tiết/sổ nợ sau thao tác và khi nhận thông báo; thêm phân trang.
- [ ] Khóa hành động trong lúc gửi; lỗi mạng giữ dữ liệu và tải lại trạng thái trước retry thao tác chốt.

### Giai đoạn 6: Kiểm thử & Nghiệm thu

- [x] Đã có `finora_be/test/split-expenses/split-expenses.service.spec.ts` với các ca chia đều, quyền, phản hồi và chốt.
- [ ] Bổ sung unit test cho điều chỉnh, hủy, đề xuất cũ, percentage, tiền tệ và tổng quan trả một phần.
- [ ] Kiểm thử tích hợp DB cho unique constraint, rollback khi tạo Loan lỗi và chốt đồng thời.
- [ ] Kiểm thử phân bổ mới cạnh tranh với phản hồi/chốt/hủy, kể cả nhiều thiết bị.
- [ ] Kiểm thử luồng mobile chủ và bạn, trạng thái rỗng/lỗi/mất mạng và truy cập trái quyền.
- [ ] Chạy build/test backend và kiểm tra Flutter theo phạm vi thay đổi, ghi kết quả thực tế trước nghiệm thu.

---

## 7. KỊCH BẢN NGHIỆM THU QUAN TRỌNG (ACCEPTANCE CRITERIA)

| STT | Kịch bản | Kết quả kỳ vọng |
| :---: | :--- | :--- |
| 1 | 100.000đ chia chủ và hai bạn | Mỗi bạn 33.333đ, chủ 33.334đ; tổng đúng 100.000đ |
| 2 | Custom: tổng hóa đơn 300.000đ, hai bạn 80.000đ và 120.000đ | Phần chủ 100.000đ |
| 3 | Tổng phần bạn vượt hóa đơn hoặc danh sách trùng | Từ chối, không lưu phiên/điều chỉnh dở dang |
| 4 | Người khác trong ví muốn chia giao dịch không do mình tạo | Bị từ chối theo quyền chủ giao dịch |
| 5 | Chọn chính chủ, người lạ hoặc quá 50 bạn | Báo lỗi, không tạo phiên |
| 6 | Hai request tạo phiên cùng giao dịch | Chỉ có một phiên, lỗi còn lại được xử lý rõ |
| 7 | Một bạn từ chối hoặc đề xuất | Phiên chưa thể chốt, không tạo Loan |
| 8 | Tất cả bạn đồng ý | Chuyển all_accepted, vẫn chờ chủ chốt |
| 9 | Điều chỉnh sau khi có người đồng ý | Mọi bạn về pending, đề xuất cũ được xóa, phần chủ tính lại |
| 10 | Người phản hồi dựa trên phân bổ cũ | Báo xung đột, yêu cầu xem lại mức mới |
| 11 | Hai bạn phản hồi đồng thời | Đồng thuận cuối khớp trạng thái mới nhất của tất cả người tham gia |
| 12 | Chủ chốt thành công | Mỗi bạn có một Loan phải thu của chủ; liên kết đúng, không đổi số dư |
| 13 | Hai request chốt hoặc chốt cạnh tranh hủy | Một kết quả hợp lệ; không sinh nợ trùng hoặc vừa confirmed vừa cancelled |
| 14 | Lỗi tạo Loan của một người | Rollback toàn bộ Loan, liên kết và trạng thái chốt |
| 15 | Hủy phiên chưa chốt | Cancelled, giữ chi gốc và số dư, không còn thao tác thương lượng |
| 16 | Xóa mềm hoặc sửa tổng giao dịch nguồn | Chặn hoặc đồng bộ theo chính sách; không để phiên/nợ sai tiền |
| 17 | Bạn trả 40.000đ trên khoản 100.000đ | Loan còn 60.000đ, tổng quan phản ánh 60.000đ, chưa settled |
| 18 | Trả hết khoản nợ | remainingAmount bằng 0, người tham gia settled, tổng quan không còn cộng khoản này |
| 19 | Tắt thông báo hoặc gửi socket lỗi | Thay đổi nghiệp vụ đã lưu vẫn có hiệu lực; mở lại thấy dữ liệu chuẩn |
| 20 | Phiên ngoại tệ hoặc tổng hợp nhiều đồng tiền | Nợ/thông báo đúng tiền tệ; tổng quan không cộng trực tiếp các đồng tiền khác nhau |
| 21 | Người ngoài phiên mở chi tiết hoặc phản hồi hộ | Bị từ chối, không lộ thông tin tài chính của chủ |
| 22 | Chia theo phần trăm chưa triển khai | Bị chặn rõ ràng hoặc tính đúng khi đã triển khai, không xử lý ngầm như custom |

---

## 8. TÀI LIỆU & MÃ NGUỒN THAM CHIẾU

- [Phân tích nghiệp vụ chia giao dịch ban đầu](split_expense_business_analysis.md)
- [Kế hoạch triển khai Split Expenses ban đầu](ke-hoach-trien-khai-module-split-expenses.md)
- [Quản lý giao dịch thu chi](nghiep-vu-va-ke-hoach-module-giao-dich-thu-chi.md)
- [Vay/nợ](nghiep-vu-va-ke-hoach-module-vay-no.md), [Bạn bè](nghiep-vu-va-ke-hoach-module-ban-be.md), [Tin nhắn](nghiep-vu-va-ke-hoach-module-tin-nhan.md)
- [Ngân sách](nghiep-vu-va-ke-hoach-module-ngan-sach.md), [Dashboard/Báo cáo](nghiep-vu-va-dac-ta-module-dashboard-bao-cao.md)
- Backend nghiệp vụ: `finora_be/src/modules/split-expenses/`, `finora_be/src/modules/loans/loans.service.ts`.
- Thông báo: `finora_be/src/modules/notifications/notifications.service.ts`, `finora_be/src/modules/notifications/gateways/notification.gateway.ts`.
- Mobile: `finora_mb/lib/features/split_expenses/`, `finora_mb/lib/features/transactions/presentation/widgets/split_bill_bottom_sheet.dart`.
- Kiểm thử hiện có: `finora_be/test/split-expenses/split-expenses.service.spec.ts`.
