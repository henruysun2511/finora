# SƠ ĐỒ LUỒNG AI TỔNG THỂ HỆ THỐNG FINORA (END-TO-END AI PIPELINE)

> **Tài liệu đặc tả kiến trúc & quy trình nghiệp vụ AI toàn diện**  
> **Phiên bản:** 2.0 (Production Architecture)  
> **Áp dụng cho:** `finora_mb` (Flutter Mobile & Web) ⇄ `finora_be` (NestJS) ⇄ Database (PostgreSQL TypeORM) ⇄ Cloudinary / Google GenAI

---

## 1. Sơ Đồ Kiến Trúc & Luồng Xử Lý Toàn Diện (Master Architecture Flowchart)

```mermaid
flowchart TD
    %% Khởi tạo các nhóm (Subgraphs)
    subgraph ClientLayer["1. CLIENT / USER INTERACTION (Flutter finora_mb)"]
        U["Người dùng"] -->|"Văn bản (Chat Text)"| InText["Tin nhắn Text"]
        U -->|"Ghi âm Giọng nói"| InVoice["Tệp Âm thanh (WebM / M4A)"]
        U -->|"Chụp / Chọn Hóa đơn"| InReceipt["Ảnh Hóa đơn (JPG / PNG)"]
    end

    subgraph GatewayLayer["2. API GATEWAY & PRE-PROCESSING (NestJS Backend)"]
        InText -->|"POST /api/v1/chat/messages"| CtrlText["AiChatController"]
        InVoice -->|"POST /api/v1/chat/messages/media"| CtrlMedia["AiChatController (Multipart)"]
        InReceipt -->|"POST /api/v1/chat/messages/media"| CtrlMedia

        CtrlMedia -->|"Audio Stream"| STT["Speech-to-Text (PhoWhisper)"]
        CtrlMedia -->|"Image Stream"| OCR["OCR Engine (VietOCR / Gemini Vision)"]
        
        STT -->|"Văn bản chuyển hóa"| TextNormalizer["Text Normalizer & Rate Limiter"]
        OCR -->|"Bóc tách Text hóa đơn"| TextNormalizer
        CtrlText -->|"Trực tiếp"| TextNormalizer
        
        TextNormalizer --> AuthRate["Kiểm tra Quyền ví & Rate Limit (30 req/min)"]
        AuthRate --> LoadCtx["Nạp Context: Tài khoản, Danh mục, Lịch sử chat & Mascot Persona"]
    end

    subgraph IntentEngine["3. INTENT CLASSIFICATION ENGINE"]
        LoadCtx --> IntentCheck{"Phân loại Ý định (PhoBERT / Rule-based)"}
        
        IntentCheck -->|"Độ tin cậy cao: Ghi chép"| BranchAdd["AiIntent.ADD_TRANSACTION"]
        IntentCheck -->|"Độ tin cậy cao: Tra cứu số liệu"| BranchQuery["AiIntent.QUERY_SPENDING"]
        IntentCheck -->|"Hỏi đáp / Trò chuyện"| BranchChitChat["AiIntent.CHITCHAT"]
        IntentCheck -->|"Ngoài phạm vi tài chính"| BranchOut["AiIntent.OUT_OF_SCOPE"]
        IntentCheck -->|"Độ tin cậy thấp / Mơ hồ"| BranchUnclear["AiIntent.INTENT_UNCLEAR"]
    end

    subgraph ExecutionEngines["4. SPECIALIZED AI PROCESSING ENGINES"]
        %% Nhánh 1: Ghi chép
        subgraph SubDraft["Nhánh Ghi Chép Thông Minh"]
            BranchAdd --> DraftSvc["TransactionDraftService"]
            DraftSvc --> AmountExtractor["Bóc tách số tiền (k, tr, ngàn, triệu)"]
            DraftSvc --> CatClassifier["CategoryClassifierService (Keyword & ML)"]
            DraftSvc --> AccResolver["AccountResolver (Ví tiền mặt, VCB, MoMo...)"]
            AmountExtractor & CatClassifier & AccResolver --> CreatePending["Tạo PendingAction (Hết hạn 15 phút)"]
            CreatePending --> CardPayload["Đóng gói thẻ giao dịch nháp (Card Payload)"]
        end

        %% Nhánh 2: Truy vấn số liệu
        subgraph SubQuery["Nhánh Phân Tích & Biểu Đồ (Canned Queries)"]
            BranchQuery --> QueryPlanner["QueryPlannerService"]
            QueryPlanner --> SafeRegistry["CannedQueryRegistry (10 hàm an toàn)"]
            SafeRegistry --> DashSQL["DashboardService (Truy vấn SQL tối ưu)"]
            DashSQL --> ChartBuild["ChartBuilderService (Pie, Bar, Stat, Heatmap)"]
            ChartBuild --> ChartPayload["Đóng gói Dữ liệu Biểu đồ"]
        end

        %% Nhánh 3, 4, 5: Thoại & Persona
        subgraph SubMascot["Nhánh Giọng điệu Mascot & Persona (Gemini 2.5 Flash)"]
            BranchChitChat --> MascotTone["MascotToneService & AdviceService"]
            BranchOut --> OutScopeTone["Từ chối khéo léo & định hướng tài chính"]
            BranchUnclear --> ClarifyGen["Tạo câu hỏi làm rõ + Nút gợi ý (Clarify Actions)"]
            MascotTone & OutScopeTone & ClarifyGen --> MascotTextPayload["Lời thoại theo 7 Mascot Persona"]
        end
    end

    subgraph StorageLayer["5. PERSISTENCE & DATABASE (PostgreSQL TypeORM)"]
        CardPayload --> SavePendingDB[(Bảng pending_actions)]
        SavePendingDB --> LogMsg1[(Bảng chat_messages)]
        ChartPayload --> LogMsg2[(Bảng chat_messages)]
        MascotTextPayload --> LogMsg3[(Bảng chat_messages)]
    end

    subgraph ResponseLayer["6. RESPONSE DELIVERY & CLIENT RENDERING"]
        LogMsg1 -->|"Thẻ xác nhận tương tác"| Resp1["Render Transaction Draft Card"]
        LogMsg2 -->|"Biểu đồ trực quan"| Resp2["Render FL Chart (Tròn / Cột / Thống kê)"]
        LogMsg3 -->|"Tin nhắn Mascot"| Resp3["Render Bong bóng Chat & Quick Action Chips"]
    end

    Resp1 & Resp2 & Resp3 --> U
```

