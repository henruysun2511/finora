# MÔ TẢ LUỒNG NGHIỆP VỤ MODULE CHIA TIỀN NHÓM (SPLIT EXPENSES)

Tài liệu này mô tả chi tiết toàn bộ luồng nghiệp vụ của tính năng **Chia tiền nhóm (Split Bill / Split Expenses)** trong hệ thống **FINORA**, gồm cả ứng dụng điện thoại (**Flutter - `finora_mb`**) và máy chủ (**Backend - `finora_be`**), trình bày theo văn phong dễ hiểu để ai trong team cũng có thể nắm bắt nhanh.

---

## 1. Tổng quan nghiệp vụ: Chia tiền nhóm hoạt động như thế nào?

Khi một nhóm bạn đi ăn uống, du lịch hoặc mua sắm chung và **1 người đứng ra thanh toán toàn bộ hóa đơn trước**, người đó có thể dùng tính năng **Chia tiền nhóm** để chia phần tiền cho từng người bạn.

Điểm quan trọng nhất trong thiết kế của FINORA:
1. **Không làm sai lệch giao dịch gốc**: Khi người trả tiền (Chủ phiên) tạo một đợt chia tiền từ khoản chi 1.000.000đ, giao dịch chi tiêu 1.000.000đ trong ví của họ **vẫn giữ nguyên** (vì thực tế tiền đã rời khỏi ví họ rồi).
2. **Nguyên tắc đồng thuận 100% (Consensus Rule)**:
   - Không ai bị "ép nợ" vô lý. Khi Chủ phiên tạo yêu cầu chia, bạn bè sẽ nhận được thông báo để **Đồng ý**, **Từ chối**, hoặc **Đề xuất lại số tiền khác** (nếu họ nhớ mình gọi ít hơn).
   - Chủ phiên có thể **Điều chỉnh lại mức chia (Rebalance)** rồi gửi bạn bè xác nhận lại.
   - Chỉ khi **100% bạn bè đều bấm Đồng ý** (`ALL_ACCEPTED`), Chủ phiên mới được bấm **Chốt phiên (`Confirm`)**.
3. **Tự động ghi sang Sổ nợ (`Loans`) khi chốt**:
   - Ngay lúc Chủ phiên bấm **Chốt phiên**, hệ thống tự động tạo các khoản **Cho vay / Phải thu (`LENT`)** trong module **Sổ nợ (Loans)** cho từng người bạn, gắn liên kết ngược lại với phiên chia tiền này.
   - Khi bạn bè trả tiền và thanh toán xong bên Sổ nợ (`isSettled = true`), số tiền đang nợ/được nợ trên màn hình Chia tiền nhóm cũng được phản ánh tương ứng.

### Vòng đời trạng thái của một phiên chia tiền (`SplitStatus`)

```mermaid
stateDiagram-v2
    [*] --> PENDING: Chủ phiên tạo chia bill
    PENDING --> PENDING: Bạn bè Từ chối / Đề xuất lại / Chủ phiên Điều chỉnh lại
    PENDING --> ALL_ACCEPTED: 100% bạn bè bấm Đồng ý
    ALL_ACCEPTED --> PENDING: Chủ phiên Điều chỉnh lại tiền (Reset xác nhận)
    ALL_ACCEPTED --> CONFIRMED: Chủ phiên bấm Chốt phiên (Tự tạo Sổ nợ)
    PENDING --> CANCELLED: Chủ phiên Hủy phiên
    ALL_ACCEPTED --> CANCELLED: Chủ phiên Hủy phiên
    CONFIRMED --> [*]
    CANCELLED --> [*]
```

---

## 2. Sơ đồ luồng tổng thể (Từ tạo chia bill đến chốt Sổ nợ)

