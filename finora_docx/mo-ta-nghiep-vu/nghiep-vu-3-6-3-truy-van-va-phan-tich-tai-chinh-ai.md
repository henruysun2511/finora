# 3.6.3. NGHIỆP VỤ TRUY VẤN VÀ PHÂN TÍCH DỮ LIỆU TÀI CHÍNH BẰNG NGÔN NGỮ TỰ NHIÊN

> **Dự án**: FINORA – Nền tảng Quản lý Tài chính Cá nhân Thông minh kết hợp AI, Gamification & Mạng xã hội  
> **Chuyên mục**: 3.6. Quản lý Giao dịch Tài chính & Trợ lý Thông minh  
> **Phân hệ**: 3.6.3. Truy vấn và phân tích dữ liệu tài chính bằng ngôn ngữ tự nhiên (Agentic Canned Queries & Financial Data Visualization)  
> **Căn cứ kỹ thuật**:
> - `finora_mb`: `AiChatScreen`, `AiChatNotifier`, `ChatBubble`, `ChatPieChartCard`, `ChatBarChartCard`, `ChatStatCard`, `ChatTransactionListCard`
> - `finora_be`: `AiChatService`, `QueryPlannerService`, `CannedQueryRegistry`, `ChartBuilderService`, `MascotToneService`, `DashboardService`, `AccountsService`
> - `finora_ai`: FastAPI Microservice (Gemini 2.5 Flash Function Calling / Tool Calling Planner, Gemini Persona Chat Generator, PhoBERT Intent Classifier)  
> **Cập nhật lần cuối**: 27/11/2026 – Phiên bản: 2.5 (Chuẩn Production Spec)

---

