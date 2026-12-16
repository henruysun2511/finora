# Ảnh chụp màn hình FINORA

Ảnh chụp trực tiếp ứng dụng ngày 16/12/2026. `overview.png` ghép từ các ảnh chụp thật. Xem toàn bộ tại [gallery.html](gallery.html).

- Mobile: Flutter Web release, viewport 430 × 932, ảnh 860 × 1864 px.
- Admin: viewport 1600 × 1000, ảnh 2400 × 1500 px.
- Danh sách 7 linh vật: viewport 1200 × 1000, ảnh 2400 × 2000 px.
- Dữ liệu: tài khoản admin và hội thoại với Lan Anh. Lịch sử giao dịch và biểu đồ AI dùng tháng 11/2026; báo cáo mặc định tháng 12/2026 hiện chưa có giao dịch.
- `chat-detail.png`: minh họa Lan Anh trả lời ảnh bài giao dịch “Trà sữa Phúc Long Vincom”, kèm phản hồi của admin. Hai tin nhắn demo đã được gửi theo xác nhận của người dùng. Ảnh đồ uống lấy từ URL mẫu có sẵn trong prototype; chỉ cập nhật ảnh đính kèm, giữ nguyên số tiền và số dư tài khoản.
- `split-confirm.png`: trạng thái chờ tất cả thành viên đồng ý, đúng dữ liệu hiện có. Không chốt phiên để tạo khoản nợ mới.
- Các thẻ AI là bản nháp chờ xác nhận; chưa ghi sổ giao dịch.
- `receipt-capture.png`: màn hình xem trước ảnh hóa đơn mẫu được chọn từ thư viện; ảnh đầu vào có sẵn trong `finora_ai`.
- Đã chụp giao diện nhập giọng nói; chưa kiểm thử phiên âm âm thanh thực tế hoặc tải mô hình Whisper `small`.

Các dịch vụ đang chạy:

| Dịch vụ | Địa chỉ |
| --- | --- |
| Mobile Web release | http://127.0.0.1:8080 |
| Backend / Swagger | http://localhost:3005/docs |
| AI / Swagger | http://127.0.0.1:8000/docs |
| Admin | http://localhost:3001 |

Backend dùng Redis riêng tại cổng 6380 (`finora-capture-redis`). Cấu hình chỉ áp dụng cho tiến trình chạy, không thay file `.env`. Python AI trên Windows cần nạp `torch` trước `paddleocr` để tránh xung đột DLL. Phiên chạy đã kiểm tra dùng `finora_ai/.venv` với PaddleOCR 2.10.0, PaddlePaddle 2.6.2, NumPy 1.26.4 và protobuf 3.20.2. OCR hóa đơn mẫu trả HTTP 200, tổng tiền 537.000 VND, confidence 0,9477.

| Tệp trong README chính | Nội dung |
| --- | --- |
| [overview.png](overview.png) | FINORA — Tổng quan ứng dụng |
| [login.png](login.png) | Đăng nhập |
| [onboarding-wallet.png](onboarding-wallet.png) | Thiết lập ví ban đầu |
| [onboarding-mascot.png](onboarding-mascot.png) | Onboarding Mascot |
| [wallets.png](wallets.png) | Danh sách ví |
| [wallet-detail.png](wallet-detail.png) | Chi tiết ví |
| [shared-wallet.png](shared-wallet.png) | Ví chung |
| [transactions.png](transactions.png) | Lịch sử giao dịch |
| [create-transaction.png](create-transaction.png) | Tạo giao dịch |
| [transaction-detail.png](transaction-detail.png) | Chi tiết giao dịch |
| [transfer.png](transfer.png) | Chuyển tiền |
| [transfer-history.png](transfer-history.png) | Lịch sử chuyển tiền |
| [exchange-rates.png](exchange-rates.png) | Tỷ giá ngoại tệ |
| [recurring-transactions.png](recurring-transactions.png) | Danh sách giao dịch định kỳ |
| [recurring-form.png](recurring-form.png) | Thiết lập giao dịch định kỳ |
| [budgets.png](budgets.png) | Danh sách ngân sách |
| [budget-detail.png](budget-detail.png) | Tiến độ và chi tiết ngân sách |
| [budget-form.png](budget-form.png) | Tạo ngân sách |
| [loans.png](loans.png) | Sổ nợ |
| [loan-form.png](loan-form.png) | Tạo khoản vay |
| [loan-detail.png](loan-detail.png) | Chi tiết khoản vay và thanh toán |
| [split-create.png](split-create.png) | Tạo phiên chia tiền |
| [split-detail.png](split-detail.png) | Chi tiết và phản hồi chia tiền |
| [split-confirm.png](split-confirm.png) | Chốt phiên chia tiền |
| [mascot-lineup.png](mascot-lineup.png) | Bảy cấp linh vật mặc định |
| [mascot-evolution.png](mascot-evolution.png) | Tiến hóa linh vật |
| [mascot-settings.png](mascot-settings.png) | Cấu hình AI Mascot |
| [ai-text.png](ai-text.png) | Nhập giao dịch bằng văn bản |
| [ai-pending-action.png](ai-pending-action.png) | Xem và xác nhận bản nháp giao dịch |
| [ai-voice.png](ai-voice.png) | Nhập giao dịch bằng giọng nói |
| [receipt-capture.png](receipt-capture.png) | Chụp hoặc chọn ảnh hóa đơn |
| [ai-ocr.png](ai-ocr.png) | Kết quả trích xuất hóa đơn |
| [ai-query.png](ai-query.png) | Truy vấn chi tiêu |
| [ai-chart.png](ai-chart.png) | Biểu đồ trong hội thoại AI |
| [dashboard.png](dashboard.png) | Dashboard tài chính |
| [feed.png](feed.png) | Bảng tin |
| [friends.png](friends.png) | Bạn bè |
| [messages.png](messages.png) | Hội thoại |
| [chat-detail.png](chat-detail.png) | Trả lời ảnh trong hội thoại |
| [notifications.png](notifications.png) | Thông báo |
| [admin-dashboard.png](admin-dashboard.png) | Admin Dashboard |
| [admin-users.png](admin-users.png) | Quản lý người dùng |
| [admin-categories.png](admin-categories.png) | Quản lý danh mục |
| [admin-mascots.png](admin-mascots.png) | Quản lý Mascot |
| [admin-audit-logs.png](admin-audit-logs.png) | Audit Logs |

Khởi động lại AI trong PowerShell từ `finora_ai` bằng môi trường đã kiểm tra:

```powershell
$env:PRELOAD_LOCAL_STT = 'false'
$env:PRELOAD_PADDLE_OCR = 'true'
$env:PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION = 'python'
.\.venv\Scripts\python.exe -u -c "import torch; import uvicorn; uvicorn.run('app.main:app', host='127.0.0.1', port=8000)"
```
