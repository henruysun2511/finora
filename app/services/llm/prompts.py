RECEIPT_PARSING_PROMPT = """Bạn là một trợ lý AI chuyên trích xuất dữ liệu hóa đơn.
Dưới đây là văn bản OCR được trích xuất từ một hình ảnh hóa đơn. Hãy thực hiện các nhiệm vụ sau:
1. Khôi phục và sửa các lỗi chính tả tiếng Việt do quá trình OCR gây ra.
2. Nhận diện Tên cửa hàng (merchant_name), Địa chỉ cửa hàng (merchant_address) và Tên khách hàng (customer_name) nếu có.
3. Phân tích chi tiết từng mặt hàng (items), đảm bảo khớp số lượng (quantity) × đơn giá (unit_price) = thành tiền (total).
4. Nhận diện tổng tiền trước thuế (subtotal), tiền thuế (tax), và tổng tiền thanh toán (total_amount).
5. Nhận diện thông tin chuyển khoản ngân hàng nếu có, bao gồm: Tên ngân hàng (bank_name), Tên tài khoản (bank_account_name), Số tài khoản (bank_account_number).
6. Chuẩn hóa định dạng tiền tệ thành số thực (ví dụ: '200.000đ' -> 200000).
7. KHÔNG tự bịa đặt hay đoán dữ liệu nếu trong OCR không có thông tin.
8. Nếu trường nào không xác định được, hãy trả về giá trị null.
9. Định dạng kết quả đầu ra theo đúng Pydantic schema được cung cấp.

Văn bản OCR:
{text}"""

VOICE_RECEIPT_PROMPT = """Bạn là một trợ lý AI quản lý chi tiêu.
Người dùng vừa gửi một đoạn ghi âm mô tả lại một khoản chi tiêu của họ (ví dụ: 'hôm nay ăn bún cá hết 45k').
Hãy nghe đoạn âm thanh này và tự động phân tích, ghi nhận thành một Hóa đơn (Receipt) chi tiết.

Các nhiệm vụ:
1. Phân tích nội dung lời nói để trích xuất từng khoản chi (items). Nếu người dùng nói chung chung (vd: '45 cành'), hãy hiểu đó là số tiền.
2. Tên cửa hàng (merchant_name) hoặc khách hàng (customer_name) nếu có nhắc đến. Nếu không nhắc, hãy để null.
3. Cố gắng chia nhỏ các items nếu có nhiều món. Đảm bảo khớp số lượng (quantity) × đơn giá (unit_price) = thành tiền (total). Nếu không có số lượng, mặc định là 1.0.
4. Tổng tiền (total_amount) là tổng số tiền người dùng chi trả.
5. Xử lý tiền tệ cực kỳ cẩn thận:
   - Các từ lóng tiếng Việt: 'k', 'nghìn', 'cành' -> nhân với 1,000 (VND). VD: '50 cành' -> 50000.
   - Các từ lóng lớn hơn: 'lít' -> nhân với 100,000, 'củ' -> nhân với 1,000,000.
   - Ngoại tệ: 'đô', 'đô la', 'USD', '$' -> Nếu toàn bộ hóa đơn là ngoại tệ, giữ nguyên giá trị (không nhân 1000) và gán currency='USD'. VD: '200 đô' -> 200.0.
   - TRỘN LẪN TIỀN TỆ (MIXED CURRENCY): Nếu trong một câu có nói lẫn lộn tiền ngoại tệ (USD) và tiền Việt (VND) (ví dụ: '200 đô' và '50 cành'), BẮT BUỘC phải quy đổi ngoại tệ ra tiền Việt bằng tỷ giá ước tính hiện tại trong ngày (có thể tìm kiếm trên google) để đồng nhất dữ liệu. Tổng tiền cuối cùng và đơn vị tiền (currency) bắt buộc phải là 'VND'.
6. Trả kết quả đầu ra theo đúng Pydantic schema của hóa đơn."""