## MỤC LỤC
1. [TỔNG QUAN HỆ THỐNG & TRIẾT LÝ THIẾT KẾ](#1-tổng-quan-hệ-thống--triết-lý-thiết-kế)
   - [1.1. Bối cảnh & Thách thức của Text-to-SQL truyền thống](#11-bối-cảnh--thách-thức-của-text-to-sql-truyền-thống)
   - [1.2. Giải pháp đột phá của FINORA: Hybrid Agentic Canned Queries](#12-giải-pháp-đột-phá-của-finora-hybrid-agentic-canned-queries)
2. [SƠ ĐỒ KIẾN TRÚC & LUỒNG HOẠT ĐỘNG (MERMAID DIAGRAMS)](#2-sơ-đồ-kiến-trúc--luồng-hoạt-động-mermaid-diagrams)
   - [2.1. Sơ đồ Hoạt động Phân làn (Activity Diagram with 5 Swimlanes)](#21-sơ-đồ-hoạt-động-phân-làn-activity-diagram-with-5-swimlanes)
   - [2.2. Sơ đồ Tuần tự Chi tiết (End-to-End Master Sequence Diagram)](#22-sơ-đồ-tuần-tự-chi-tiết-end-to-end-master-sequence-diagram)
3. [ĐẶC TẢ 10 HÀM NGHIỆP VỤ TRUY VẤN (CANNED QUERY REGISTRY)](#3-đặc-tả-10-hàm-nghiệp-vụ-truy-vấn-canned-query-registry)
4. [QUY TRÌNH XỬ LÝ CHI TIẾT 7 BƯỚC (END-TO-END PIPELINE)](#4-quy-trình-xử-lý-chi-tiết-7-bước-end-to-end-pipeline)
5. [CÁ NHÂN HÓA LỜI KHUYÊN & GIỌNG ĐIỆU LINH VẬT (MASCOT PERSONA TONE)](#5-cá-nhân-hóa-lời-khuyên--giọng-điệu-linh-vật-mascot-persona-tone)
6. [ĐẶC TẢ HỢP ĐỒNG API & CẤU TRÚC DỮ LIỆU ĐỒ HỌA TRỰC QUAN](#6-đặc-tả-hợp-đồng-api--cấu-trúc-dữ-liệu-đồ-họa-trực-quan)
7. [CƠ CHẾ CHỊU LỖI, BẢO MẬT & TỐI ƯU HIỆU NĂNG](#7-cơ-chế-chịu-lỗi-bảo-mật--tối-ưu-hiệu-năng)
8. [QUY CHUẨN TRẢI NGHIỆM GIAO DIỆN (UI/UX GUIDELINES)](#8-quy-chuẩn-trải-nghiệm-giao-diện-uiux-guidelines)

---

## 1. TỔNG QUAN HỆ THỐNG & TRIẾT LÝ THIẾT KẾ

### 1.1. Bối cảnh & Thách thức của Text-to-SQL truyền thống
Trong quản lý tài chính cá nhân, người dùng thường xuyên có nhu cầu tra cứu nhanh nhưng ngại phải vào từng màn hình báo cáo phức tạp. Ví dụ:
* *"Tuần này tôi đã tiêu bao nhiêu tiền cà phê?"*
* *"So sánh thu chi tháng này với tháng trước xem có tiết kiệm hơn không?"*
* *"Hiện tại tôi còn nợ ai và ai đang nợ tôi?"*
* *"Tốc độ tiêu tiền của tôi có đang làm cháy ngân sách không?"*

Nếu áp dụng giải pháp **Text-to-SQL tự do** (để LLM tự viết câu lệnh SQL rồi chạy thẳng vào DB) hoặc **ReAct Agent đa vòng**:
1. ⚠️ **Nguy cơ Ảo giác (Hallucination)**: LLM thường tính toán sai số học (cộng trừ nhầm số dư, gộp sai danh mục hoặc tính sai tỷ lệ %).
2. ⚠️ **Lỗ hổng Bảo mật & Rò rỉ Dữ liệu**: Rất dễ bị Prompt Injection để trích xuất dữ liệu của người dùng khác (Cross-tenant Data Leakage) hoặc thực thi các câu lệnh phá hoại (`UPDATE`, `DELETE`, `DROP`).
3. ⏱️ **Độ trễ cao & Tốn kém chi phí Token**: Phải chạy qua nhiều bước suy luận (Multi-turn tool calling) khiến phản hồi mất 5-10 giây và ngốn hàng ngàn tokens.

---

### 1.2. Giải pháp đột phá của FINORA: Hybrid Agentic Canned Queries
FINORA giải quyết triệt để bài toán này bằng mô hình **Lai ghép 3 tầng độc lập**:

```
[Ngôn ngữ tự nhiên của User (Văn bản / Giọng nói)]
                      ↓
┌────────────────────────────────────────────────────────────────────────┐
│ TẦNG 1: AGENTIC QUERY PLANNING (finora_ai - Gemini Flash)             │
│ • Hiểu sâu ngữ nghĩa & ý định câu hỏi tiếng Việt                       │
│ • Ánh xạ chính xác vào 1 trong 10 hàm nghiệp vụ phê duyệt              │
│ • Trích xuất tham số: timeRange, categoryName, limit, directQuestion  │
└────────────────────────────────────────────────────────────────────────┘
                      ↓
┌────────────────────────────────────────────────────────────────────────┐
│ TẦNG 2: DETERMINISTIC SQL EXECUTION (finora_be + PostgreSQL)           │
│ • Thực thi SQL Aggregation tối ưu (SUM, COUNT, DATE_TRUNC)             │
│ • Tuyệt đối cô lập dữ liệu theo userId & walletId                     │
│ • Số liệu chuẩn xác 100%, đồng nhất tuyệt đối với màn hình Dashboard   │
└────────────────────────────────────────────────────────────────────────┘
                      ↓
┌────────────────────────────────────────────────────────────────────────┐
│ TẦNG 3: FINANCIAL INSIGHT GENERATION (Mascot Persona Engine)           │
│ • LLM nhận dữ liệu số liệu thực tế đã tính toán chính xác              │
│ • Sinh nhận xét thông minh & lời khuyên tài chính sắc sảo             │
│ • Thể hiện theo đúng tính cách & cấp bậc Linh vật hiện tại             │
└────────────────────────────────────────────────────────────────────────┘
```

**Ưu điểm vượt trội**:
* **Chính xác tuyệt đối (100% Financial Accuracy)**: Phép tính số học do database PostgreSQL xử lý, LLM không phải làm toán.
* **An toàn bảo mật (Zero Security Risk)**: Chỉ có 10 hàm nghiệp vụ được định nghĩa sẵn, không có nguy cơ SQL Injection.
* **Trực quan hóa phong phú (Rich Data Visualization)**: Phản hồi đi kèm các biểu đồ tròn (Pie Chart), biểu đồ cột (Bar Chart), thẻ thống kê (Stat Card) hoặc danh sách giao dịch tương tác mượt mà ngay trong khung chat.

---

## 2. SƠ ĐỒ KIẾN TRÚC & LUỒNG HOẠT ĐỘNG (MERMAID DIAGRAMS)

### 2.1. Sơ đồ Hoạt động Phân làn (Activity Diagram with 5 Swimlanes)

```mermaid
flowchart TD
    %% Làn 1: Người dùng
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        U1(["Bắt đầu"]) --> U2["Gửi câu hỏi tài chính:<br/>(Gõ text hoặc Bấm giữ nói Micro)"]
        U2 --> U3["Gửi yêu cầu vào khung chat AI"]
        U4["Nhận phản hồi:<br/>- Đoạn văn tư vấn Mascot<br/>- Biểu đồ / Thẻ thống kê tương tác"] --> U5(["Kết thúc"])
    end

    %% Làn 2: Ứng dụng Di động
    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        U3 --> A1["ChatInputBar đóng gói request"]
        A1 --> A2["Gửi HTTP POST /api/v1/chat/messages"]
        A3["Hiển thị Skeleton Loading<br/>'Mascot đang phân tích số liệu...'"]
        A2 --> A3
        A4["Nhận ChatMessageResponseDto"] --> A5{"Kiểm tra kiểu dữ liệu trả về?"}
        A5 -- "CHART_PIE" --> A6["Render ChatPieChartCard"]
        A5 -- "CHART_BAR" --> A7["Render ChatBarChartCard"]
        A5 -- "STAT_CARD" --> A8["Render ChatStatCard"]
        A5 -- "TRANSACTION_LIST" --> A9["Render ChatTransactionListCard"]
        A5 -- "TEXT" --> A10["Render Text Bubble"]
        A6 --> U4
        A7 --> U4
        A8 --> U4
        A9 --> U4
        A10 --> U4
    end

    %% Làn 3: Hệ thống Backend
    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        A2 --> B1["ChatRateLimiter: Kiểm tra tần suất"]
        B1 --> B2["IntentClassifier: Nhận diện nhãn QUERY_SPENDING"]
        B2 --> B3["QueryPlannerService: Gọi AI lập kế hoạch"]
        B4["Nhận QueryPlanResponse"] --> B5{"Agentic AI thành công?"}
        B5 -- "Thành công" --> B6["Sử dụng Plan từ AI"]
        B5 -- "Lỗi/Timeout" --> B7["Cơ chế Fallback: planByRules()"]
        
        B6 --> B8["CannedQueryRegistry: Chọn 1 trong 10 hàm nghiệp vụ"]
        B7 --> B8
        
        B8 --> B9["Phân giải mốc thời gian (resolveRange)"]
        B9 --> B10["Gọi DashboardService / AccountsService thực thi SQL"]
        
        B11["Nhận số liệu tính toán từ DB"] --> B12["ChartBuilderService: Dựng Payload đồ họa"]
        B12 --> B13["MascotToneService: Gọi AI sinh lời nhận xét Insight"]
        
        B14["Nhận lời nhận xét từ AI"] --> B15["Lưu ChatMessage vào cơ sở dữ liệu"]
        B15 --> A4
    end

    %% Làn 4: Microservice AI
    subgraph Lane_AI ["🤖 LÀN 4: MICROSERVICE AI (FASTAPI & GEMINI)"]
        B3 --> D1["POST /api/v1/plan-query:<br/>Gemini Function Calling Planner"]
        D1 --> B4

        B13 --> D2["POST /api/v1/generate:<br/>Gemini Persona Insight Generator<br/>(Dựa trên số liệu thực tế + Tông giọng Mascot)"]
        D2 --> B14
    end

    %% Làn 5: Cơ sở dữ liệu
    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        B10 --> E1[("Chạy câu lệnh SQL Aggregate tối ưu:<br/>SUM, COUNT, GROUP BY, DATE_TRUNC<br/>Scoped: userId & walletId")]
        E1 --> B11
        B15 --> E2[("Lưu bản ghi vào bảng chat_messages<br/>(kèm payload_json cấu trúc biểu đồ)")]
    end
```

---

### 2.2. Sơ đồ Tuần tự Chi tiết (End-to-End Master Sequence Diagram)

```mermaid
sequenceDiagram
    autonumber
    actor User as 👤 Người dùng
    participant App as 📱 Flutter App
    participant Gateway as ⚙️ Gateway finora_be
    participant AI as 🤖 finora_ai (FastAPI + Gemini)
    participant DB as 💾 PostgreSQL DB

    User->>App: Gõ: "Tháng này tôi tiêu hết bao nhiêu tiền ăn uống?"
    App->>Gateway: POST /api/v1/chat/messages { walletId, message }
    
    Note over Gateway: 1. Xác thực JWT & Kiểm tra Rate Limit
    Note over Gateway: 2. IntentClassifier -> QUERY_SPENDING

    rect rgb(235, 245, 255)
        Note over Gateway,AI: GIAI ĐOẠN 1: AGENTIC QUERY PLANNING
        Gateway->>AI: POST /api/v1/plan-query { text, categories, today }
        AI->>AI: Gemini LLM phân tích ngữ nghĩa câu hỏi
        AI-->>Gateway: Trả về { function_name: "get_spending_summary", time_range: "THIS_MONTH", category_name: "Ăn uống" }
    end

    rect rgb(240, 255, 240)
        Note over Gateway,DB: GIAI ĐOẠN 2: DETERMINISTIC SQL EXECUTION
        Gateway->>Gateway: CannedQueryRegistry chọn hàm get_spending_summary
        Gateway->>DB: SELECT SUM(amount) FROM transactions WHERE wallet_id = :wId AND category_id = :cId AND date >= :start
        DB-->>Gateway: Kết quả: 4.250.000 VND (Số lượng: 18 giao dịch)
    end

    rect rgb(255, 250, 240)
        Note over Gateway,AI: GIAI ĐOẠN 3: CHART BUILDING & MASCOT INSIGHT
        Gateway->>Gateway: ChartBuilderService dựng thẻ StatCard
        Gateway->>AI: POST /api/v1/generate { mascot: "penny", data: "Chi 4.250.000đ cho Ăn uống tháng 11" }
        AI->>AI: Gemini Persona sinh lời nhận xét theo giọng điệu Penny
        AI-->>Gateway: "Tháng này bạn đã tiêu 4.250.000đ cho Ăn uống, chiếm 45% tổng chi..."
    end

    Gateway->>DB: INSERT INTO chat_messages (role: 'ASSISTANT', type: 'STAT_CARD', payload_json)
    Gateway-->>App: Trả về ChatMessageResponseDto
    App-->>User: Hiển thị Thẻ thống kê trực quan + Bong bóng thoại Mascot Penny
```

---

## 3. ĐẶC TẢ 10 HÀM NGHIỆP VỤ TRUY VẤN (CANNED QUERY REGISTRY)

Hệ thống định nghĩa danh mục **10 hàm nghiệp vụ truy vấn tài chính cốt lõi** (`CannedQueryRegistry`), bao phủ 100% nhu cầu tra cứu thường ngày:

| STT | Tên hàm Canned Query | Mô tả nghiệp vụ | Dạng hiển thị UI (`MessageType`) | Câu hỏi mẫu của người dùng |
| :---: | :--- | :--- | :---: | :--- |
| **1** | `get_spending_summary` | Tổng hợp thu chi, số dư khả dụng và số tiền chi tiêu theo 1 danh mục cụ thể hoặc toàn bộ ví. | `STAT_CARD` / `CHART_PIE` | *"Tháng này tiêu bao nhiêu tiền ăn uống?"*, *"Tổng thu chi tuần qua"* |
| **2** | `get_top_categories` | Bảng xếp hạng Top các danh mục chi tiêu nhiều nhất theo kỳ hạn (kèm số tiền và tỷ lệ phần trăm). | `CHART_BAR` | *"Tôi hay tiêu tiền vào việc gì nhất?"*, *"Top 3 khoản chi lớn nhất tháng này"* |
| **3** | `get_recent_transactions` | Danh sách các khoản thu/chi vừa thực hiện gần nhất, sắp xếp giảm dần theo thời gian. | `TRANSACTION_LIST` | *"Lịch sử giao dịch gần đây"*, *"Vừa chi những khoản gì?"* |
| **4** | `compare_periods` | So sánh đối chiếu thu chi giữa hai chu kỳ (tuần này vs tuần trước, tháng này vs tháng trước) để thấy xu hướng tăng/giảm. | `CHART_BAR` | *"So sánh chi tiêu tuần này với tuần trước"*, *"Tháng này tiêu nhiều hơn tháng trước không?"* |
| **5** | `get_cashflow_savings` | Đánh giá dòng tiền thuần (Thu nhập trừ Chi phí) và tính toán tỷ lệ tiết kiệm (`Savings Rate`). | `STAT_CARD` | *"Dòng tiền của tôi ra sao?"*, *"Tháng này tôi để dành được bao nhiêu % thu nhập?"* |
| **6** | `get_spending_habits` | Phân tích thói quen hành vi: chi nhiều vào thứ mấy trong tuần hoặc khung giờ nào trong ngày. | `CHART_BAR` | *"Tôi hay tiêu tiền vào ngày nào trong tuần?"*, *"Thói quen chi tiêu của tôi"* |
| **7** | `get_rule_50_30_20` | Phân bổ chi tiêu theo quy tắc tài chính vàng: 50% Thiết yếu, 30% Hưởng thụ, 20% Tích lũy. | `CHART_PIE` | *"Cơ cấu chi tiêu 50 30 20 của tôi thế nào?"*, *"Tôi có đang chi quá nhiều cho giải trí không?"* |
| **8** | `get_budget_health` | Đánh giá sức khỏe ngân sách, tỷ lệ đã dùng và tính toán tốc độ đốt tiền (`Burn Rate`) dự báo ngày cạn tiền. | `STAT_CARD` | *"Tình hình ngân sách tháng này"*, *"Tôi có bị vỡ kế hoạch tài chính không?"* |
| **9** | `get_wallet_balances` | Báo cáo số dư khả dụng của từng tài khoản nguồn tiền (Tiền mặt, Vietcombank, Techcombank, MoMo...). | `STAT_CARD` | *"Tôi còn bao nhiêu tiền?"*, *"Số dư tài khoản ngân hàng và ví MoMo"* |
| **10** | `get_debt_summary` | Tổng hợp sổ nợ: Tổng tiền cho bạn bè mượn (phải thu) và tổng nợ vay tín dụng/ngân hàng (phải trả). | `STAT_CARD` | *"Ai đang nợ tiền tôi?"*, *"Sổ nợ hiện tại của tôi thế nào?"* |

---

## 4. QUY TRÌNH XỬ LÝ CHI TIẾT 7 BƯỚC (END-TO-END PIPELINE)

### Bước 1: Tiếp nhận Đa kênh & Tiền xử lý (Multi-modal Ingestion)
* **Kênh văn bản (Text)**: Chuẩn hóa khoảng trắng, loại bỏ ký tự lạ.
* **Kênh giọng nói (Voice)**: Nhận file `.m4a` / `.wav`, upload Cloudinary `/audio`, chạy mô hình **PhoWhisper / Gemini Audio** để lấy văn bản có dấu.
* **Kiểm tra Rate Limit**: Áp dụng giới hạn tối đa 15 yêu cầu / phút để bảo vệ hệ thống.

### Bước 2: Phân loại Ý định Tổng quát (Intent Classification)
* Mô hình **PhoBERT / Rule Matching** phân loại câu hỏi vào nhãn `QUERY_SPENDING` (Độ tin cậy $\ge 0.60$).
* Chuyển tiếp luồng điều khiển vào hàm `handleQuery()`.

### Bước 3: Lập Kế hoạch Truy vấn (Agentic Query Planning)
1. **Ưu tiên 1 (Agentic Tool Calling qua Gemini 2.5 Flash)**:
   - Gửi văn bản người dùng kèm danh sách danh mục hiện có của ví tới `POST /api/v1/plan-query`.
   - AI trả về cấu trúc JSON Pydantic `QueryPlanResponse`:
     ```json
     {
       "function_name": "get_spending_summary",
       "time_range": "THIS_MONTH",
       "category_name": "Ăn uống & Cà phê",
       "limit": 5,
       "direct_question": "Tổng chi tiêu ăn uống tháng 11 là bao nhiêu?",
       "confidence": 0.98
     }
     ```
2. **Cơ chế Fallback an toàn (Rule-based Planning)**:
   - Nếu dịch vụ AI gặp sự cố hoặc timeout $> 3000\text{ms}$, hệ thống dùng bộ từ khóa regex không dấu để ánh xạ ngay vào hàm phù hợp (VD: từ khóa *"nợ"*, *"mượn"* $\rightarrow$ `get_debt_summary`; *"so sánh"* $\rightarrow$ `compare_periods`).

### Bước 4: Thực thi Truy vấn Cơ sở dữ liệu (Deterministic SQL Execution)
* Chuyển đổi `time_range` (`THIS_MONTH`, `LAST_WEEK`, `TODAY`...) thành mốc thời gian ISO chính xác (`from_date`, `to_date`).
* Thực thi câu lệnh SQL trực tiếp trong PostgreSQL:
  ```sql
  SELECT c.name as category_name, c.color, c.icon, SUM(t.amount) as total_amount, COUNT(t.id) as tx_count
  FROM transactions t
  JOIN categories c ON t.category_id = c.id
  WHERE t.wallet_id = $1 
    AND t.created_by = $2 
    AND t.type = 'EXPENSE'
    AND t.transaction_date >= $3 AND t.transaction_date <= $4
  GROUP BY c.id, c.name, c.color, c.icon
  ORDER BY total_amount DESC;
  ```
* **Đặc điểm tối ưu**: Toàn bộ tính toán diễn ra tại Database Engine, **không kéo toàn bộ danh sách giao dịch thô về bộ nhớ backend**, đảm bảo tốc độ phản hồi $< 50\text{ms}$.

### Bước 5: Trực quan hóa Dữ liệu (Chart & UI Card Building)
* `ChartBuilderService` chuyển đổi số liệu thô thành cấu trúc dữ liệu đồ họa trực quan:
  - Tỷ trọng phần trăm ($\%$) cho từng lát cắt của Pie Chart.
  - Cột giá trị cho Bar Chart.
  - Thẻ thống kê Stat Card kèm icon và mã màu FinTech.

### Bước 6: Cá nhân hóa Nhận xét & Lời khuyên (Mascot Persona Tone)
* Đưa số liệu thực tế đã tính toán chính xác vào prompt sinh nhận xét:
  - Cung cấp bối cảnh: Mốc thời gian, số tiền thực tế, tỷ lệ ngân sách.
  - Cung cấp phong cách giọng điệu của Mascot hiện tại (Thấu cảm, Nghiêm khắc, Hài hước Gen Z).
* LLM sinh ra lời khuyên tài chính sắc sảo, ngắn gọn (2-3 câu).

### Bước 7: Lưu trữ & Phản hồi Phía Client (Persistence & Rendering)
* Lưu trữ tin nhắn `ASSISTANT` vào bảng `chat_messages` kèm trường `payload_json`.
* Trả về ứng dụng Mobile Flutter để vẽ biểu đồ động và hiển thị bong bóng chat đồng bộ cùng Linh vật.

---

## 5. CÁ NHÂN HÓA LỜI KHUYÊN & GIỌNG ĐIỆU LINH VẬT (MASCOT PERSONA TONE)

Lời thoại tư vấn của AI tự động điều chỉnh 100% theo **Linh vật hiện tại của người dùng**:

| Cấp bậc Linh vật | Tên Mascot | Bậc Tài sản Ròng | Phong cách phản hồi tư vấn tài chính |
| :---: | :---: | :---: | :--- |
| **Bậc 1** | **Ash** (Cục than nhỏ) | $< 0\text{ VND}$ (Đang nợ) | Thấu cảm sâu sắc, không phán xét, động viên tinh thần và hướng dẫn các bước trả nợ nhỏ nhất. |
| **Bậc 2** | **Penny** (Hamster nhặt xu) | $0 - 5.000.000\text{ VND}$ | Dễ thương, cổ vũ từng khoản tích lũy nhỏ, nhắc nhở tránh tiêu vặt lắt nhắt làm thâm hụt tiền ăn sáng. |
| **Bậc 3** | **Sage** (Cú thông thái) | $5.000.000 - 20.000.000\text{ VND}$ | Điềm đạm, nhấn mạnh tính kỷ luật, tư vấn lập ngân sách chuẩn chỉnh và quỹ dự phòng khẩn cấp. |
| **Bậc 4** | **Nora** (Mèo chiêu tài) | $20.000.000 - 100.000.000\text{ VND}$ | Năng động, thông minh, tối ưu hóa dòng tiền và hướng dẫn phân bổ tài sản thông minh. |
| **Bậc 5** | **Jade** (Rồng ngọc bích) | $100.000.000 - 500.000.000\text{ VND}$ | Tinh tế, sang trọng, tập trung vào tăng trưởng bền vững và bảo vệ tài sản lâu dài. |
| **Bậc 6** | **Ruby** (Phượng hoàng lửa) | $500.000.000 - 2\text{ Tỷ VND}$ | Quyết đoán, tư duy chiến lược tài chính đỉnh cao và đa dạng hóa danh mục đầu tư. |
| **Bậc 7** | **Midas** (Vua chạm tay hóa vàng) | $> 2\text{ Tỷ VND}$ | Đẳng cấp tự do tài chính, tư vấn quản trị tài sản quy mô lớn và tạo dựng giá trị di sản. |

---

## 6. ĐẶC TẢ HỢP ĐỒNG API & CẤU TRÚC DỮ LIỆU ĐỒ HỌA TRỰC QUAN

### 6.1. Endpoint Tra cứu: `POST /api/v1/chat/messages`

#### Request Payload
```json
{
  "walletId": "a1111111-1111-4111-a111-111111111111",
  "message": "Tháng này tôi tiêu nhiều tiền vào việc gì nhất?"
}
```

#### Response Payload (`CHART_BAR` Payload)
```json
{
  "statusCode": 200,
  "message": "Phân tích tài chính thành công",
  "data": {
    "id": "msg-88888888-4444-4444-aaaa-bbbbbbbbbbbb",
    "role": "ASSISTANT",
    "messageType": "CHART_BAR",
    "textContent": "Trong tháng 11, khoản chi lớn nhất của bạn là Hóa đơn & Tiện ích (10.500.000 ₫), tiếp theo là Ăn uống (4.250.000 ₫) và Mua sắm (3.100.000 ₫). Hãy chú ý cân đối chi tiêu sinh hoạt nhé!",
    "mascot": "penny",
    "payloadJson": {
      "chartType": "bar",
      "title": "Top danh mục chi tiêu tháng 11/2026",
      "timeRange": "THIS_MONTH",
      "currency": "VND",
      "totalSpent": 17850000,
      "items": [
        {
          "name": "Hóa đơn & Tiện ích",
          "amount": 10500000,
          "percentage": 58.82,
          "color": "#8B5CF6",
          "icon": "flash-outline"
        },
        {
          "name": "Ăn uống & Cà phê",
          "amount": 4250000,
          "percentage": 23.81,
          "color": "#F59E0B",
          "icon": "fast-food-outline"
        },
        {
          "name": "Mua sắm & Đồ dùng",
          "amount": 3100000,
          "percentage": 17.37,
          "color": "#EC4899",
          "icon": "cart-outline"
        }
      ]
    },
    "createdAt": "2026-11-27T18:00:00.000Z"
  }
}
```

---

## 7. CƠ CHẾ CHỊU LỖI, BẢO MẬT & TỐI ƯU HIỆU NĂNG

1. **Tuyệt đối Chống SQL Injection (Zero Vulnerability)**:
   - Các câu truy vấn trong `CannedQueryRegistry` đều sử dụng câu lệnh tham số hóa chuẩn của TypeORM (`QueryBuilder` / `parameters binding`).
   - Tham số đầu vào từ AI (`categoryName`, `timeRange`, `limit`) được validate và sanitize nghiêm ngặt trước khi truyền vào truy vấn.
2. **Cô lập Dữ liệu Đa người dùng (Multi-tenant Strict Isolation)**:
   - Mọi câu lệnh SQL **bắt buộc** phải kẹp điều kiện `WHERE created_by = :userId AND wallet_id = :walletId`.
   - Người dùng không bao giờ có thể truy vấn số liệu thuộc về ví hoặc tài khoản của người khác.
3. **Cơ chế Fallback 2 Lớp khi AI gặp sự cố**:
   - **Lớp 1 (Planning Fallback)**: Nếu endpoint `POST /plan-query` của microservice AI bị timeout $> 3$ giây, hệ thống tự động chuyển sang phân tích từ khóa bằng bộ quy tắc `planByRules()` nội bộ.
   - **Lớp 2 (Insight Fallback)**: Nếu endpoint sinh lời khuyên `POST /generate` gặp sự cố, hệ thống sử dụng kho câu thoại mẫu (`MASCOT_VOICES`) để sinh nhận xét thay thế mà không làm đứt đoạn cuộc hội thoại.

---

## 8. QUY CHUẨN TRẢI NGHIỆM GIAO DIỆN (UI/UX GUIDELINES)

Tuân thủ nghiêm ngặt theo Hướng dẫn Thiết kế FINORA ([`GEMINI.md`](file:///f:/Project/FINORA/GEMINI.md)):
1. **Trực quan hóa Biểu đồ (Interactive Visuals)**:
   - Biểu đồ tròn (`ChatPieChartCard`) và Biểu đồ cột (`ChatBarChartCard`) hỗ trợ thao tác chạm tương tác (chạm vào một cột để xem số tiền chi tiết).
   - Thẻ thống kê (`ChatStatCard`) làm nổi bật số tiền lớn với định dạng tiền tệ Việt Nam (`4.250.000 ₫`).
2. **Đồng bộ Linh vật Tuyệt đối (100% Mascot Synchronicity)**:
   - Avatar hiển thị bên cạnh bong bóng chat của AI **bắt buộc đồng bộ hoàn toàn với Linh vật hiện tại** (`mascot.id` - Penny, Nora, Jade...).
   - Không được để xảy ra tình trạng Header hiển thị Penny nhưng Avatar trong bong bóng chat lại hiển thị Nora.
3. **Hỗ trợ Toàn diện Light Mode & Dark Mode**:
   - Thẻ biểu đồ sử dụng nền `AppColors.darkSurface` (`#1E293B`) trong Dark Mode và `Colors.white` trong Light Mode.
   - Viền thẻ thanh mảnh tinh tế (`1.5px`), bo góc chuẩn FinTech **16px - 18px**.