---

## 2. Luồng Vòng Đời Giao Dịch Nháp (Transaction Draft & Confirmation Lifecycle)

Khác với các ứng dụng thông thường tự ý trừ tiền ngay khi AI đoán, FINORA áp dụng cơ chế **Human-in-the-loop** thông qua thực thể `PendingAction` để đảm bảo độ chính xác 100%:

```mermaid
sequenceDiagram
    autonumber
    actor User as Người dùng (Client)
    participant ChatUI as Giao diện AI Chat (Flutter)
    participant BE as Backend (AiChatService)
    participant NLP as Bóc tách thực thể (DraftService)
    participant DB as Cơ sở dữ liệu (PostgreSQL)
    participant TxMod as Phân hệ Giao dịch (TransactionsModule)

    User->>ChatUI: Nhập: "Ăn trưa bún chả 45k trả bằng MoMo"
    ChatUI->>BE: POST /api/v1/chat/messages
    BE->>NLP: Bóc tách text (amount: 45000, cat: Ăn uống, acc: MoMo)
    NLP-->>BE: Kết quả dự thảo hợp lệ
    BE->>DB: INSERT pending_actions (status: PENDING, TTL: 15 mins)
    BE->>DB: INSERT chat_messages (messageType: TRANSACTION_DRAFT)
    BE-->>ChatUI: Phản hồi thẻ dự thảo (PendingAction Card)
    ChatUI-->>User: Hiển thị Thẻ giao dịch với 3 nút: [Xác nhận] [Sửa] [Hủy]

    alt Người dùng ấn [Xác nhận]
        User->>ChatUI: Chạm nút [Xác nhận]
        ChatUI->>BE: POST /api/v1/chat/actions/execute (decision: CONFIRM)
        BE->>DB: Kiểm tra PendingAction còn hạn & chưa xử lý
        BE->>TxMod: Tạo giao dịch chính thức (TransactionsService.create)
        TxMod->>DB: INSERT transactions & trừ số dư ví MoMo
        BE->>DB: UPDATE pending_actions (status: CONFIRMED)
        BE-->>ChatUI: Thông báo thành công + Cập nhật trạng thái thẻ đã lưu
    else Người dùng ấn [Chỉnh sửa]
        User->>ChatUI: Chạm nút [Chỉnh sửa]
        ChatUI-->>User: Mở BottomSheet chỉnh số tiền/danh mục/tài khoản
        User->>ChatUI: Lưu thay đổi
        ChatUI->>BE: POST /api/v1/chat/actions/execute (decision: CONFIRM, dtoOverride: {...})
        BE->>TxMod: Tạo giao dịch theo dữ liệu đã chỉnh sửa
    else Người dùng ấn [Hủy] hoặc Hết hạn 15 phút
        User->>ChatUI: Chạm [Hủy bỏ]
        ChatUI->>BE: POST /api/v1/chat/actions/execute (decision: REJECT)
        BE->>DB: UPDATE pending_actions (status: REJECTED)
        BE-->>ChatUI: Vô hiệu hóa thẻ, không trừ tiền
    end
```