```mermaid
flowchart TD
    Start["Chủ chi có 1 giao dịch Chi tiêu (EXPENSE)"] --> Pick["Chọn chia ngay ở Chi tiết giao dịch / Thành công / Màn hình Chia tiền nhóm"]
    Pick --> Sheet["Mở bảng SplitBillBottomSheet: chọn Bạn bè & cách chia (Đều / Tùy chỉnh)"]
    Sheet --> PostSplit["Gọi API POST /transactions/:transactionId/splits"]

    PostSplit --> CheckBE["Backend kiểm tra: Chính chủ, là khoản Chi, chưa chia trước đó, tất cả đều là Bạn bè"]
    CheckBE --> SaveSplit["Lưu phiên chia (PENDING) + Chủ phiên (ACCEPTED) + Bạn bè (PENDING)"]
    SaveSplit --> NotifFriend["Gửi thông báo yêu cầu chia tiền tới từng người bạn"]

    NotifFriend --> FriendAct{"Bạn bè phản hồi (POST /splits/:id/respond)"}
    FriendAct -->|"Từ chối hoặc Đề xuất số tiền mới"| OwnerRebalance["Chủ phiên Điều chỉnh lại tiền (PUT /splits/:id/rebalance)"]
    OwnerRebalance --> NotifFriend

    FriendAct -->|"Tất cả bạn bè đều Đồng ý"| ReadyConfirm["Phiên chuyển sang Đã đồng thuận (ALL_ACCEPTED)"]
    ReadyConfirm --> ConfirmBtn["Chủ phiên bấm Chốt phiên (POST /splits/:id/confirm)"]
    ConfirmBtn --> CreateLoans["Tạo tự động khoản nợ LENT trong Sổ nợ (Loans) cho từng bạn bè"]
    CreateLoans --> Done["Phiên chuyển CONFIRMED + Gửi thông báo hoàn tất"]
```

---

## 3. Mô tả chi tiết từng luồng nghiệp vụ (Flutter & Backend)

### 3.1. Luồng xem Tổng quan & Danh sách các phiên chia tiền

**Ý nghĩa nghiệp vụ:** Người dùng muốn biết mình đang có bao nhiêu lời mời chia tiền chờ trả lời, tổng số tiền bạn bè đang nợ mình và tổng số tiền mình đang nợ bạn bè từ các buổi đi chung.

#### Phía Flutter (`finora_mb`):
1. Người dùng mở màn hình **Chia tiền nhóm** (`SplitExpensesScreen`, route `/split-expenses`).
2. Màn hình gọi song song 2 nguồn dữ liệu từ `split_providers.dart`:
   - `splitSummaryProvider` -> gọi **`GET /splits/summary`**: Hiển thị ở thẻ đầu trang (`SplitSummaryHeroCard`) gồm: số yêu cầu chờ phản hồi, tổng tiền người khác nợ mình, tổng tiền mình nợ người khác.
   - `mySplitsProvider` -> gọi **`GET /splits/me`**: Hiển thị danh sách thẻ `SplitCard`.
3. Người dùng có thể lọc danh sách theo 3 tab (`SplitFilterTab`):
   - **Tất cả** (`role = all`)
   - **Tôi đã chi** (`role = owner`)
   - **Tôi được chia** (`role = participant`)

#### Phía Backend (`finora_be`):
1. `SplitsController.getSummary` (`GET /splits/summary`) -> `ExpenseSplitRepository.getSummary`:
   - Đếm số dòng `SplitParticipant` của người dùng đang ở trạng thái `PENDING` thuộc các phiên đang mở (`PENDING` hoặc `ALL_ACCEPTED`).
   - Cộng tổng `assignedAmount` của các phiên đã chốt (`CONFIRMED`) và chưa thanh toán xong (`isSettled = false`) để tách ra 2 con số: **bạn bè nợ mình (`totalOwedToMe`)** và **mình nợ bạn bè (`totalIOwe`)**.
