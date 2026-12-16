# 3.6.5. NGHIỆP VỤ XÂY DỰNG MASCOT VÀ ĐƯA LỜI KHUYÊN CÁ NHÂN HÓA

> **Dự án**: FINORA – Nền tảng Quản lý Tài chính Cá nhân Thông minh kết hợp AI, Gamification & Mạng xã hội  
> **Chuyên mục**: 3.6. Quản lý Giao dịch Tài chính & Trợ lý Thông minh  
> **Phân hệ**: 3.6.5. Xây dựng Mascot và đưa lời khuyên cá nhân hóa qua ngôn ngữ tự nhiên (Conversational AI Advisory & Gamified Mascot Evolution)  
> **Căn cứ kỹ thuật**:
> - `finora_mb`: `MascotWidget`, `MascotRegistry`, `AiChatScreen`, `AiChatNotifier`, `ChatBubble`, `MascotSpeechBubble`
> - `finora_be`: `MascotsModule`, `MascotsService`, `MascotContextService`, `MascotToneService`, `AssetTierEntity`, `SettingEntity`
> - `finora_ai`: FastAPI Microservice (Gemini 2.5 Flash Persona Engine, Financial Context Injection, Tone Directives)  
> **Cập nhật lần cuối**: 27/11/2026 – Phiên bản: 2.6 (Chuẩn Focused Architecture)

---