---

## 3. Luồng Truy Vấn Phân Tích Số Liệu (Safe Canned Query Engine)

Để ngăn ngừa AI ảo giác (Hallucination) về số dư và dữ liệu tài chính, FINORA sử dụng mô hình **Canned Function Calling**: AI chỉ lập kế hoạch chọn hàm (`QueryPlanner`), còn tính toán và tổng hợp dữ liệu thực tế do `DashboardService` đảm nhiệm 100% qua SQL:

```mermaid
flowchart LR
    UserQuery["'Tháng này tôi tiêu hết bao nhiêu tiền?'"] --> Planner["QueryPlannerService"]
    
    Planner --> MatchFn{"Xác định Hàm & Tham số"}
    
    MatchFn -->|"GET_SPENDING_SUMMARY"| F1["Tổng thu chi & Biểu đồ tròn"]
    MatchFn -->|"GET_TOP_CATEGORIES"| F2["Top danh mục tiêu nhiều nhất"]
    MatchFn -->|"GET_WALLET_BALANCES"| F3["Số dư tài khoản & Tổng tài sản"]
    MatchFn -->|"COMPARE_PERIODS"| F4["So sánh tháng này vs tháng trước"]
    MatchFn -->|"GET_BUDGET_HEALTH"| F5["Tốc độ tiêu tiền & Ngày cạn ví"]
    MatchFn -->|"GET_RULE_50_30_20"| F6["Phân tích 50/30/20"]
    MatchFn -->|"GET_SPENDING_HABITS"| F7["Heatmap thứ & Khung giờ tiêu tiền"]
    MatchFn -->|"GET_DEBT_SUMMARY"| F8["Sổ nợ (Phải thu / Phải trả)"]
    MatchFn -->|"GET_CASHFLOW_SAVINGS"| F9["Dòng tiền thuần & % Tiết kiệm"]
    
    F1 & F2 & F3 & F4 & F5 & F6 & F7 & F8 & F9 --> SQL["DashboardService (SQL Aggregations)"]
    SQL --> ChartBuilder["ChartBuilderService"]
    ChartBuilder --> FormatData["Đóng gói Chart Payload"]
    FormatData --> Tone["MascotToneService (Thêm lời bình theo tính cách)"]
    Tone --> ClientRender["Client: FL Chart + Nhận xét Mascot"]
```

---

## 4. Chi Tiết 5 Nhánh Xử Lý Ý Định (Intent Branches Specification)