2. `SplitsController.getMySplits` (`GET /splits/me`) -> `ExpenseSplitRepository.findMySplits`:
   - Lọc theo vai trò (`all` / `owner` / `participant`), trạng thái (nếu có) và phân trang, loại bỏ các bản ghi đã xóa mềm (`deletedAt IS NULL`).

---

### 3.2. Luồng Tạo phiên chia tiền mới (2 cách mở)

Người dùng có thể tạo đợt chia tiền từ **3 điểm vào** trên App:
- Ngay sau khi lưu xong giao dịch chi tiêu ở `TransactionSuccessScreen` (bấm chia tiền).
- Trong màn hình `TransactionDetailScreen` (khối `TransactionDetailSplitCard` -> bấm **"Chia tiền ngay"**).
- Trong màn hình `SplitExpensesScreen` -> bấm **"Tạo đợt chia tiền mới"** -> mở `CreateSplitExpenseScreen` (`/split-expenses/create`) để chọn 1 trong 30 khoản chi tiêu gần nhất, sau đó mở bảng `SplitBillBottomSheet`.

#### Phía Flutter (`finora_mb`):
1. Trong `SplitBillBottomSheet`:
   - Chọn hình thức chia (`SplitMode`): **Chia đều (`equal`)** hoặc **Tùy chỉnh (`custom`)**.
   - Chọn danh sách bạn bè từ danh sách bạn bè (`friendsListProvider`).
   - Nếu chọn **Chia đều**: App tính tạm phần mỗi người theo công thức `tổng tiền / (số bạn được chọn + 1)` để người dùng xem trước.
   - Nếu chọn **Tùy chỉnh**: nhập số tiền cho từng người bạn; tổng tiền gán cho bạn bè bắt buộc nhỏ hơn tổng hóa đơn (phần còn lại là phần của Chủ phiên).
2. Bấm xác nhận -> App gửi **`POST /transactions/:transactionId/splits`**, sau đó làm mới `mySplitsProvider` và `splitSummaryProvider`.

#### Phía Backend (`finora_be`):
1. `TransactionSplitsController.createSplit` nhận yêu cầu kèm quyền `SPLIT_EXPENSES_CREATE`.
2. `SplitExpensesService.createSplit` kiểm tra chặt chẽ các điều kiện nghiệp vụ:
   - Giao dịch gốc phải tồn tại và chưa bị xóa.
   - Chỉ người tạo giao dịch (`transaction.createdBy`) mới có quyền mở chia tiền.
   - Chỉ áp dụng cho giao dịch **Chi tiêu (`EXPENSE`)**.
   - Giao dịch này **chưa từng có** phiên chia tiền đang hoạt động trước đó.
   - Danh sách người tham gia không được chứa chính mình, không được trùng lặp người, và **bắt buộc phải là bạn bè** với chủ phiên (`friendsService.areFriends`).
3. Tính toán lại số tiền phân bổ ở Backend để đảm bảo chính xác:
   - Nếu `EQUAL`: chia lấy phần nguyên (`Math.floor`), phần lẻ dư (nếu chia không hết) cộng vào phần của Chủ phiên để tổng luôn khớp 100%.
   - Nếu `CUSTOM`: kiểm tra từng người > 0 và tổng của bạn bè không vượt quá tổng hóa đơn.
4. Trong 1 phiên DB an toàn (`dataSource.transaction`):
   - Lưu `ExpenseSplit` với trạng thái `PENDING`.
   - Lưu `SplitParticipant` cho từng bạn bè (`status = PENDING`, `isSettled = false`) và 1 dòng cho Chủ phiên (`status = ACCEPTED`, `isSettled = true`).
5. Gửi thông báo `SPLIT_REQUEST` tới từng người bạn.

---

### 3.3. Luồng Xem chi tiết & Bạn bè phản hồi (Đồng ý / Từ chối / Đề xuất lại)