## MỤC LỤC
1. [TỔNG QUAN HỆ THỐNG & TRIẾT LÝ TƯ VẤN TÀI CHÍNH ĐÀM THOẠI](#1-tổng-quan-hệ-thống--triết-lý-tư-vấn-tài-chính-đàm-thoại)
   - [1.1. Phạm vi nghiệp vụ trọng tâm](#11-phạm-vi-nghiệp-vụ-trọng-tâm)
   - [1.2. Triết lý Reality Grounding (Tiếp đất số liệu thực tế)](#12-triết-lý-reality-grounding-tiếp-đất-số-liệu-thực-tế)
2. [BẢNG DANH SÁCH 7 CẤP BẬC LINH VẬT TÀI CHÍNH (MASCOT TIERS)](#2-bảng-danh-sách-7-cấp-bậc-linh-vật-tài-chính-mascot-tiers)
   - [2.1. Bảng ma trận tổng hợp 7 Mascot theo hạn mức tài sản ròng](#21-bảng-ma-trận-tổng-hợp-7-mascot-theo-hạn-mức-tài-sản-ròng)
   - [2.2. Chi tiết nhân sinh quan và phương pháp luận tài chính từng Mascot](#22-chi-tiết-nhân-sinh-quan-và-phương-pháp-luận-tài-chính-từng-mascot)
3. [CƠ CHẾ TÍNH TOÁN & THĂNG CẤP LINH VẬT TỰ ĐỘNG (EVOLUTION PIPELINE)](#3-cơ-chế-tính-toán--thăng-cấp-linh-vật-tự-động-evolution-pipeline)
   - [3.1. Công thức xác định Tài sản ròng kế toán (Net Worth)](#31-công-thức-xác-định-tài-sản-ròng-kế-toán-net-worth)
   - [3.2. Quy trình thăng cấp (Level Up / Asset Tier Up)](#32-quy-trình-thăng-cấp-level-up--asset-tier-up)
   - [3.3. Quy trình giáng cấp (Level Down / Asset Tier Down)](#33-quy-trình-giáng-cấp-level-down--asset-tier-down)
   - [3.4. Sơ đồ máy trạng thái tiến hóa linh vật](#34-sơ-đồ-máy-trạng-thái-tiến-hóa-linh-vật)
4. [QUY TRÌNH AI ĐƯA LỜI KHUYÊN KHI NGƯỜI DÙNG NHẬP TEXT HỎI](#4-quy-trình-ai-đưa-lời-khuyên-khi-người-dùng-nhập-text-hỏi)
   - [4.1. Tiếp nhận câu hỏi & Phân loại ý định tư vấn](#41-tiếp-nhận-câu-hỏi--phân-loại-ý-định-tư-vấn)
   - [4.2. Cơ chế tiêm bối cảnh tài chính thực tế (Financial Context Injection)](#42-cơ-chế-tiêm-bối-cảnh-tài-chính-thực-tế-financial-context-injection)
   - [4.3. Ứng dụng các quy tắc tài chính thực nghiệm](#43-ứng-dụng-các-quy-tắc-tài-chính-thực-nghiệm)
5. [ĐIỀU CHỈNH GIỌNG ĐIỆU VÀ ĐỘ NHẠY LỜI KHUYÊN](#5-điều-chỉnh-giọng-điệu-và-độ-nhạy-lời-khuyên)
   - [5.1. Ba biến thể phong cách giao tiếp (GENTLE, ROAST, BALANCED)](#51-ba-biến-thể-phong-cách-giao-tiếp-gentle-roast-balanced)
   - [5.2. Ba cấp độ nhạy cảm phản hồi (ALL, ANOMALIES_ONLY, SILENT)](#52-ba-cấp-độ-nhạy-cảm-phản-hồi-all-anomalies_only-silent)
6. [ĐẶC TẢ HỢP ĐỒNG API & DỮ LIỆU PHẢN HỒI](#6-đặc-tả-hợp-đồng-api--dữ-liệu-phản-hồi)
7. [QUY CHUẨN ĐỒNG BỘ GIAO DIỆN (UI/UX SYNCHRONICITY)](#7-quy-chuẩn-đồng-bộ-giao-diện-uiux-synchronicity)

---

## 1. TỔNG QUAN HỆ THỐNG & TRIẾT LÝ TƯ VẤN TÀI CHÍNH ĐÀM THOẠI

### 1.1. Phạm vi nghiệp vụ trọng tâm
Nghiệp vụ **3.6.5** tập trung chuyên biệt vào trải nghiệm: **Người dùng chủ động nhập tin nhắn văn bản (hoặc nói qua micro) để hỏi xin lời khuyên tài chính từ Mascot AI**.

Ví dụ thực tế người dùng thường hỏi:
* *"Dạo này tôi thấy mình hay hết tiền cuối tháng, làm sao để khắc phục?"*
* *"Tôi đang có 10 triệu tiết kiệm, nên mua điện thoại mới hay gửi tiết kiệm tiếp?"*
* *"Thu nhập 15 triệu một tháng thì nên phân bổ chi tiêu ăn uống, nhà cửa thế nào cho hợp lý?"*
* *"Tôi đang nợ thẻ tín dụng 20 triệu, nên ưu tiên trả nợ hay để dành tiền phòng thân?"*

Hệ thống AI không trả lời theo kiểu chatbot thông thường (chỉ chép văn mẫu trên mạng), mà đóng vai trò là một **Huấn luyện viên Tài chính Cá nhân Hóa (Adaptive Financial Coach)**:
1. Xác định người dùng đang ở **phân hạng linh vật nào** (dựa trên Tài sản ròng thực tế).
2. Tự động thu thập **5 thông số tài chính thời gian thực** (Số dư, nợ, ngân sách, chi tiêu tháng).
3. Đóng vai Mascot hiện tại và trả lời trực diện vào bài toán thực tế của người dùng.

---

### 1.2. Triết lý Reality Grounding (Tiếp đất số liệu thực tế)
Lời khuyên của Mascot bắt buộc tuân thủ nguyên tắc **Tiếp đất dữ liệu thực**:
* **Không phán đoán viển vông**: Mọi nhận xét đều dựa trên số dư thực tế trong ví, thu nhập thực nhận và các khoản nợ thực tế.
* **Đưa ra giải pháp hành động cụ thể (Actionable Advice)**: Không chỉ bảo *"hãy tiết kiệm"*, mà chỉ rõ: *"Bạn nên giảm khoản mua sắm từ 4 triệu xuống 2.5 triệu và trích ngay 1.5 triệu vào heo đất đầu tháng"*.

---

## 2. BẢNG DANH SÁCH 7 CẤP BẬC LINH VẬT TÀI CHÍNH (MASCOT TIERS)

### 2.1. Bảng ma trận tổng hợp 7 Mascot theo hạn mức tài sản ròng

Hệ thống phân định 7 cấp bậc linh vật tương ứng với 7 mốc tài sản ròng trong bảng `asset_tiers`:

| Cấp bậc | Mã Mascot | Tên hiển thị | Khoảng Tài Sản Ròng (Net Worth) | Màu nhận diện | Biểu tượng hình tượng | Vai trò & Định vị tài chính |
| :---: | :---: | :--- | :--- | :---: | :---: | :--- |
| **Bậc 1** | `ash` | **Ash** | $< 0\text{ ₫}$ *(Đang âm vốn / Nợ nần)* | `#6B7280` *(Xám tro)* | Hòn than nhỏ âm ỉ cháy | **Kẻ Sinh Tồn**: Thắt lưng buộc bụng, tập trung dứt điểm nợ vay, loại bỏ chi tiêu thừa thãi. |
| **Bậc 2** | `penny` | **Penny** | $0\text{ ₫} - 5.000.000\text{ ₫}$ | `#F59E0B` *(Vàng hổ phách)* | Chuột hamster ôm đồng xu vàng | **Mầm Mống**: Trân quý từng đồng lẻ, tiết kiệm chi phí ăn sáng, tích lũy quỹ khẩn cấp đầu tiên. |
| **Bậc 3** | `sage` | **Sage** | $5.000.000\text{ ₫} - 20.000.000\text{ ₫}$ | `#10B981` *(Xanh ngọc lục)* | Cú thông thái đeo kính | **Tri Thức & Kỷ Luật**: Thiết lập ngân sách nghiêm ngặt, tuân thủ quy tắc 50/30/20, quỹ dự phòng 3 tháng. |
| **Bậc 4** | `nora` | **Nora** | $20.000.000\text{ ₫} - 100.000.000\text{ ₫}$ | `#0072D6` *(Xanh công nghệ)* | Mèo chiêu tài may mắn | **Chiêu Tài**: Tối ưu hóa dòng tiền, đa dạng hóa nguồn thu phụ (Freelance), bắt đầu tích lũy đầu tư. |
| **Bậc 5** | `jade` | **Jade** | $100.000.000\text{ ₫} - 500.000.000\text{ ₫}$ | `#0D9488` *(Xanh ngọc bích)* | Rồng ngọc bích uy nghi | **Thịnh Vượng & Ổn Định**: Tinh tế, đẳng cấp, bảo vệ tài sản, tăng trưởng bền vững, hạn chế rò rỉ dòng tiền. |
| **Bậc 6** | `ruby` | **Ruby** | $500.000.000\text{ ₫} - 2.000.000.000\text{ ₫}$ | `#DC2626` *(Đỏ ruby rực lửa)* | Phượng hoàng lửa vươn cánh | **Bùng Nổ Tài Chính**: Quyết đoán, tái phân bổ tài sản chiến lược, mở rộng danh mục sinh lời trung hạn. |
| **Bậc 7** | `midas` | **Midas** | $> 2.000.000.000\text{ ₫}$ *(Trên 2 Tỷ)* | `#D97706` *(Vàng hoàng gia)* | Vua chạm tay hóa vàng | **Tự Do & Di Sản**: Quản trị gia sản quy mô lớn, kiến tạo giá trị bền vững và tự do tài chính tuyệt đối. |

---

### 2.2. Chi tiết nhân sinh quan và phương pháp luận tài chính từng Mascot

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        CHI TIẾT PHƯƠNG PHÁP LUẬN TÀI CHÍNH TỪNG MASCOT                 │
├──────────┬──────────────────────────────────────────┬──────────────────────────────────┤
│ Linh vật │ Quan điểm tiền bạc (Financial Philosophy)│ Phong cách đưa lời khuyên        │
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 1. Ash   │ • "Nợ nần là xiềng xích gò bó tự do."    │ • Thấu cảm sâu sắc, không trách  │
│          │ • Ưu tiên mọi đồng tiền dư để xóa nợ     │   móc. Hướng dẫn phương pháp trả │
│          │   lãi suất cao trước tiên.               │   nợ Quả cầu tuyết (Snowball).   │
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 2. Penny │ • "Tích tiểu thành đại, hạt mầm hôm nay  │ • Đáng yêu, gần gũi, cổ vũ những │
│          │   là rừng rậm tương lai."                │   khoản tiết kiệm nhỏ nhất       │
│          │ • Không bao giờ coi thường tiền lẻ.      │   (bỏ heo đất 10k, 20k mỗi ngày).│
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 3. Sage  │ • "Kỷ luật tạo nên sự tự do đích thực."  │ • Điềm đạm, logic, hướng dẫn chia│
│          │ • Ngân sách là la bàn dẫn đường chi tiêu.│   hũ ngân sách 50/30/20 chuẩn xác│
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 4. Nora  │ • "Tiền nằm yên là tiền chết."           │ • Năng động, nhạy bén, hướng dẫn │
│          │ • Tối ưu hiệu suất dòng tiền thông minh. │   cắt giảm chi phí ẩn & gửi lãi. │
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 5. Jade  │ • "Thịnh vượng là sự tĩnh tại của tâm trí│ • Sang trọng, điềm tĩnh, hướng   │
│          │   khi tiền bạc được bảo vệ an toàn."     │   tới các kênh sinh lời an toàn. │
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 6. Ruby  │ • "Dám nghĩ lớn, dám bứt phá gia sản."   │ • Quyết liệt, tầm nhìn chiến lược│
│          │ • Đòn bẩy thông minh tạo nhảy vọt.       │   tái cấu trúc danh mục đầu tư.  │
├──────────┼──────────────────────────────────────────┼──────────────────────────────────┤
│ 7. Midas │ • "Tự do tài chính là phương tiện, giá trị│ • Đẳng cấp lãnh đạo, quản trị gia│
│          │   kiến tạo cho đời mới là mục đích."     │   sản và bảo tồn giá trị di sản. │
└──────────┴──────────────────────────────────────────┴──────────────────────────────────┘
```

---

## 3. CƠ CHẾ TÍNH TOÁN & THĂNG CẤP LINH VẬT TỰ ĐỘNG (EVOLUTION PIPELINE)

### 3.1. Công thức xác định Tài sản ròng kế toán (Net Worth)
Hệ thống FINORA xác định cấp bậc linh vật dựa trên **Tài sản ròng (Net Worth)** theo chuẩn kế toán thời gian thực:

$$\mathbf{Net\ Worth} = \sum_{i=1}^{n} \text{Balance}(\text{Account}_i) - \sum_{j=1}^{m} \text{Remaining}(\text{BorrowedLoan}_j)$$

*Trong đó*:
* $\sum \text{Balance}(\text{Account}_i)$: Tổng số dư khả dụng của tất cả tài khoản thanh toán, ngân hàng, tiền mặt, ví điện tử thuộc sở hữu của người dùng (loại trừ tài khoản bị gắn cờ `exclude_from_net_worth = true`).
* $\sum \text{Remaining}(\text{BorrowedLoan}_j)$: Tổng dư nợ gốc còn lại của tất cả các khoản vay đi vay (`type = 'BORROWED'`) đang có hiệu lực (`status = 'ACTIVE'` hoặc `'OVERDUE'`).
* Các khoản cho vay (`type = 'LENT'`) được xem là tài sản phải thu (Receivable Asset) và không bị trừ vào nợ.

---

### 3.2. Quy trình thăng cấp (Level Up / Asset Tier Up)

Khi người dùng thực hiện một hành động làm gia tăng tài sản ròng (nhận lương, khách trả nợ, nạp thêm tiền tiết kiệm, thu lợi nhuận):
1. **Bắt sự kiện**: Backend phát sự kiện `EVENT_NET_WORTH_CHANGED { userId }`.
2. **Tính toán lại**: `MascotsService.handleNetWorthChanged()` truy vấn tổng số dư và tổng nợ, tính lại $\text{Net Worth}$.
3. **So sánh hạn mức**: Đối chiếu $\text{Net Worth}$ với bảng `asset_tiers` để tìm `matchedTier`:
   $$\text{min\_net\_worth} \le \text{Net Worth} < \text{max\_net\_worth}$$
4. **Kiểm tra thăng hạng**: Nếu `matchedTier.min_net_worth > oldTier.min_net_worth`:
   * Cập nhật `user_settings.current_mascot_tier_id = matchedTier.id`.
   * Tạo bản ghi thông báo loại `ASSET_TIER_UP` trong bảng `notifications`.
   * Bắn sự kiện thời gian thực qua Socket.IO: `NOTIFICATION_RECEIVED` và `MASCOT_EVOLVED`.
   * **Trải nghiệm trên Mobile App**:
     - Hiển thị Dialog hiệu ứng chúc mừng rực rỡ kèm âm thanh thăng hạng: *"Chúc mừng! Tài sản ròng của bạn đã đạt mốc mới. Linh vật của bạn đã tiến hóa lên [Tên Linh Vật Mới]!"*.
     - Toàn bộ giao diện (Header, Trang chủ, Khung chat) đồng loạt biến chuyển sang màu sắc và avatar của Linh vật mới.

---

### 3.3. Quy trình giáng cấp (Level Down / Asset Tier Down)

Nếu người dùng chi tiêu lớn, phát sinh khoản vay mới hoặc thua lỗ khiến $\text{Net Worth}$ sụt giảm xuống dưới ngưỡng `oldTier.min_net_worth`:
1. Hệ thống tự động cập nhật `current_mascot_tier_id` về phân hạng thấp hơn tương ứng.
2. Tạo thông báo nhẹ nhàng loại `ASSET_TIER_DOWN`: *"Tài sản ròng của bạn có sự biến động. Linh vật [Tên Linh Vật] sẽ đồng hành cùng bạn để nhanh chóng lấy lại phong độ tài chính nhé!"*.
3. Không làm gián đoạn hay khóa bất kỳ tính năng nào của người dùng.

---

### 3.4. Sơ đồ máy trạng thái tiến hóa linh vật

```mermaid
stateDiagram-v2
    [*] --> Ash: Net Worth < 0 ₫ (Nợ nần)
    
    Ash --> Penny: Trả hết nợ & Net Worth >= 0 ₫
    Penny --> Ash: Vay thêm nợ khiến Net Worth < 0 ₫
    
    Penny --> Sage: Tích lũy đạt 5.000.000 ₫
    Sage --> Penny: Chi tiêu làm Net Worth < 5M ₫
    
    Sage --> Nora: Tích lũy đạt 20.000.000 ₫
    Nora --> Sage: Chi tiêu làm Net Worth < 20M ₫
    
    Nora --> Jade: Tích lũy đạt 100.000.000 ₫
    Jade --> Nora: Chi tiêu làm Net Worth < 100M ₫
    
    Jade --> Ruby: Tích lũy đạt 500.000.000 ₫
    Ruby --> Jade: Chi tiêu làm Net Worth < 500M ₫
    
    Ruby --> Midas: Tích lũy vượt 2.000.000.000 ₫ (Tự do tài chính)
    Midas --> Ruby: Tài sản ròng sụt giảm < 2 Tỷ ₫
```

---

## 4. QUY TRÌNH AI ĐƯA LỜI KHUYÊN KHI NGƯỜI DÙNG NHẬP TEXT HỎI

### 4.1. Tiếp nhận câu hỏi & Phân loại ý định tư vấn

```mermaid
sequenceDiagram
    autonumber
    actor User as 👤 Người dùng
    participant App as 📱 Flutter App
    participant BE as ⚙️ Gateway finora_be
    participant AI as 🤖 finora_ai (Gemini 2.5 Flash)
    participant DB as 💾 PostgreSQL DB

    User->>App: Gõ: "Tôi có 10 triệu tiết kiệm, có nên mua laptop mới 15 triệu không?"
    App->>BE: POST /api/v1/chat/messages { walletId, message }
    
    Note over BE: 1. Kiểm tra JWT & Rate Limit
    Note over BE: 2. IntentClassifier -> Nhận diện ý định Cần Lời Khuyên Tài Chính

    rect rgb(235, 245, 255)
        Note over BE,DB: GIAI ĐOẠN THU THẬP BỐI CẢNH TÀI CHÍNH THỰC TẾ
        BE->>DB: Truy vấn Net Worth, Tổng số dư các ví, Tổng nợ
        BE->>DB: Truy vấn Chi tiêu tháng này & Hạn mức ngân sách còn lại
        DB-->>BE: Trả về FinancialContext: { netWorth: 10M, balance: 10M, debt: 0, budgetRemaining: 2M }
        BE->>DB: Lấy SystemPrompt của Linh vật hiện tại (Sage - Cú Thông Thái)
    end

    rect rgb(240, 255, 240)
        Note over BE,AI: GIAI ĐOẠN SINH LỜI KHUYÊN BẰNG AI PERSONA
        BE->>AI: POST /api/v1/generate { mascot: "sage", text, financial_context, tone: "BALANCED" }
        AI->>AI: Gemini LLM phân tích dựa trên bối cảnh: Mua laptop 15M vượt quá toàn bộ số tiền có sẵn (10M)
        AI-->>BE: Lời khuyên: "Khoản chi này vượt quá toàn bộ quỹ hiện có của bạn (10 triệu), buộc bạn phải vay nợ 5 triệu..."
    end

    BE->>DB: Lưu tin nhắn Assistant vào chat_messages
    BE-->>App: Trả về ChatMessageResponseDto { textContent, mascot: "sage" }
    App-->>User: Hiển thị Bong bóng chat lời khuyên từ Cú Sage kèm Avatar Sage
```

---

### 4.2. Cơ chế tiêm bối cảnh tài chính thực tế (Financial Context Injection)

Khi nhận câu hỏi cần tư vấn, backend NestJS (`MascotContextService`) đóng gói toàn bộ bức tranh tài chính thành chuỗi JSON và tiêm vào phần `System Instruction` của Gemini:

```json
{
  "financial_context": {
    "current_mascot": "penny",
    "net_worth_vnd": 3850000,
    "available_balance_vnd": 3850000,
    "active_debt_vnd": 0,
    "this_month_income_vnd": 9000000,
    "this_month_expense_vnd": 6200000,
    "monthly_budget_limit_vnd": 8000000,
    "monthly_budget_remaining_vnd": 1800000,
    "budget_spent_percentage": 77.5
  }
}
```

#### Yêu cầu nghiệp vụ đối với câu trả lời của AI:
1. **Xưng hô đúng danh xưng của Linh vật**:
   - Nếu là Penny: *"Xin chào bạn! Mình là Penny 🐹"*
   - Nếu là Sage: *"Chào bạn, tôi là Sage 🦉"*
   - Nếu là Jade: *"Chào bạn, Jade ở đây 🐉"*
2. **Nhắc trực tiếp tới số liệu của người dùng**:
   - Tránh nói mơ hồ *"nếu bạn có đủ tiền"*, mà phải nói rõ: *"Hiện tại số dư khả dụng của bạn là 3.850.000 ₫ và ngân sách tháng chỉ còn 1.800.000 ₫..."*.
3. **Đưa ra khuyến nghị phân bổ bước tiếp theo**:
   - Chỉ ra lộ trình tiết kiệm cụ thể: *"Bạn nên tích lũy thêm 3 tháng nữa, mỗi tháng để dành 2 triệu..."*.

---

### 4.3. Ứng dụng các quy tắc tài chính thực nghiệm
AI được huấn luyện áp dụng các công thức tài chính chuẩn tắc khi tư vấn:
* **Quy tắc 50/30/20**: Phân bổ thu nhập thành 50% Thiết yếu, 30% Sở thích/Giải trí, 20% Tích lũy phòng thân.
* **Quy tắc Quỹ khẩn cấp (Emergency Fund)**: Bắt buộc duy trì khoản tiền dự phòng tương đương 3 đến 6 tháng chi phí sinh hoạt tối thiểu trước khi tính đến chuyện đầu tư mạo hiểm.
* **Quy tắc Chi phí cơ hội (Opportunity Cost)**: Giải thích cho người dùng thấy nếu tiêu 15 triệu hôm nay thì sẽ đánh mất cơ hội tích lũy sinh lời thế nào trong tương lai.

---

## 5. ĐIỀU CHỈNH GIỌNG ĐIỆU VÀ ĐỘ NHẠY LỜI KHUYÊN

### 5.1. Ba biến thể phong cách giao tiếp (GENTLE, ROAST, BALANCED)

Người dùng có thể cấu hình phong cách trả lời của Mascot trong phần Cài đặt:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        3 PHONG CÁCH TƯ VẤN CỦA MASCOT                  │
├─────────────────┬──────────────────────────────────────────────────────┤
│ 1. GENTLE       │ • Giọng điệu ấm áp, thấu cảm, động viên tinh thần.   │
│ (Thấu cảm &     │ • Phù hợp với người hay bị căng thẳng về tiền bạc,   │
│  Khích lệ)      │   giúp họ cảm thấy được đồng hành nhẹ nhàng.         │
├─────────────────┼──────────────────────────────────────────────────────┤
│ 2. ROAST        │ • Hài hước, châm biếm nhẹ, dùng văn phong Gen Z.     │
│ (Trào phúng &   │ • Nói thẳng vào lỗi sai để người dùng "tỉnh ngộ"     │
│  Thẳng thắn)    │   trước những quyết định chi tiêu bốc đồng vô lý.    │
├─────────────────┼──────────────────────────────────────────────────────┤
│ 3. BALANCED     │ • Cân bằng logic, khách quan, chuyên nghiệp.         │
│ (Cố vấn Logic)  │ • Phân tích dựa trên các con số, biểu đồ và tỷ lệ.   │
└─────────────────┴──────────────────────────────────────────────────────┘
```

---

### 5.2. Ba cấp độ nhạy cảm phản hồi (ALL, ANOMALIES_ONLY, SILENT)
* **`ALL` (Toàn bộ)**: Mascot luôn đưa ra nhận xét mở rộng sau mỗi câu hỏi.
* **`ANOMALIES_ONLY` (Chỉ khi bất thường - Mặc định)**: Mascot chỉ cảnh báo mạnh khi câu hỏi liên quan đến các khoản chi vượt ngân sách, nợ nần hoặc các quyết định mua sắm rủi ro cao.
* **`SILENT` (Yên lặng)**: Mascot trả lời ngắn gọn, trực diện, không đưa thêm lời khuyên hành vi.

---

## 6. ĐẶC TẢ HỢP ĐỒNG API & DỮ LIỆU PHẢN HỒI

### Endpoint Gửi Câu Hỏi Tư Vấn: `POST /api/v1/chat/messages`

#### Request Payload
```json
{
  "walletId": "a1111111-1111-4111-a111-111111111111",
  "message": "Tôi đang có 10 triệu tiết kiệm, có nên mua laptop mới 15 triệu không?"
}
```

#### Response Payload (`200 OK`)
```json
{
  "statusCode": 200,
  "message": "Phản hồi tư vấn thành công",
  "data": {
    "id": "msg-99999999-5555-4444-aaaa-cccccccccccc",
    "role": "ASSISTANT",
    "messageType": "TEXT",
    "textContent": "Chào bạn, mình là Penny đây! 🐹\n\nHiện tại tổng số tiền bạn đang có là 10.000.000 ₫, đây cũng chính là toàn bộ quỹ phòng thân của bạn. Nếu mua chiếc laptop 15.000.000 ₫ lúc này, bạn sẽ không những cạn sạch tiền tiết kiệm mà còn phải gánh thêm khoản nợ 5.000.000 ₫.\n\nLời khuyên của mình nè:\n1. Tạm hoãn mua sắm thêm 3 tháng nữa.\n2. Với ngân sách tháng còn lại của bạn, mỗi tháng hãy trích để dành thêm 2.000.000 ₫.\n3. Khi quỹ chạm mốc 16 triệu, bạn vừa mua được máy mới mà vẫn giữ lại được 1 triệu dự phòng an toàn!",
    "mascot": "penny",
    "payloadJson": {
      "adviceType": "PURCHASE_DECISION",
      "verdict": "NOT_RECOMMENDED_YET",
      "currentSavings": 10000000,
      "targetCost": 15000000,
      "shortage": 5000000,
      "suggestedMonthsToSave": 3
    },
    "createdAt": "2026-11-27T18:25:00.000Z"
  }
}
```

---

## 7. QUY CHUẨN ĐỒNG BỘ GIAO DIỆN (UI/UX SYNCHRONICITY)

Theo Hướng dẫn Phát triển FINORA ([`GEMINI.md`](file:///f:/Project/FINORA/GEMINI.md)):
1. **Đồng bộ 100% Linh vật giữa Header và Bong bóng chat**:
   - Khi người dùng ở bậc **Penny**:
     - Header hiển thị: Avatar chuột hamster **Penny** (`mascotId: 'penny'`).
     - Tên Header: `Penny · AI Mascot`.
     - Bong bóng chat của AI: Avatar đại diện bên cạnh tin nhắn **bắt buộc là Penny** (`mascotId: mascot.id`), không bao giờ để robot Nora vẽ đè vào viền của Penny.
     - Lời xưng hô trong câu thoại: Luôn xưng danh là **Penny**.
2. **Đồ họa Vector SVG sắc nét (`MascotWidget`)**:
   - Toàn bộ 7 linh vật được render bằng SVG vector nguyên bản, không dùng ảnh raster mờ hạt.
   - Hiệu ứng hoạt hình bay lơ lửng mềm mại (`float: true`) tạo cảm giác sống động, gần gũi.
3. **Thẻ gợi ý hành động nhanh (Actionable Quick Chips)**:
   - Dưới câu trả lời tư vấn, giao diện hiển thị các nút bấm tương tác nhanh (VD: *"Xem ngân sách tháng"*, *"Lập kế hoạch tiết kiệm"*, *"Xem số dư các ví"*).
   - Bấm vào nút giúp người dùng điều hướng ngay tới màn hình chức năng mà không cần tự tìm kiếm.