| Nhánh Ý định (`AiIntent`) | Cơ chế Nhận diện | Xử lý Backend | Dạng Phản hồi Client (`messageType`) |
| :--- | :--- | :--- | :--- |
| **1. `ADD_TRANSACTION`** | PhoBERT NLP + Regex bóc tách số tiền & từ khóa tài khoản | `TransactionDraftService` tạo thực thể `PendingAction` | `TRANSACTION_DRAFT` (Thẻ tương tác có nút Xác nhận / Sửa / Hủy) |
| **2. `QUERY_SPENDING`** | PhoBERT NLP + Từ khóa thời gian / danh mục / số dư | `QueryPlannerService` gọi 1 trong 10 hàm `CannedQueryRegistry` | `CHART` (Kèm payload biểu đồ tròn, cột, heatmap, stat card) |
| **3. `CHITCHAT` / `ADVICE`** | Nhận diện câu chào hỏi, hỏi mẹo tiết kiệm, quyết định mua | `MascotToneService` & `MascotAdviceService` (Gemini 2.5 Flash) | `TEXT` (Lời thoại chuẩn giọng điệu của Mascot đang chọn) |
| **4. `OUT_OF_SCOPE`** | Nhận diện câu hỏi không liên quan (thời tiết, lập trình, tin tức...) | `OutScopeHandler` từ chối lịch thiệp theo tính cách Mascot | `TEXT` (Từ chối khéo và hướng về quản lý tài chính) |
| **5. `INTENT_UNCLEAR`** | Confidence < ngưỡng (0.7) hoặc câu nói cụt ngủn ("tiền bạc") | Tạo câu hỏi làm rõ + sinh mảng `clarifyActions` | `QUICK_ACTIONS` (Kèm các chip lựa chọn để người dùng bấm ngay) |

---

## 5. Bảng Tính Cách 7 Linh Vật Tài Chính (Mascot Persona System)

Mọi lời thoại sinh ra từ AI đều đi qua `MascotToneService` và áp dụng prompt cá nhân hóa theo từng Mascot:

```
[Ash] (Khởi đầu)      : Thân thiện, gần gũi, khích lệ người mới làm quen với quản lý tài chính.
[Penny] (Tiết kiệm)   : Cẩn thận, chi tiết, hay nhắc nhở về các khoản chi tiêu lặt vặt.
[Sage] (Cân bằng)     : Điềm tĩnh, phân tích logic, hướng tới sự ổn định lâu dài.
[Nora] (Mặc định)     : Tươi vui, thông minh, phong cách FinTech hiện đại, linh hoạt.
[Jade] (Đầu tư)       : Thực tế, sắc sảo, tập trung vào tăng trưởng dòng tiền và tài sản.
[Ruby] (Hưởng thụ)    : Sang trọng, cân bằng giữa hưởng thụ cuộc sống và duy trì ngân sách.
[Bellingham] (Thịnh vượng) : Đẳng cấp, tầm nhìn tài chính tự do, cố vấn chiến lược.
```

---

## 6. Cơ Chế Bảo Vệ & An Toàn Dữ Liệu (Safety & Fault-Tolerance)

> [!IMPORTANT]
> 1. **Zero-Hallucination Balance**: AI không bao giờ tự bịa ra số dư. Mọi số liệu số dư, tổng chi tiêu, tỷ lệ phần trăm đều được tính toán bằng SQL từ `DashboardService`.
> 2. **Transaction Double-Check**: Không một khoản tiền nào bị trừ hoặc ghi nhận vào ví nếu người dùng chưa bấm nút **"Xác nhận"** trên thẻ dự thảo.
> 3. **Rate Limiting**: Giới hạn tối đa **30 lượt tương tác / phút / người dùng** để chống spam và bảo vệ tài nguyên máy chủ.
> 4. **Graceful Degradation**: Khi model PhoBERT hoặc OCR bên thứ 3 quá tải, hệ thống tự động fallback sang bộ phân loại quy tắc (Rule-based Regex) và cho phép người dùng nhập thủ công mà không gián đoạn ứng dụng.