```mermaid
sequenceDiagram
    actor Friend as Bạn bè được chia
    participant Detail as SplitExpenseDetailScreen (Flutter)
    participant Ctrl as SplitsController (BE)
    participant Svc as SplitExpensesService (BE)

    Friend->>Detail: Mở chi tiết phiên chia (/split-expenses/:id)
    Detail->>Ctrl: GET /splits/:splitId
    Ctrl-->>Detail: Trả về thông tin hóa đơn, tiến độ đồng thuận & danh sách người tham gia

    alt Bạn bè bấm Đồng ý
        Friend->>Detail: Bấm "Đồng ý"
        Detail->>Ctrl: POST /splits/:id/respond { action: "accept" }
        Ctrl->>Svc: Cập nhật participant = ACCEPTED
        Svc->>Svc: Kiểm tra nếu tất cả bạn bè đã ACCEPTED -> đổi split.status = ALL_ACCEPTED
    else Bạn bè bấm Từ chối
        Friend->>Detail: Bấm "Từ chối"
        Detail->>Ctrl: POST /splits/:id/respond { action: "reject" }
        Ctrl->>Svc: Cập nhật participant = REJECTED, split.status = PENDING
    else Bạn bè Đề xuất số tiền khác
        Friend->>Detail: Mở ProposeAmountDialog, nhập số tiền đề xuất + lý do
        Detail->>Ctrl: POST /splits/:id/respond { action: "propose", proposedAmount, note }
        Ctrl->>Svc: Lưu proposedAmount, participant = PROPOSED, split.status = PENDING
    end

    Svc-->>Ctrl: Gửi thông báo cho Chủ phiên & trả kết quả
    Ctrl-->>Detail: Làm mới giao diện chi tiết & danh sách
```

#### Điểm nổi bật trên giao diện `SplitExpenseDetailScreen`:
- Hiển thị tổng hóa đơn, người thanh toán, chế độ chia.
- Thanh tiến độ đồng thuận (`ConsensusTrackerCard`): hiển thị % bạn bè đã đồng ý (ví dụ: `2/3 bạn bè đã đồng ý`).
- Nếu người xem là **Bạn bè** và phiên chưa chốt/chưa hủy (`canRespond`): hiện nổi bật hộp **"Yêu cầu phản hồi từ bạn"** với 3 nút: **Đồng ý**, **Đề xuất lại** (mở `ProposeAmountDialog`), **Từ chối**.
- Danh sách từng người (`SplitParticipantTile`) hiển thị rõ ai đang chờ, ai đã đồng ý, ai đề xuất lại số tiền bao nhiêu và ghi chú đi kèm.

---

### 3.4. Luồng Chủ phiên Điều chỉnh lại phân bổ (`Rebalance`), Chốt phiên (`Confirm`) hoặc Hủy (`Cancel`)

1. **Điều chỉnh lại tiền (`PUT /splits/:splitId/rebalance`)**:
   - Khi có người từ chối hoặc đề xuất số tiền khác, Chủ phiên mở menu góc trên -> chọn **"Điều chỉnh phân bổ"** (`RebalanceSplitSheet`).
   - Chủ phiên nhập lại số tiền cho từng người bạn (hệ thống tự trừ ra phần còn lại của Chủ phiên).
   - Khi lưu, Backend chuyển phiên sang `CUSTOM`, đưa trạng thái phiên về `PENDING`, **đặt lại trạng thái phản hồi của tất cả bạn bè về `PENDING`** và xóa số tiền đề xuất cũ, đồng thời gửi thông báo mời mọi người xác nhận lại.
