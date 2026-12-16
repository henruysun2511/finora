# QUY TRÌNH TRUY VẤN VÀ PHÂN TÍCH TÀI CHÍNH BẰNG AI HIỆN TẠI (FINORA AI)

> **Tài liệu đặc tả kiến trúc và quy trình kỹ thuật chi tiết**  
> **Phiên bản:** 2.0 (Production Architecture)  
> **Cập nhật:** 2026  
> **Hệ thống:** FINORA Intelligent Financial Assistant (`finora_be` & `finora_ai`)

---

## MỤC LỤC
1. [Tổng Quan & Triết Lý Thiết Kế](#1-tổng-quan--triết-lý-thiết-kế)
2. [Kiến Trúc Hệ Thống Tổng Thể](#2-kiến-trúc-hệ-thống-tổng-thể)
3. [Quy Trình Xử Lý Chi Tiết 7 Bước (Step-by-Step Pipeline)](#3-quy-trình-xử-lý-chi-tiết-7-bước-step-by-step-pipeline)
4. [Đặc Tả 10 Hàm Nghiệp Vụ Canned Queries](#4-đặc-tả-10-hàm-nghiệp-vụ-canned-queries)
5. [Hệ Thống 7 Mascot Tài Chính & Cá Nhân Hóa Theo Phân Hạng Tài Sản](#5-hệ-thống-7-mascot-tài-chính--cá-nhân-hóa-theo-phân-hạng-tài-sản)
6. [Cơ Chế Chịu Lỗi, An Toàn Dữ Liệu & Tối Ưu Hiệu Năng](#6-cơ-chế-chịu-lỗi-an-toàn-dữ-liệu--tối-ưu-hiệu-năng)
7. [Ví Dụ Minh Họa End-to-End Trực Quan](#7-ví-dụ-minh-họa-end-to-end-trực-quan)

---

## 1. TỔNG QUAN & TRIẾT LÝ THIẾT KẾ

### 1.1. Bối cảnh bài toán
Trong các ứng dụng quản lý tài chính cá nhân truyền thống:
- Người dùng gặp khó khăn khi muốn tra cứu nhanh thông tin bằng ngôn ngữ tự nhiên (ví dụ: *"Tuần này tôi tiêu bao nhiêu tiền cà phê?"*, *"Tôi có đang bị bội chi không?"*, *"Ai đang nợ tiền tôi?"*).
- Nếu để LLM tự do sinh mã SQL (Text-to-SQL thuần túy) hoặc áp dụng mô hình ReAct Agent tự do:
  - ⚠️ **Rủi ro ảo giác (Hallucination):** LLM tính toán sai số học, cộng trừ nhầm số dư.
  - ⚠️ **Nguy cơ bảo mật nghiêm trọng:** Rò rỉ dữ liệu chéo người dùng (Cross-tenant Data Leak), injection các câu lệnh nguy hiểm (`DROP`, `DELETE`, `UPDATE`).
  - ⏱️ **Độ trễ cao & Tốn chi phí:** Phải gọi LLM nhiều vòng (Multi-turn tool execution), tiêu tốn hàng nghìn token.

### 1.2. Giải pháp của FINORA: Hybrid Agentic Canned Queries
Hệ thống FINORA áp dụng mô hình **Lai ghép giữa Agentic LLM Tool Calling và Deterministic Database Execution**:

```
[Ngôn ngữ tự nhiên của User]
            ↓
┌─────────────────────────────────────────────────────────────┐
│ 1. AI Planning (Gemini Flash / Pro):                       │
│    - Hiểu sâu ngữ nghĩa & ngữ cảnh câu hỏi tiếng Việt      │
│    - Map chính xác vào 1 trong 10 hàm nghiệp vụ phê duyệt  │
│    - Trích xuất tham số: timeRange, categoryName, limit... │
└─────────────────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────────────────┐
│ 2. Deterministic SQL Execution (Backend NestJS + DB):      │
│    - Thực thi SQL Aggregation tối ưu, an toàn 100%         │
│    - Tuyệt đối scoped theo userId & walletId               │
│    - Số liệu khớp 100% với màn hình Dashboard chính        │
└─────────────────────────────────────────────────────────────┘
            ↓
┌─────────────────────────────────────────────────────────────┐
│ 3. AI Financial Insight Generation (Persona Engine):       │
│    - LLM nhận số liệu thực tế đã tính toán chính xác       │
│    - Sinh nhận xét sắc sảo & lời khuyên hành vi tài chính  │
│    - Thể hiện theo đúng phong cách 1 trong 7 Mascots       │
└─────────────────────────────────────────────────────────────┘
```

**Ưu điểm vượt trội:**
1. **Chính xác tuyệt đối (100% Financial Accuracy):** Số tiền, số dư và tỷ lệ % được tính bằng SQL Aggregate trong Database, LLM không phải làm toán nhẩm.
2. **An toàn bảo mật (Zero Security Risk):** Chỉ có 10 hàm SELECT được phê duyệt trước (`CannedQueryRegistry`), không có bất kỳ rủi ro SQL Injection hay thay đổi dữ liệu trái phép.
3. **Phản hồi tức thì & Khả năng chịu lỗi cao:** Nếu dịch vụ AI gặp sự cố hoặc timeout, hệ thống tự động rơi về cơ chế Rule-based Fallback và Template Pool mà không bao giờ báo lỗi 500 tới người dùng.

---

## 2. KIẾN TRÚC HỆ THỐNG TỔNG THỂ

Hệ thống gồm 2 thành phần chính kết nối qua REST API nội bộ:
- **`finora_be` (NestJS):** Backend chính xử lý nghiệp vụ, xác thực, điều phối hội thoại, truy vấn cơ sở dữ liệu và lưu trữ lịch sử chat.
- **`finora_ai` (FastAPI + Google GenAI SDK):** Microservice AI chuyên trách bóc tách ngôn ngữ tự nhiên (NLP), OCR hóa đơn, Speech-to-Text (STT), Function Calling Planning và sinh nhận xét tài chính theo Persona.

### Sơ đồ kiến trúc luồng dữ liệu

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng (Mobile/Web)
    participant BE as finora_be (NestJS)
    participant AI as finora_ai (FastAPI + Gemini)
    participant DB as PostgreSQL Database

    User->>BE: Gửi câu hỏi tài chính (Text / Voice / Media)
    Note over BE: RateLimiter & WalletContext check
    BE->>BE: IntentClassifier: Xác định nhãn QUERY_SPENDING
    
    rect rgb(235, 245, 255)
    Note over BE,AI: Giai đoạn 1: Agentic Query Planning
    BE->>AI: POST /api/v1/plan-query (text, categories, today)
    AI->>AI: Gemini LLM phân tích ngữ nghĩa → QueryPlanResponse
    AI-->>BE: { function_name, time_range, category_name, limit, direct_question }
    end

    rect rgb(240, 255, 240)
    Note over BE,DB: Giai đoạn 2: Canned Query Execution
    BE->>BE: CannedQueryRegistry: Chọn hàm trong 10 hàm nghiệp vụ
    BE->>DB: DashboardService/AccountsService SQL Aggregate (scoped userId)
    DB-->>BE: Kết quả tính toán chuẩn xác (tổng tiền, danh mục, tỷ lệ %)
    end

    rect rgb(255, 250, 240)
    Note over BE,AI: Giai đoạn 3: Trực quan hóa & Sinh Insight
    BE->>BE: ChartBuilderService: Dựng biểu đồ (Pie, Bar, Stat Card, List)
    BE->>AI: POST /api/v1/generate (mascot, prompt kèm số liệu thực tế, systemPrompt)
    AI->>AI: Gemini Persona Chat sinh lời nhận xét & lời khuyên hành vi
    AI-->>BE: Đoạn văn bản tư vấn tài chính sắc sảo
    end

    BE->>DB: ChatMessageRepository: Lưu tin nhắn Assistant kèm PayloadJson
    BE-->>User: ChatMessageResponseDto (Text + Biểu đồ động + Dữ liệu chi tiết)
```

---

## 3. QUY TRÌNH XỬ LÝ CHI TIẾT 7 BƯỚC (STEP-BY-STEP PIPELINE)

### Bước 1: Tiếp nhận & Tiền xử lý (Input Ingestion & Preprocessing)
- **Đầu vào hỗ trợ:**
  - `CHAT_TEXT`: Chuỗi văn bản tiếng Việt từ khung chat.
  - `VOICE`: Đoạn ghi âm giọng nói qua micro (hỗ trợ định dạng `.mp3`, `.wav`, `.m4a`, dung lượng tối đa 10MB).
  - `RECEIPT_SCAN`: Ảnh chụp hóa đơn bán lẻ (hỗ trợ `.jpg`, `.png`, tối đa 5MB).
- **Tiền xử lý tại `AiChatService`:**
  - `ChatRateLimiter`: Kiểm tra tần suất gửi tin nhắn của người dùng (tránh spam).
  - Tải file âm thanh/ảnh lên Cloudinary để lưu trữ vĩnh viễn.
  - Nếu là giọng nói: gọi `SpeechToTextService` -> chuyển thành text transcript.
  - Nếu là ảnh hóa đơn: gọi `OcrService` -> bóc tách chữ qua OCR.

### Bước 2: Phân loại ý định tổng quát (Intent Classification)
Tại `AiChatService.processText()`, chuỗi văn bản được gửi qua `IntentClassifierService`:
- Hệ thống hỗ trợ 5 nhãn ý định:
  1. `ADD_TRANSACTION`: Người dùng muốn ghi chép chi tiêu/thu nhập.
  2. `QUERY_SPENDING`: Người dùng muốn tra cứu, xem báo cáo, phân tích tài chính.
  3. `CHITCHAT`: Trò chuyện, chào hỏi, tâm sự thông thường.
  4. `OUT_OF_SCOPE`: Câu hỏi ngoài phạm vi tài chính cá nhân (thời tiết, lập trình, chính trị...).
  5. `UNCLEAR`: Ý định không rõ ràng, hệ thống sẽ đưa ra danh sách các nút hành động gợi ý.
- Khi nhãn được xác định là `QUERY_SPENDING`, hệ thống lập tức kích hoạt luồng `handleQuery()`.

### Bước 3: Agentic Query Planning (Lập kế hoạch truy vấn)
`QueryPlannerService.plan()` thực hiện xác định chính xác người dùng muốn hỏi khía cạnh tài chính nào:

#### 1. Ưu tiên số 1: Agentic LLM Tool Calling (`ModelGatewayService.planQuery`)
Gửi yêu cầu tới `finora_ai` tại endpoint `POST /api/v1/plan-query`.  
Dưới đây là schema Pydantic `QueryPlanResponse`:

```python
class QueryPlanResponse(BaseModel):
    function_name: str = Field(
        ...,
        description="Tên 1 trong 10 hàm Canned Query: get_debt_summary, get_wallet_balances, get_budget_health, get_rule_50_30_20, get_spending_habits, get_cashflow_savings, compare_periods, get_recent_transactions, get_top_categories, get_spending_summary"
    )
    time_range: str = Field(
        default="THIS_MONTH",
        description="Mốc thời gian: TODAY, YESTERDAY, THIS_WEEK, LAST_WEEK, THIS_MONTH, LAST_MONTH"
    )
    category_name: Optional[str] = Field(
        default=None,
        description="Tên danh mục cụ thể nếu người dùng hỏi riêng cho 1 danh mục"
    )
    limit: Optional[int] = Field(
        default=None,
        description="Giới hạn số lượng kết quả (ví dụ top 3, top 5, 10 giao dịch gần đây)"
    )
    direct_question: Optional[str] = Field(
        default=None,
        description="Tóm tắt ngắn gọn câu hỏi cụ thể của người dùng để trả lời trực diện con số"
    )
    confidence: float = Field(default=0.95)
```

Prompt hệ thống trong `gemini_svc.py` định nghĩa rõ tiêu chí của 10 hàm để Gemini ánh xạ ngữ nghĩa chuẩn xác, không bị phụ thuộc vào câu chữ cứng nhắc.

#### 2. Cơ chế Fallback an toàn: Rule-based Planning (`planByRules`)
Nếu dịch vụ AI tạm thời timeout hoặc không khả dụng, hệ thống sử dụng thuật toán dò từ khóa tiếng Việt không dấu (`normalizeForMatch` + `containsPhrase`) với các tập từ khóa chuyên biệt:
- `DEBT`: *no, so no, tien no, chu no, ai no, vay muon, cho vay, di vay, tra no...*
- `BUDGET_HEALTH`: *ngan sach, han muc, boi chi, vuot ngan sach, can tien, toc do tieu, burn rate...*
- `RULE_50_30_20`: *50 30 20, 50/30/20, thiet yeu, huong thu, tich luy, co cau chi tieu...*
- `SPENDING_HABITS`: *thoi quen, hay tieu vao, thu may, khung gio, heatmap, ngay nao tieu nhieu...*
- `CASHFLOW`: *dong tien, tiet kiem, de danh, thu tru chi, savings rate...*
- `COMPARE`: *so sanh, tang hay giam, thang truoc voi thang nay...*
- `BALANCE`: *so du, con bao nhieu tien, con tien khong, vi tien...*
- `RECENT`: *gan day, vua tieu, vua chi, lich su, danh sach...*
- `TOP`: *top, tieu nhieu nhat, ton tien nhat, khoan chi lon nhat...*
- Mặc định còn lại: `GET_SPENDING_SUMMARY`.

### Bước 4: Thực thi truy vấn tài chính (Canned Query Execution)
`CannedQueryRegistry.execute()` tiếp nhận `CannedQueryPlan` và thực thi:
- Phân giải khoảng thời gian (`resolveRange`): chuyển đổi `THIS_MONTH`, `LAST_MONTH`, `THIS_WEEK`, `TODAY`... thành mốc thời gian ISO chính xác (`from`, `to`).
- Gọi trực tiếp `DashboardService` và `AccountsService` để chạy các câu truy vấn SQL tối ưu (sử dụng `SUM`, `COUNT`, `GROUP BY`, phân nhóm theo `DATE_TRUNC`, lọc theo `walletId` và `userId`).
- Hoàn toàn **không load toàn bộ danh sách giao dịch thô vào bộ nhớ RAM**, giúp tốc độ xử lý đạt dưới 50ms ngay cả khi người dùng có hàng chục nghìn giao dịch.

### Bước 5: Trực quan hóa dữ liệu (Chart & UI Card Building)
Dữ liệu số thô được đưa qua `ChartBuilderService` để chuyển đổi thành cấu trúc hiển thị phong phú:
- **`CHART_PIE`:** Phân bổ chi tiêu theo danh mục (tỷ lệ phần trăm và màu sắc tương ứng).
- **`CHART_BAR`:** So sánh độ lớn giữa các danh mục Top hoặc chi tiêu theo các thứ trong tuần / so sánh 2 kỳ.
- **`STAT_CARD`:** Thẻ thống kê tài chính trực diện (tiến độ ngân sách, tổng chi 1 danh mục cụ thể, tỷ lệ nợ).
- **`TRANSACTION_LIST`:** Danh sách thẻ giao dịch chi tiết (tên, số tiền, ngày giờ, danh mục, icon).

### Bước 6: Phân tích tài chính thông minh & Sinh giọng điệu Mascot (Insight & Persona Tone)
Số liệu thực tế được tổng hợp thành một `insightPrompt` cô đọng để đưa vào LLM qua `MascotToneService.sayChartInsight`:
- **Context injection:** Cung cấp cho AI biết rõ:
  - Mốc thời gian phân tích
  - Tổng số tiền thực tế (VD: Đã chi 14.500.000 ₫, Ngân sách: 15.000.000 ₫)
  - Các danh mục chiếm tỷ trọng cao nhất
  - Trọng tâm câu hỏi trực diện của người dùng (`directQuestion`)
  - Bối cảnh số dư ví và tổng nợ của người dùng
  - **System Prompt cá nhân hóa** lấy trực tiếp từ database tương ứng với phân hạng tài sản của người dùng.
- **Yêu cầu phản hồi:**
  - Luôn trả lời trực diện con số mà người dùng hỏi ở ngay câu đầu tiên.
  - Phân tích nguyên nhân và đưa ra lời khuyên tài chính thực tế, mang tính hành động (khoảng 2-3 câu).
  - Thể hiện chính xác tính cách đặc trưng của Mascot hiện tại.
- **Fallback Template:** Nếu AI gặp sự cố, hệ thống sử dụng các mẫu câu định sẵn (`say(mascot, 'spending')`, `say(mascot, 'top')`...) đã được điền các biến số động để phản hồi người dùng ngay lập tức.

### Bước 7: Đóng gói phản hồi & Lưu trữ lịch sử (Response Packaging)
- Tạo bản ghi tin nhắn của `ASSISTANT` vào cơ sở dữ liệu (`ChatMessageRepository`):
  - `role`: `ASSISTANT`
  - `messageType`: Loại tin nhắn giao diện (`CHART_PIE`, `CHART_BAR`, `STAT_CARD`, `TRANSACTION_LIST`, `TEXT`)
  - `textContent`: Lời nhận xét và tư vấn bằng ngôn ngữ tự nhiên từ Mascot
  - `payloadJson`: Dữ liệu JSON có cấu trúc chứa toàn bộ số liệu, cấu hình biểu đồ, các thẻ chi tiết để Flutter hiển thị UI động
  - `mascot`: Mã định danh nhân vật phản hồi
- Trả về `ChatMessageResponseDto` cho Client để render giao diện tức thì.

---

## 4. ĐẶC TẢ 10 HÀM NGHIỆP VỤ CANNED QUERIES

Dưới đây là bảng tổng hợp và đặc tả kỹ thuật chi tiết của 10 hàm nghiệp vụ được bảo vệ trong `CannedQueryRegistry`:

| STT | Tên Hàm (`functionName`) | Ý Nghĩa Nghiệp Vụ | Loại Giao Diện (`ChatMessageType`) |
|---|---|---|---|
| 1 | `get_spending_summary` | Tổng thu/chi và cơ cấu danh mục trong kỳ, hoặc tra cứu riêng 1 danh mục | `CHART_PIE` hoặc `STAT_CARD` |
| 2 | `get_top_categories` | Top danh mục chi tiêu lớn nhất trong kỳ | `CHART_BAR` |
| 3 | `get_wallet_balances` | Số dư từng tài khoản và tổng tài sản ví | `STAT_CARD` |
| 4 | `compare_periods` | So sánh chi tiêu kỳ này so với kỳ trước (tháng này vs tháng trước) | `CHART_BAR` |
| 5 | `get_recent_transactions` | Danh sách lịch sử các giao dịch gần đây nhất | `TRANSACTION_LIST` |
| 6 | `get_budget_health` | Tiến độ ngân sách tháng, tốc độ tiêu tiền (burn rate) & dự báo cạn tiền | `STAT_CARD` |
| 7 | `get_rule_50_30_20` | Phân tích cơ cấu chi tiêu theo quy tắc 50/30/20 (Thiết yếu/Hưởng thụ/Tích lũy) | `CHART_BAR` |
| 8 | `get_spending_habits` | Thói quen chi tiêu theo ngày trong tuần (heatmap) và khung giờ | `CHART_BAR` |
| 9 | `get_debt_summary` | Sổ nợ: Tổng nợ phải trả, tổng cho vay cần thu hồi, nợ quá hạn, vị thế nợ ròng | `TRANSACTION_LIST` |
| 10 | `get_cashflow_savings` | Tổng quan dòng tiền ròng hàng tháng và tỷ lệ tiết kiệm (Savings Rate) | `STAT_CARD` |

---

### Chi tiết kỹ thuật từng hàm

#### 1. `get_spending_summary`
- **Mục đích:** Khi người dùng hỏi chung về chi tiêu (*"Tháng này tiêu bao nhiêu rồi?"*, *"Hôm nay hết bao nhiêu tiền?"*) hoặc hỏi riêng 1 danh mục (*"Tiền ăn tháng này hết bao nhiêu?"*).
- **Tham số:** `timeRange` (mặc định `THIS_MONTH`), `categoryName` (tùy chọn).
- **Xử lý:**
  - Nếu có `categoryName`: Lọc riêng danh mục đó, tính tổng tiền, số lượng giao dịch, tỷ trọng trên tổng chi tiêu. Trả về `ChatMessageType.STAT_CARD`.
  - Nếu không có `categoryName`: Lấy tổng thu nhập, tổng chi tiêu, thặng dư ròng và phân bổ các danh mục chi tiêu. Dựng biểu đồ tròn qua `chartBuilder.buildPie()`. Trả về `ChatMessageType.CHART_PIE`.
- **Insight sinh ra:** Nhận xét về danh mục chiếm tỷ lệ cao nhất và mức độ thặng dư dòng tiền trong kỳ.

#### 2. `get_top_categories`
- **Mục đích:** Người dùng muốn biết tiền đang đổ dồn vào đâu nhiều nhất (*"Top 3 khoản chi lớn nhất tháng này"*, *"Khoản nào tốn tiền nhất?"*).
- **Tham số:** `timeRange`, `limit` (tối đa 10, mặc định 5).
- **Xử lý:** Sắp xếp danh mục theo số tiền giảm dần, tính tỷ lệ % đóng góp của từng danh mục so với tổng chi, dựng biểu đồ cột `buildBar`. Trả về `ChatMessageType.CHART_BAR`.
- **Insight sinh ra:** Cảnh báo các khoản chi tiêu chiếm tỷ trọng bất thường và gợi ý cắt giảm các chi phí không thiết yếu.

#### 3. `get_wallet_balances`
- **Mục đích:** Tra cứu số dư tài chính hiện có (*"Ví còn bao nhiêu tiền?"*, *"Tài khoản Vietcombank còn bao nhiêu?"*).
- **Tham số:** Không có (luôn lấy thời điểm hiện tại).
- **Xử lý:** Gọi `AccountsService.getAccountsByWallet()`, tính tổng số dư khả dụng và liệt kê số dư chi tiết của từng tài khoản/thẻ/ví điện tử. Trả về `ChatMessageType.STAT_CARD`.
- **Insight sinh ra:** Đánh giá độ dồi dào của dòng tiền thanh khoản hiện tại so với mức chi tiêu trung bình.

#### 4. `compare_periods`
- **Mục đích:** Đối chiếu chi tiêu giữa 2 kỳ liên tiếp (*"Tháng này tiêu nhiều hơn tháng trước không?"*, *"Tuần này so với tuần trước thế nào?"*).
- **Tham số:** `timeRange` (`THIS_MONTH` đối chiếu với `LAST_MONTH`, `THIS_WEEK` đối chiếu với `LAST_WEEK`).
- **Xử lý:** Tính `difference = current - previous`, tỷ lệ % tăng/giảm, bóc tách danh mục nào có mức chi tăng đột biến nhất. Trả về `ChatMessageType.CHART_BAR`.
- **Insight sinh ra:** Khen ngợi nếu chi tiêu giảm, cảnh báo và chỉ rõ danh mục tăng vọt nếu chi tiêu tăng.

#### 5. `get_recent_transactions`
- **Mục đích:** Xem lại lịch sử các giao dịch mới nhất (*"Xem các khoản chi gần đây"*, *"Vừa rồi tiêu những gì?"*).
- **Tham số:** `limit` (1 đến 20, mặc định 5).
- **Xử lý:** Gọi `dashboardService.getRecentTransactions()`. Trả về `ChatMessageType.TRANSACTION_LIST`.
- **Giao diện:** Thẻ danh sách cuộn các giao dịch gồm tên, số tiền, ngày giờ, tên danh mục.

#### 6. `get_budget_health`
- **Mục đích:** Kiểm tra sức khỏe ngân sách và tốc độ tiêu tiền (*"Tình hình ngân sách thế nào?"*, *"Có bị bội chi không?"*, *"Bao giờ hết tiền?"*).
- **Tham số:** Tháng hiện tại.
- **Xử lý:** Gọi `dashboardService.getBudgetHealth()`, bóc tách các chỉ số:
  - `spentPercentage`: Tỷ lệ ngân sách đã dùng.
  - `actualDailyBurnRate`: Tốc độ tiêu tiền thực tế mỗi ngày.
  - `recommendedDailyBurnRate`: Tốc độ tiêu tiền an toàn khuyến nghị cho các ngày còn lại.
  - `willOverspend`: Cờ cảnh báo nguy cơ vượt trần ngân sách.
  - `projectedRunwayDate`: Dự báo ngày chính xác sẽ cạn kiệt ngân sách nếu giữ nguyên tốc độ tiêu tiền hiện tại.
- **Insight sinh ra:** Cảnh báo đỏ nếu có nguy cơ vượt ngân sách, hướng dẫn cụ thể mỗi ngày chỉ được tiêu tối đa bao nhiêu tiền để an toàn tới cuối tháng.

#### 7. `get_rule_50_30_20`
- **Mục đích:** Đánh giá cơ cấu chi tiêu chuẩn mực theo phương pháp tài chính 50/30/20.
- **Tham số:** Tháng hiện tại.
- **Xử lý:** Gọi `dashboardService.getCategoryBreakdown()`, phân loại danh mục thành 3 nhóm:
  - **Thiết yếu (Needs - 50%):** Ăn uống, thuê nhà, hóa đơn điện nước, di chuyển...
  - **Hưởng thụ (Wants - 30%):** Mua sắm, giải trí, cà phê, du lịch...
  - **Tích lũy (Savings - 20%):** Tiết kiệm, đầu tư, trả nợ gốc...
  - So sánh tỷ lệ thực tế với tỷ lệ chuẩn và tính điểm cân đối (`balanceScore`).
- **Insight sinh ra:** Nhận xét nhóm nào đang bị chi tiêu quá tay (thường là nhóm Hưởng thụ) và hướng dẫn cân đối lại.

#### 8. `get_spending_habits`
- **Mục đích:** Khám phá thói quen hành vi chi tiêu theo thời gian (*"Tôi hay tiêu tiền vào thứ mấy?"*, *"Khung giờ nào tôi tiêu nhiều nhất?"*).
- **Tham số:** Tháng hiện tại.
- **Xử lý:**
  - `dayOfWeekHeatmap`: Thống kê số tiền trung bình tiêu vào từng ngày từ Thứ 2 đến Chủ Nhật.
  - `timeOfDayDistribution`: Phân bổ theo 4 khung giờ: Sáng (05h-11h), Trưa (11h-14h), Chiều tối (14h-21h), Đêm (21h-05h).
- **Insight sinh ra:** Phân tích tâm lý học tài chính (ví dụ: thói quen hay "chốt đơn" đêm muộn hoặc tụ tập chi đậm vào cuối tuần) để đưa ra lời khuyên hạn chế.

#### 9. `get_debt_summary`
- **Mục đích:** Quản lý toàn bộ nghĩa vụ nợ nần và các khoản cho vay (*"Tôi đang nợ bao nhiêu tiền?"*, *"Ai đang nợ tiền tôi?"*, *"Có khoản nợ nào quá hạn không?"*).
- **Tham số:** `timeRange`, `directQuestion`.
- **Xử lý:** Gọi `dashboardService.getDebts()`, trích xuất:
  - `totalPayables`: Tổng tiền nợ phải trả.
  - `totalReceivables`: Tổng tiền người khác nợ mình cần thu hồi.
  - `netDebtPosition`: Vị thế nợ ròng (`totalReceivables - totalPayables`).
  - `overdueStats`: Số lượng khoản nợ quá hạn.
  - `topDebtors`: Danh sách các chủ nợ / con nợ lớn nhất kèm hạn trả.
- **Insight sinh ra:** **BẮT BUỘC trả lời trực diện con số nợ ngay câu mở đầu**, cảnh báo khẩn cấp các khoản nợ quá hạn để tránh chịu thêm lãi suất phạt.

#### 10. `get_cashflow_savings`
- **Mục đích:** Đo lường hiệu quả tích lũy và dòng tiền thặng dư (*"Tháng này để dành được bao nhiêu tiền?"*, *"Tỷ lệ tiết kiệm của tôi là bao nhiêu?"*).
- **Tham số:** Tháng hiện tại.
- **Xử lý:**
  - `netCashFlow = totalIncome - totalExpense`.
  - `savingsRate = (netCashFlow / totalIncome) * 100`.
  - Đánh giá xếp hạng tỷ lệ tiết kiệm (Kém: <10%, Đạt: 10-20%, Tốt: >20%).
- **Insight sinh ra:** Động viên tinh thần tích lũy, tư vấn chuyển ngay dòng tiền thặng dư sang các quỹ tích lũy sinh lời hoặc quỹ dự phòng khẩn cấp.

---

## 5. HỆ THỐNG 7 MASCOT TÀI CHÍNH & CÁ NHÂN HÓA THEO PHÂN HẠNG TÀI SẢN

Hệ thống tư vấn tài chính của FINORA gắn liền mật thiết với 7 linh vật đại diện cho **7 Phân hạng tài sản (Asset Tiers)** của người dùng:

```
Net Worth < 0       [ Ash - Kẻ Sinh Tồn ]        (Ám ảnh nợ nần, thắt lưng buộc bụng)
0 - 1 Triệu         [ Penny - Kế Toán Săn Sale ] (Tích tiểu thành đại, săn voucher)
1M - 5 Triệu        [ Sage - Người Làm Vườn ]    (Kiên nhẫn nuôi mầm cây tài chính)
5M - 20 Triệu       [ Nora - HLV Đời Sống ]      (Cân bằng kỷ luật 50/30/20 & tận hưởng)
20M - 100 Triệu     [ Jade - Chiến Lược Gia ]    (Tiền đẻ ra tiền, đầu tư sinh lời)
100M - 500 Triệu    [ Ruby - Quý Cô Hưởng Thụ ]  (Trải nghiệm thượng lưu, mua đồ chất lượng)
500M+ VND           [ Bellingham - Chủ Tịch ]    (Tư duy vĩ mô, gom tài sản, M&A)
```

### Cơ chế hoạt động của Persona trong phân tích tài chính:
1. **Lấy System Prompt từ Database:** `MascotContextService.resolveWithPrompt(userId)` tự động xác định linh vật hiện tại của người dùng và nạp System Prompt tương ứng trong bảng `AssetTier` từ database.
2. **Lồng ghép bối cảnh tài chính thực tế (`context_info`):** Khi gọi AI sinh nhận xét, hệ thống tự động truyền:
   - Số dư ví khả dụng
   - Tổng tài sản ròng (Net Worth)
   - Tổng dư nợ hiện tại
   - Hạn mức ngân sách và tỷ lệ phần trăm đã dùng trong tháng
3. **Phản hồi theo đúng góc nhìn:** Cùng một con số chi tiêu (ví dụ: tiêu 500k cho bữa tối):
   - **Ash:** Cảnh báo hoảng loạn, yêu cầu cắt giảm ngay để trả nợ.
   - **Nora:** Kiểm tra xem 500k này có nằm trong quỹ Hưởng thụ hay không; nếu hợp lệ sẽ khích lệ.
   - **Bellingham:** Coi đây là khoản chi phí nhỏ không đáng bận tâm, hướng sự chú ý vào các danh mục đầu tư lớn.

---

## 6. CƠ CHẾ CHỊU LỖI, AN TOÀN DỮ LIỆU & TỐI ƯU HIỆU NĂNG

### 6.1. Nguyên tắc "Không bao giờ Crash 500 vì AI"
Toàn bộ luồng xử lý AI được bao bọc trong khối pipeline an toàn:
- Nếu dịch vụ AI bên ngoài (`finora_ai` hoặc Google Gemini) bị timeout, gián đoạn mạng hoặc hết hạn mức API:
  - `QueryPlannerService` tự động rơi về `planByRules` (Dùng Regular Expression và Keyword Matching nội bộ).
  - `MascotToneService` tự động rơi về `Template Pool` địa phương (Độ trễ 0ms, không phụ thuộc mạng).
  - Tin nhắn trả về người dùng vẫn đầy đủ dữ liệu, biểu đồ chính xác và câu thoại tự nhiên, không bao giờ xuất hiện lỗi kỹ thuật.

### 6.2. Gemini Multi-Model Failover
Trong `finora_ai/app/services/llm/gemini_svc.py`, cơ chế `_generate_with_failover()` tự động thử nghiệm danh sách các model kế tiếp nếu model chính gặp lỗi (HTTP 429 Quota Exceeded hoặc 503 Overloaded):
1. `gemini-2.5-flash` (Model ưu tiên: tốc độ cao, thông minh, chi phí tối ưu)
2. `gemini-2.5-pro` (Model nâng cao)
3. `gemini-2.0-flash`
4. `gemini-2.0-flash-lite`

### 6.3. Bảo mật và Cô lập dữ liệu (Multi-tenant Data Isolation)
- Toàn bộ câu truy vấn tại `DashboardService` và `AccountsService` bắt buộc nhận 2 tham số: `userId` và `walletId`.
- Câu lệnh SQL Aggregate luôn chứa mệnh đề:  
  `WHERE wallet_id = :walletId AND user_id = :userId`
- Ngăn chặn triệt để mọi hành vi người dùng cố tình "bẫy prompt" (Prompt Injection) để đọc dữ liệu của người dùng khác.

### 6.4. Tối ưu hóa hiệu năng cơ sở dữ liệu
- Tất cả các trường dùng để lọc thời gian (`date`), liên kết (`wallet_id`, `category_id`, `account_id`) đều được đánh chỉ mục (Index) trong PostgreSQL.
- Sử dụng các hàm tổng hợp trực tiếp trên Database Engine (`SUM`, `COUNT`) thay vì nạp các đối tượng Entity vào bộ nhớ NodeJS rồi mới tính tổng.

---

## 7. VÍ DỤ MINH HỌA END-TO-END TRỰC QUAN

### Tình huống: Người dùng hỏi về tình hình nợ nần
- **Người dùng gửi:** *"Tháng này tôi còn đang nợ bao nhiêu tiền vậy Nora?"*
- **Linh vật hiện tại:** Nora (Mascot chính, Net Worth 12.000.000 ₫).

#### Bước 1: Tiếp nhận & Phân loại
- `IntentClassifierService` phân tích câu nói -> Nhãn: `AiIntent.QUERY_SPENDING` (Confidence: 0.98).

#### Bước 2: Agentic Query Planning
- `QueryPlannerService` gọi `/plan-query` với Gemini.
- Gemini trả về `QueryPlanResponse`:
  ```json
  {
    "function_name": "get_debt_summary",
    "time_range": "THIS_MONTH",
    "category_name": null,
    "limit": null,
    "direct_question": "Tổng số tiền người dùng đang nợ hiện tại",
    "confidence": 0.99
  }
  ```

#### Bước 3: Thực thi Canned Query
- `CannedQueryRegistry.debtSummary()` được kích hoạt.
- `DashboardService.getDebts()` truy vấn sổ nợ trong Database:
  - `totalPayables`: 3.500.000 ₫ (Đang nợ)
  - `totalReceivables`: 1.000.000 ₫ (Bạn bè nợ mình)
  - `netDebtPosition`: -2.500.000 ₫
  - `overdueStats`: 1 khoản nợ 500.000 ₫ quá hạn 3 ngày (Anh Tuấn)
  - Danh sách top nợ: Vay mẹ 3.000.000 ₫ (hạn 30/11), Vay anh Tuấn 500.000 ₫ (quá hạn).

#### Bước 4: AI sinh nhận xét theo bối cảnh thực tế
- Gửi Prompt tổng hợp số liệu tới Gemini qua `sayChartInsight`.
- Gemini (hóa thân Nora) sinh câu trả lời:
  > *"Hiện tại bạn đang có tổng nợ phải trả là **3.500.000 ₫**, trong đó có **1 khoản nợ 500.000 ₫ đã quá hạn** với anh Tuấn. Số dư ví hiện tại của bạn còn 4.200.000 ₫, hoàn toàn đủ để thanh toán dứt điểm khoản quá hạn này ngay hôm nay để giữ uy tín cá nhân nhé!"*

#### Bước 5: Render phản hồi giao diện
- `ChatMessageResponseDto` trả về cho Flutter:
  - `messageType`: `TRANSACTION_LIST`
  - `textContent`: Lời tư vấn trên của Nora.
  - `payloadJson`:
    ```json
    {
      "functionName": "get_debt_summary",
      "totalPayables": 3500000,
      "totalReceivables": 1000000,
      "netDebtPosition": -2500000,
      "overdueStats": { "overduePayableCount": 1, "overdueReceivableCount": 0 },
      "items": [
        { "name": "Vay anh Tuấn", "amount": 500000, "status": "OVERDUE", "dueDate": "2026-10-24" },
        { "name": "Vay mẹ", "amount": 3000000, "status": "PENDING", "dueDate": "2026-11-30" }
      ]
    }
    ```
- Mobile App hiển thị khung thoại của Nora cùng danh sách thẻ nợ trực quan với cảnh báo đỏ cho khoản quá hạn.

---

## 8. TỔNG KẾT
Quy trình truy vấn và phân tích tài chính AI hiện tại của FINORA là sự kết hợp hoàn hảo giữa:
1. **Sức mạnh ngôn ngữ tự nhiên của Gemini LLM** (hiểu mọi cách hỏi tự nhiên, trích xuất tham số, sinh lời khuyên cảm xúc và hành vi theo Mascot).
2. **Sự chính xác và an toàn tuyệt đối của Backend NestJS & PostgreSQL** (10 hàm nghiệp vụ được bảo vệ chặt chẽ, dữ liệu đồng nhất 100% với Dashboard, tính toán dưới 50ms).
3. **Trải nghiệm cá nhân hóa sâu sắc** dựa trên tình hình tài chính thực tế và 7 phân hạng linh vật, mang lại cảm giác thân thiện, hữu ích và tin cậy cho người dùng.
