# TỔNG HỢP DANH SÁCH CHỨC NĂNG HỆ THỐNG FINORA
> **Dự án**: FINORA – Nền tảng Quản lý Tài chính Cá nhân Thông minh kết hợp AI, Gamification & Mạng xã hội  
> **Cập nhật lần cuối**: 26/11/2026  
> **Nền tảng phát triển**: Flutter Mobile (`finora_mb`), NestJS Backend (`finora_be`), React Vite Web (`finora_fe`)

---

## MỤC LỤC
1. [Phân hệ 1: Quản lý Xác thực, Người dùng & Phân quyền (Auth & RBAC)](#1-quan-ly-xac-thuc-nguoi-dung--phan-quyen-auth--rbac)
2. [Phân hệ 2: Quản lý Ví & Tài khoản nguồn tiền (Wallets & Accounts)](#2-quan-ly-vi--tai-khoan-nguon-tien-wallets--accounts)
3. [Phân hệ 3: Quản lý Giao dịch & Quét hóa đơn OCR (Transactions & OCR)](#3-quan-ly-giao-dich--quet-hoa-don-ocr-transactions--ocr)
4. [Phân hệ 4: Quản lý Danh mục Thu - Chi (Categories)](#4-quan-ly-danh-muc-thu---chi-categories)
5. [Phân hệ 5: Quản lý Ngân sách (Budgets)](#5-quan-ly-ngan-sach-budgets)
6. [Phân hệ 6: Quản lý Vay nợ & Trả góp (Loans & Debts)](#6-quan-ly-vay-no--tra-gop-loans--debts)
7. [Phân hệ 7: Giao dịch định kỳ tự động (Recurring Transactions)](#7-giao-dich-dinh-ky-tu-dong-recurring-transactions)
8. [Phân hệ 8: Chia sẻ chi phí nhóm (Split Expenses)](#8-chia-se-chi-phi-nhom-split-expenses)
9. [Phân hệ 9: Báo cáo & Phân tích chuyên sâu (Dashboard & Analytics)](#9-bao-cao--phan-tich-chuyen-sau-dashboard--analytics)
10. [Phân hệ 10: Trợ lý Tài chính AI & Giọng nói (AI Chatbot, STT & OCR)](#10-tro-ly-tai-chinh-ai--giong-noi-ai-chatbot-stt--ocr)
11. [Phân hệ 11: Hệ thống Linh vật & Gamification (Mascots - 5 Tiers)](#11-he-thong-linh-vat--gamification-mascots---5-tiers)
12. [Phân hệ 12: Mạng xã hội Tài chính & Bạn bè (Social Feed, Friends & Messaging)](#12-mang-xa-hoi-tai-chinh--ban-be-social-feed-friends--messaging)
13. [Phân hệ 13: Hệ thống Thông báo (Notifications)](#13-he-thong-thong-bao-notifications)
14. [Phân hệ 14: Cài đặt, Bảo mật & Công cụ hệ thống (Settings, Security & System)](#14-cai-dat-bao-mat--cong-cu-he-thong-settings-security--system)
15. [Bảng Phân Công Nhiệm Vụ Thành Viên](#15-bang-phan-cong-nhiem-vu-thanh-vien)

---

## CHI TIẾT 14 PHÂN HỆ CHỨC NĂNG

### 1. Quản lý Xác thực, Người dùng & Phân quyền (Auth & RBAC)
* **Đăng ký tài khoản**: Đăng ký bằng Email/Password có xác thực mã OTP.
* **Đăng nhập**: Hỗ trợ đăng nhập truyền thống, JWT Access Token & Refresh Token bảo mật.
* **Quên & Đặt lại mật khẩu**: Quy trình gửi mã OTP qua email để khôi phục mật khẩu.
* **Luồng Onboarding (5 bước)**: Thiết lập hồ sơ ban đầu, tạo ví mặc định, chọn linh vật đồng hành, cấu hình ngân sách khởi điểm.
* **Quản lý Hồ sơ cá nhân**: Cập nhật ảnh đại diện (Avatar), Họ tên, Số điện thoại, Tiểu sử.
* **Phân quyền hệ thống (RBAC)**: Quản lý vai trò (User, Premium, Admin) và quyền hạn (Permissions) truy cập tài nguyên.

### 2. Quản lý Ví & Tài khoản nguồn tiền (Wallets & Accounts)
* **Quản lý Ví cá nhân**: Tạo, chỉnh sửa, lưu trữ, xóa ví (Ví tiền mặt, Ví tiết kiệm, Ví chi tiêu...).
* **Ví chia sẻ (Shared Wallet)**: Tạo ví dùng chung gia đình/nhóm, mời thành viên qua mã hoặc email, phân quyền xem/chi tiêu trong ví.
* **Quản lý Tài khoản nguồn tiền (Accounts)**:
  * Phân loại: Tiền mặt, Tài khoản ngân hàng, Thẻ tín dụng, Ví điện tử (MoMo, ZaloPay), Đầu tư.
  * Tùy biến mã màu đại diện (`displayColor`), biểu tượng ngân hàng.
  * Theo dõi số dư khả dụng, hạn mức tín dụng.
* **Chuyển tiền nội bộ (Transfers)**: Chuyển đổi qua lại giữa các tài khoản/ví, ghi nhận phí giao dịch chuyển khoản.

### 3. Quản lý Giao dịch & Quét hóa đơn OCR (Transactions & OCR)
* **Ghi chép giao dịch nhanh**: Nhập số tiền qua bàn phím tài chính thông minh, gắn danh mục, tài khoản nguồn tiền, ngày giờ, ảnh hóa đơn, vị trí địa lý.
* **Phân loại giao dịch**: Thu nhập (Income), Chi phí (Expense), Chuyển khoản (Transfer).
* **Quét hóa đơn thông minh (PaddleOCR + Gemini Flash)**:
  * Chụp ảnh hoặc tải hóa đơn từ thư viện (Khung ngắm hình vuông 1:1 phong cách Locket).
  * **PaddleOCR**: Nhận dạng hộp chữ (DBNet) và bóc tách ký tự tiếng Việt (SVTR/CRNN).
  * **Gemini Flash**: Suy luận ngữ cảnh, chuẩn hóa cấu trúc JSON (Tên cửa hàng, tổng tiền thực tế, ngày giờ, danh sách món hàng).
  * Tự động khớp vào danh mục chi tiêu phù hợp của người dùng.
* **Tìm kiếm & Bộ lọc nâng cao**: Lọc giao dịch theo khoảng ngày, danh mục, loại thu/chi, ví nguồn tiền, từ khóa ghi chú.
* **Xem chi tiết & Lịch sử chỉnh sửa**: Theo dõi chi tiết từng khoản thu chi và xuất file giao dịch.

### 4. Quản lý Danh mục Thu - Chi (Categories)
* **Danh mục hệ thống & Tùy biến**: Danh mục mặc định tối ưu theo hành vi chi tiêu người Việt kết hợp cho phép người dùng tự tạo danh mục riêng.
* **Phân cấp Cha - Con (Parent - Subcategories)**: Hỗ trợ cấu trúc cây 2 cấp (ví dụ: Ăn uống -> Ăn trưa, Cà phê).
* **Tùy biến nhận diện**: Chọn icon, mã màu thương hiệu đại diện cho từng danh mục.
* **Gợi ý danh mục thông minh**: Tự động đoán danh mục dựa trên từ khóa ghi chú hoặc hóa đơn quét được.

### 5. Quản lý Ngân sách (Budgets)
* **Thiết lập ngân sách linh hoạt**: Theo kỳ hạn (Tuần, Tháng, Quý, Năm, hoặc Khoảng thời gian tùy chỉnh).
* **Phạm vi ngân sách**: Ngân sách tổng chi tiêu hoặc ngân sách riêng cho từng danh mục (Ăn uống, Mua sắm...).
* **Theo dõi tiến độ thời gian thực**: Thanh đo trực quan tỷ lệ đã chi tiêu (`% spent`), số tiền còn lại được tiêu mỗi ngày.
* **Cảnh báo vượt hạn mức**: Bật thông báo đẩy khi chi tiêu đạt ngưỡng 80%, 90% và 100% ngân sách.
* **Tính năng Rollover (Chuyển tiếp số dư)**: Tự động cộng dồn số tiền chưa tiêu hết của kỳ trước sang kỳ tiếp theo.

### 6. Quản lý Vay nợ & Trả góp (Loans & Debts)
* **Sổ nợ hai chiều**:
  * Cho vay (Tôi cho vay / Người khác nợ tôi).
  * Đi vay (Tôi đi vay / Nợ người khác).
* **Quản lý khoản vay trả góp**: Thiết lập số kỳ hạn, ngày thanh toán định kỳ hàng tháng, lãi suất (%/năm hoặc %/tháng).
* **Ghi nhận tiến độ trả nợ**: Trả nợ từng phần hoặc thanh toán dứt điểm, tự động cập nhật số dư ví nguồn tiền.
* **Nhắc nợ thông minh**: Tạo nhắc nhở khi đến ngày hẹn thu nợ / trả nợ.

### 7. Giao dịch định kỳ tự động (Recurring Transactions)
* **Thiết lập chu kỳ định kỳ**: Hàng ngày, Hàng tuần, Hàng tháng, Hàng năm (ví dụ: Trả tiền nhà, Trả tiền net, Nhận lương).
* **Tự động tạo giao dịch (Auto-post)**: Hệ thống ngầm tự động ghi sổ thu/chi khi đến hạn hoặc gửi thông báo hỏi xác nhận từ người dùng.
* **Quản lý trạng thái**: Bật/Tắt tạm dừng chu kỳ, xem lịch sử các lần đã kích hoạt.

### 8. Chia sẻ chi phí nhóm (Split Expenses)
* **Tạo nhóm chi tiêu**: Phục vụ du lịch, ăn uống cùng bạn bè, sinh hoạt nhóm bạn trọ.
* **Cơ chế chia tiền đa dạng**:
  * Chia đều (Equal split).
  * Chia theo số tiền cố định (Exact amount).
  * Chia theo tỷ lệ phần trăm (Percentage).
  * Chia theo số phần (Shares).
* **Thuật toán tối ưu hóa công nợ (Debt Simplification)**: Tự động tính toán để giảm thiểu số lượt chuyển khoản giữa các thành viên.
* **Quyết toán (Settlement)**: Tạo lệnh quyết toán, hỗ trợ tạo mã VietQR chuyển khoản trực tiếp qua ngân hàng.

### 9. Báo cáo & Phân tích chuyên sâu (Dashboard & Analytics)
* **Tổng quan dòng tiền (Cash Flow)**: Tổng thu nhập, Tổng chi tiêu, Tiết kiệm ròng theo tháng/năm.
* **Biểu đồ trực quan hóa**:
  * Biểu đồ tròn cơ cấu chi tiêu theo danh mục.
  * Biểu đồ cột so sánh thu - chi giữa các tuần/tháng.
  * Biểu đồ xu hướng số dư tài sản ròng (Net Worth Trend).
* **Phân tích sức khỏe tài chính**: Đánh giá theo quy tắc ngân sách 50/30/20 hoặc 6 chiếc lọ.
* **Xuất báo cáo dữ liệu**: Hỗ trợ xuất dữ liệu ra file Excel (.xlsx), PDF phục vụ lưu trữ cá nhân.

### 10. Trợ lý Tài chính AI & Giọng nói (AI Chatbot, STT & OCR)
* **Trợ lý linh vật Nora (AI Chatbot)**:
  * Hỏi đáp tài chính tự nhiên ("Hôm nay tôi đã tiêu hết bao nhiêu tiền?", "Tháng này tôi còn bao nhiêu ngân sách cho ăn uống?").
  * Tự động trích xuất ý định (Intent Recognition) để tạo giao dịch qua chat văn bản.
* **Nhận diện giọng nói tiếng Việt (PhoWhisper STT)**:
  * Nhấn giữ micro để nói: *"Sáng nay ăn phở Thìn 55 nghìn bằng tiền mặt"*.
  * AI tự động chuyển hóa thành giao dịch hoàn chỉnh gồm: Số tiền 55.000đ, Danh mục Ăn uống, Ví Tiền mặt, Ghi chú Phở Thìn.
* **Lời khuyên tài chính cá nhân hóa**: Đưa ra nhận xét thói quen chi tiêu bất thường và khuyến nghị cắt giảm chi phí lãng phí.

### 11. Hệ thống Linh vật & Gamification (Mascots - 5 Tiers)
* **5 Cấp bậc tiến hóa Linh vật**:
  * Tier 1: **Nora Bé Bỏng (Baby Nora)** – Khởi đầu hành trình.
  * Tier 2: **Nora Tích Lũy (Saver Nora)** – Bắt đầu ghi chép đều đặn.
  * Tier 3: **Nora Cân Đối (Balanced Nora)** – Kiểm soát tốt ngân sách.
  * Tier 4: **Nora Tự Chủ (Wealthy Nora)** – Tối ưu hóa dòng tiền và đầu tư.
  * Tier 5: **Nora Tự Do (Free Nora)** – Đạt mốc tự do tài chính.
* **Hệ thống Điểm kinh nghiệm & Nhiệm vụ**: Làm nhiệm vụ hàng ngày (ghi chép giao dịch, không bội chi ngân sách) để tích lũy EXP và thăng cấp linh vật.
* **Trạng thái cảm xúc động**: Linh vật thay đổi biểu cảm (vui mừng khi tiết kiệm đạt chuẩn, buồn bã hoặc nhắc nhở khi chi tiêu vượt ngân sách).

### 12. Mạng xã hội Tài chính & Bạn bè (Social Feed, Friends & Messaging)
* **Mạng xã hội tài chính (Social Feed)**:
  * Đăng bài chia sẻ thành tích tài chính, kinh nghiệm săn sale, cột mốc tiết kiệm.
  * Tùy chọn bảo mật: Ẩn số tiền cụ thể, chỉ hiển thị phần trăm hoặc loại giao dịch đạt được.
  * Tương tác cộng đồng: Thả tim/biểu cảm (Reactions), bình luận (Comments).
* **Quản lý Bạn bè**: Tìm kiếm người dùng, gửi lời mời kết bạn, quản lý danh sách bạn thân.
* **Nhắn tin trực tiếp P2P (Peer-to-Peer Messaging)**:
  * Trò chuyện 1-1 giữa bạn bè.
  * Đính kèm yêu cầu trả tiền / hóa đơn chia nhóm trực tiếp vào khung chat.

### 13. Hệ thống Thông báo (Notifications)
* **Push Notification (FCM)**: Thông báo tức thời trên thiết bị di động.
* **Phân loại thông báo**:
  * Cảnh báo ngân sách chạm trần (80%, 100%).
  * Nhắc nhở ghi chép giao dịch định kỳ hàng ngày (8:00 tối).
  * Nhắc nợ vay đến hạn trả / đòi.
  * Thông báo giao dịch định kỳ đã tự động kích hoạt.
  * Thông báo tương tác mạng xã hội (kết bạn, thả tim, bình luận).

### 14. Cài đặt, Bảo mật & Công cụ hệ thống (Settings, Security & System)
* **Bảo mật ứng dụng**:
  * Mã khóa PIN 4-6 số bảo vệ ứng dụng khi mở màn hình.
  * Hỗ trợ sinh trắc học (Vân tay / FaceID).
  * Tùy chọn tự động ẩn số dư tài khoản trên màn hình chính (`default_amount_hidden`).
* **Tùy biến giao diện**: Hỗ trợ Light Mode (Giao diện sáng) và Dark Mode (Giao diện tối).
* **Tỷ giá hối đoái & Tiền tệ (Exchange Rates)**: Hỗ trợ chuyển đổi đa tiền tệ (VND, USD, EUR, JPY...), cập nhật tỷ giá trực tuyến.
* **Tùy biến Quick Actions**: Người dùng tự chọn các phím tắt tính năng nhanh hiển thị ở Trang chủ.
* **Audit Logs (Nhật ký kiểm toán)**: Lưu vết toàn bộ lịch sử truy cập và thay đổi tài chính quan trọng của hệ thống.

---

## 15. BẢNG PHÂN CÔNG NHIỆM VỤ THÀNH VIÊN

| STT | Thành viên | Vai trò phụ trách chính | Phân hệ & Tính năng chịu trách nhiệm |
| :---: | :--- | :--- | :--- |
| **1** | **Huy** (Leader) | System Architecture & AI Core | • Kiến trúc tổng thể hệ thống (Backend & Mobile Architecture)<br>• Phân hệ 10: Tích hợp Trợ lý AI Nora, Mô hình PhoWhisper (Voice STT) & VietOCR (Receipt Scanning)<br>• Phân hệ 1: Xác thực JWT, RBAC & Luồng Onboarding |
| **2** | **Bảo** | Backend Core & Data Engine | • Phân hệ 2: Quản lý Ví (Wallets) & Tài khoản nguồn tiền (Accounts), Chuyển khoản (Transfers)<br>• Phân hệ 3: Nghiệp vụ Giao dịch (Transactions CRUD, Filters, Search)<br>• Phân hệ 4: Quản lý Danh mục (Categories) |
| **3** | **Tuấn Anh**| Mobile App Lead (Flutter) | • Xây dựng Khung ứng dụng Flutter, Design System, Theme (Light/Dark)<br>• Phân hệ 5: Quản lý Ngân sách (Budgets & Rollover)<br>• Phân hệ 9: Dashboard, Biểu đồ thống kê dòng tiền & Phân tích tài sản |
| **4** | **Phương** | Mobile & Social Engineer | • Phân hệ 8: Chia sẻ chi phí nhóm (Split Expenses) & Thuật toán giản lược công nợ<br>• Phân hệ 12: Mạng xã hội Tài chính (Social Feed, Friends & P2P Messaging) |
| **5** | **Bình** | Business Logic & Automation | • Phân hệ 6: Quản lý Vay nợ & Trả góp (Loans & Debts)<br>• Phân hệ 7: Giao dịch định kỳ tự động (Recurring Transactions & Scheduler)<br>• Phân hệ 13: Hệ thống Thông báo (Notifications FCM) |
| **6** | **My** | UI/UX & Gamification Specialist | • Phân hệ 11: Hệ thống Linh vật Gamification (Mascots 5 Tiers & EXP Quest)<br>• Phân hệ 14: Cài đặt hệ thống, Mã khóa PIN/Biometrics, Tùy biến Quick Actions & Tỷ giá hối đoái |

---
*Tài liệu được lưu trữ trực tiếp tại: [DANH_SACH_CHUC_NANG_HE_THONG_FINORA.md](file:///f:/Project/FINORA/business%20logic/DANH_SACH_CHUC_NANG_HE_THONG_FINORA.md)*