2. **Chốt phiên chia tiền (`POST /splits/:splitId/confirm`)**:
   - Chủ phiên chỉ bấm được khi **100% bạn bè đã đồng ý** (nếu còn ai `PENDING`, `PROPOSED` hoặc `REJECTED`, Backend sẽ chặn và báo lỗi `SplitConsensusNotReachedException`).
   - Khi xác nhận chốt trong hộp thoại cảnh báo, Backend mở DB Transaction:
     - Đổi trạng thái `ExpenseSplit` thành `CONFIRMED`.
     - Với mỗi người bạn, tạo ngay 1 bản ghi `Loan` (loại `LENT` – khoản cho vay/phải thu, `status = ACTIVE`, `affectsBalance = false` để không cộng trừ ví lần nữa) và lưu `loanId` vào `SplitParticipant`.
     - Gửi thông báo `SPLIT_CONFIRMED` tới tất cả bạn bè.
3. **Hủy phiên (`DELETE /splits/:splitId`)**:
   - Chỉ Chủ phiên mới được hủy và chỉ hủy được khi phiên chưa `CONFIRMED` hoặc chưa `CANCELLED`.
   - Đổi trạng thái thành `CANCELLED` và thông báo cho các thành viên.

---

## 4. Danh sách API chính của Module

| Chức năng | Method & Endpoint (Backend) | Quyền yêu cầu | Ghi chú |
| :--- | :--- | :--- | :--- |
| Tạo phiên chia tiền từ giao dịch | `POST /transactions/:transactionId/splits` | `SPLIT_EXPENSES_CREATE` | Chỉ chủ giao dịch `EXPENSE` được tạo |
| Lấy phiên chia theo mã giao dịch | `GET /transactions/:transactionId/splits` | `SPLIT_EXPENSES_READ` | Chủ phiên hoặc người tham gia xem |
| Danh sách các phiên chia của tôi | `GET /splits/me` | `SPLIT_EXPENSES_READ` | Hỗ trợ lọc `role` (`all`/`owner`/`participant`), `status` |
| Thống kê tổng quan chia tiền | `GET /splits/summary` | `SPLIT_EXPENSES_READ` | Đếm chờ xác nhận, tổng nợ mình / mình nợ |
| Xem chi tiết 1 phiên chia | `GET /splits/:splitId` | `SPLIT_EXPENSES_READ` | Kèm danh sách người tham gia & tiến độ |
| Bạn bè phản hồi yêu cầu chia | `POST /splits/:splitId/respond` | `SPLIT_EXPENSES_UPDATE` | `action`: `accept`, `reject`, `propose` |
| Chủ phiên điều chỉnh lại mức chia | `PUT /splits/:splitId/rebalance` | `SPLIT_EXPENSES_UPDATE` | Reset phản hồi của bạn bè về `PENDING` |
| Chốt phiên & tự tạo Sổ nợ | `POST /splits/:splitId/confirm` | `SPLIT_EXPENSES_UPDATE` | Yêu cầu 100% bạn bè đã `ACCEPTED` |
| Hủy phiên chia tiền | `DELETE /splits/:splitId` | `SPLIT_EXPENSES_DELETE` | Chỉ hủy được khi chưa chốt |

---

## 5. Danh sách các file liên quan & Vai trò từng file

### 5.1. Phía Flutter (`finora_mb`)

#### A. Lớp Màn hình (Screens) — `lib/features/split_expenses/presentation/screens/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `split_expenses_screen.dart` | **Màn hình chính Chia tiền nhóm**: Hiển thị thẻ tổng quan dòng tiền nợ/được nợ, nút tạo đợt chia mới, 3 tab lọc và danh sách các phiên chia tiền. |
| `create_split_expense_screen.dart` | **Màn hình chọn hóa đơn chia tiền**: Tải 30 giao dịch chi tiêu gần nhất để người dùng chọn 1 khoản và mở bảng chia bill (`SplitBillBottomSheet`). |
| `split_expense_detail_screen.dart` | **Màn hình Chi tiết đợt chia bill**: Hiện số tiền tổng, thanh tiến độ đồng thuận, khung phản hồi cho bạn bè, danh sách từng thành viên và menu Điều chỉnh / Chốt / Hủy cho Chủ phiên. |

#### B. Lớp Thành phần giao diện con (Widgets)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `lib/features/split_expenses/presentation/widgets/split_summary_hero_card.dart` | Thẻ tổng quan đầu trang hiện số yêu cầu chờ duyệt, tổng bạn bè nợ mình và tổng mình nợ bạn bè. |
| `lib/features/split_expenses/presentation/widgets/split_card.dart` | Thẻ tóm tắt 1 phiên chia tiền trong danh sách (tên khoản chi, vai trò, tiến độ, trạng thái). |
| `lib/features/split_expenses/presentation/widgets/consensus_tracker_card.dart` | Thanh tiến độ hiển thị % bạn bè đã đồng ý hoặc trạng thái Đã đồng thuận / Đã chốt / Đã hủy. |
| `lib/features/split_expenses/presentation/widgets/split_participant_tile.dart` | Dòng hiển thị 1 thành viên trong phiên (tên, số tiền được chia, số tiền đề xuất lại nếu có, trạng thái đồng ý/chờ/từ chối). |
| `lib/features/split_expenses/presentation/widgets/propose_amount_dialog.dart` | Hộp thoại cho bạn bè nhập số tiền muốn đề xuất lại kèm ghi chú lý do. |
| `lib/features/split_expenses/presentation/widgets/rebalance_split_sheet.dart` | Bảng trượt cho Chủ phiên chỉnh sửa lại số tiền của từng bạn bè rồi gửi xác nhận lại. |
| `lib/features/transactions/presentation/widgets/split_bill_bottom_sheet.dart` | Bảng tạo phiên chia tiền dùng chung ở Chi tiết giao dịch, Màn hình thành công và Tạo chia bill (chọn bạn bè, chọn Chia đều hoặc Tùy chỉnh). |

#### C. Lớp Quản lý trạng thái, Dữ liệu & Điều hướng (Providers, Domain, Data)
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `lib/features/split_expenses/presentation/providers/split_providers.dart` | Quản lý toàn bộ state: `splitSummaryProvider`, `splitFilterTabProvider`, `mySplitsProvider`, `splitDetailProvider`, và `splitActionsProvider` (xử lý gọi respond/confirm/cancel/rebalance + tự làm mới màn hình). |
| `lib/features/split_expenses/domain/models/split_enums.dart` | Định nghĩa các enum trạng thái phiên (`SplitStatus`), trạng thái thành viên (`ParticipantStatus`) và kiểu chia (`SplitType`) kèm nhãn tiếng Việt. |
| `lib/features/split_expenses/domain/models/expense_split_model.dart` | Mô hình đại diện cho 1 phiên chia tiền cùng các helper tính tỷ lệ đồng thuận, kiểm tra chủ phiên. |
| `lib/features/split_expenses/domain/models/split_participant_model.dart` | Mô hình đại diện cho từng người tham gia trong phiên chia tiền. |
| `lib/features/split_expenses/domain/models/my_splits_summary_model.dart` | Mô hình chứa 3 số liệu thống kê tổng quan của màn hình Chia tiền nhóm. |
| `lib/features/split_expenses/domain/repositories/split_repository.dart` | Bản hợp đồng quy định các hàm thao tác dữ liệu chia tiền nhóm. |
| `lib/features/split_expenses/data/services/split_api_service.dart` | Gọi trực tiếp các HTTP API bằng `Dio` tới `/transactions/:id/splits` và `/splits/...`. |
| `lib/features/split_expenses/data/repositories/split_repository_impl.dart` | Triển khai `SplitRepository` bằng cách gọi `SplitApiService`. |
| `lib/app/router/app_router.dart` & `route_names.dart` | Khai báo route `/split-expenses`, `/split-expenses/create`, `/split-expenses/:id`. |

---

### 5.2. Phía Backend (`finora_be`)

#### A. Các file trong Module Split Expenses — `src/modules/split-expenses/`
| File | Vai trò dễ hiểu |
| :--- | :--- |
| `split-expenses.module.ts` | Đăng ký module với NestJS, khai báo entity `ExpenseSplit`, `SplitParticipant`, `Loan` và kết nối với `TransactionsModule`, `FriendsModule`, `NotificationsModule`. |
| `controllers/transaction-splits.controller.ts` | Tiếp nhận 2 API gắn theo giao dịch: `POST` và `GET /transactions/:transactionId/splits`. |
| `controllers/splits.controller.ts` | Tiếp nhận các API quản lý phiên chia: `me`, `summary`, `:splitId`, `respond`, `rebalance`, `confirm`, `cancel`. |
| `split-expenses.service.ts` | **Trung tâm nghiệp vụ chia tiền**: kiểm tra quyền chủ phiên & tình bạn, chia tiền đều/tùy chỉnh, xử lý phản hồi & đồng thuận 100%, điều chỉnh phân bổ, chốt phiên tự động sinh khoản nợ sang `Loans`, và gửi thông báo an toàn. |
| `repositories/expense-split.repository.ts` | Truy vấn bảng `expense_splits`: tìm theo ID / transactionId, lọc theo vai trò (`owner`/`participant`/`all`), và tính thống kê tổng quan (`getSummary`). |
| `repositories/split-participant.repository.ts` | Lưu và cập nhật danh sách từng người tham gia (`split_participants`). |
| `entities/expense-split.entity.ts` | Định nghĩa bảng `expense_splits` (liên kết 1-1 với `Transaction`, thuộc `Wallet`, tổng tiền, kiểu chia, trạng thái). |
| `entities/split-participant.entity.ts` | Định nghĩa bảng `split_participants` (người tham gia, số tiền được chia, số tiền đề xuất lại, trạng thái phản hồi, liên kết `loanId`, cờ `isSettled`). |
| `mapper/split-expense.mapper.ts` | Chuyển đổi entity DB thành dữ liệu JSON sạch trả về cho App. |
| `dto/request/*.ts` (`create-split.dto.ts`, `rebalance-split.dto.ts`, `respond-split.dto.ts`, `split-participant-item.dto.ts`, `split-query.dto.ts`) | Quy tắc kiểm tra dữ liệu đầu vào cho từng API tạo, phản hồi, điều chỉnh và lọc danh sách. |
| `dto/response/*.ts` (`split-response.dto.ts`, `split-participant-response.dto.ts`, `my-splits-summary-response.dto.ts`) | Định nghĩa khuôn dạng dữ liệu JSON trả ra cho client & Swagger. |
| `enums/*.ts` (`split-status.enum.ts`, `participant-status.enum.ts`, `split-type.enum.ts`) | Khai báo các giá trị trạng thái và kiểu chia chuẩn. |
| `split-expenses.constant.ts` & `exceptions/split-expense.exception.ts` | Mã lỗi và các lớp ngoại lệ nghiệp vụ (ví dụ chưa đủ đồng thuận, không phải bạn bè, đã có phiên chia…). |

#### B. Các Module Backend khác liên kết trực tiếp
| Module | Vai trò khi phối hợp với Chia tiền nhóm |
| :--- | :--- |
| `TransactionsModule` (`TransactionRepository`) | Cung cấp thông tin giao dịch chi tiêu gốc để kiểm tra chủ sở hữu, loại `EXPENSE` và số tiền cần chia. |
| `FriendsModule` (`FriendsService`) | Xác minh những người được mời chia tiền có thực sự là bạn bè với chủ phiên hay không. |
| `LoansModule` (`Loan` entity) | Nhận các bản ghi khoản nợ phải thu (`LoanType.LENT`) được tự động tạo ra khi chủ phiên bấm **Chốt phiên**. |
| `NotificationsModule` (`NotificationsService`) | Gửi thông báo kịp thời mỗi khi có lời mời chia tiền, phản hồi từ bạn bè, điều chỉnh lại tiền, chốt phiên hoặc hủy phiên. |
