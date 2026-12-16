# TỔNG HỢP BIỂU ĐỒ HOẠT ĐỘNG (ACTIVITY DIAGRAM) CÁC QUY TRÌNH NGHIỆP VỤ AI

> **Tài liệu đặc tả phân tích & thiết kế quy trình nghiệp vụ hệ thống FINORA**  
> **Chuyên mục:** 3.1. Thiết kế quy trình nghiệp vụ cốt lõi  
> **Phiên bản:** 2.0 (Chuẩn UML Activity Diagram có phân làn - Swimlanes)  
> **Các làn bơi (Actors/Swimlanes):**
> 1. `User` (Người dùng)
> 2. `Mobile App` (Ứng dụng Flutter)
> 3. `Backend System` (NestJS Services)
> 4. `AI Service` (FastAPI + Google Gemini LLM)
> 5. `Database` (PostgreSQL)

---

## MỤC LỤC
1. [3.1.1. Quy trình tiếp nhận, tiền xử lý và phân loại ý định người dùng bằng AI](#311-quy-trình-tiếp-nhận-tiền-xử-lý-và-phân-loại-ý-định-người-dùng-bằng-ai)
2. [3.1.2. Quy trình ghi nhận giao dịch tài chính đa phương thức bằng AI](#312-quy-trình-ghi-nhận-giao-dịch-tài-chính-đa-phương-thức-bằng-ai)
3. [3.1.3. Quy trình truy vấn, phân tích và trực quan hóa dữ liệu tài chính bằng AI](#313-quy-trình-truy-vấn-phân-tích-và-trực-quan-hóa-dữ-liệu-tài-chính-bằng-ai)
4. [3.1.4. Quy trình tư vấn tài chính cá nhân hóa và quản lý linh vật (Mascot Persona)](#314-quy-trình-tư-vấn-tài-chính-cá-nhân-hóa-và-quản-lý-linh-vật-mascot-persona)
5. [3.1.5. Quy trình bóc tách SMS và Notification ngân hàng bằng AI](#315-quy-trình-bóc-tách-sms-và-notification-ngân-hàng-bằng-ai)

---

## 3.1.1. QUY TRÌNH TIẾP NHẬN, TIỀN XỬ LÝ VÀ PHÂN LOẠI Ý ĐỊNH NGƯỜI DÙNG BẰNG AI

### 1. Mục tiêu và Phạm vi
Quy trình này chịu trách nhiệm:
- Tiếp nhận các định dạng đầu vào không đồng nhất từ người dùng (Văn bản thuần túy, Giọng nói ghi âm qua micro, Hình ảnh hóa đơn bán lẻ chụp từ camera/thư viện).
- Kiểm soát tần suất yêu cầu (Rate Limiting) và lưu trữ phương tiện an toàn trên điện toán đám mây (Cloudinary).
- Tiền xử lý chuyển đổi âm thanh thành văn bản (Speech-to-Text) và đọc chữ trên ảnh (OCR).
- Nhận diện ý định cốt lõi của người dùng (`Intent Classification`) để phân phối chính xác vào các nhánh nghiệp vụ chuyên biệt.

### 2. Các làn bơi tham gia (Swimlanes)
- **Làn 1: Người dùng (User):** Thực hiện thao tác nhập liệu, bấm nói hoặc chụp ảnh.
- **Làn 2: Ứng dụng di động (Mobile App - Flutter):** Thu thập dữ liệu phần cứng, validate cơ bản phía client và gửi yêu cầu API.
- **Làn 3: Hệ thống Backend (finora_be - NestJS):** Kiểm tra giới hạn tần suất, quản lý ngữ cảnh ví, điều phối lưu trữ và định tuyến luồng.
- **Làn 4: Dịch vụ AI (finora_ai - FastAPI & Gemini):** Thực thi mô hình Speech-to-Text, OCR và phân loại ý định tiếng Việt.
- **Làn 5: Cơ sở dữ liệu (PostgreSQL):** Lưu vết tin nhắn của người dùng phục vụ lịch sử hội thoại.

---

### 3. Biểu đồ hoạt động UML (Activity Diagram with Swimlanes)

```mermaid
flowchart TD
    %% Định nghĩa các làn bơi bằng Subgraph
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        A1(["Bắt đầu"]) --> A2["Chọn phương thức nhập liệu:<br/>(Gõ text / Bấm giữ micro / Chụp ảnh hóa đơn)"]
        A2 --> A3["Thực hiện gửi yêu cầu"]
    end

    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        A3 --> B1["Đóng gói Payload:<br/>Text / Audio File / Image File"]
        B1 --> B2["Gửi HTTP POST tới Gateway:<br/>/api/v1/chat/message hoặc /chat/media"]
        B3_Err["Hiển thị thông báo lỗi lên màn hình"] --> B4_End(["Kết thúc"])
        B5_Route["Chuyển tiếp sang nhánh nghiệp vụ tương ứng"] --> B6_End(["Kết thúc 3.1.1"])
    end

    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        B2 --> C1{"Kiểm tra Rate Limiter<br/>(ChatRateLimiter)?"}
        C1 -- "Vượt quá tần suất" --> C1_Err["Trả lỗi 429 Too Many Requests"]
        C1_Err --> B3_Err

        C1 -- "Hợp lệ" --> C2{"Kiểm tra định dạng<br/>yêu cầu?"}
        
        %% Xử lý Voice
        C2 -- "Giọng nói (Audio)" --> C3["Kiểm tra kích thước (<=10MB)<br/>& Upload file lên Cloudinary /audio"]
        C3 --> C4["Gửi Audio buffer sang AI Service"]
        
        %% Xử lý Image
        C2 -- "Ảnh hóa đơn (Image)" --> C5["Kiểm tra kích thước (<=5MB)<br/>& Upload file lên Cloudinary /receipts"]
        C5 --> C6["Gửi Image buffer sang AI Service"]
        
        %% Xử lý Text
        C2 -- "Văn bản (Text)" --> C7["Chuẩn hóa chuỗi tiếng Việt:<br/>Loại bỏ ký tự lạ, trim khoảng trắng"]

        %% Sau khi có text
        C8["Tiếp nhận Text hoàn chỉnh"] --> C9{"Có cờ ép ý định<br/>(intentOverride)?"}
        C9 -- "Có" --> C10["Gán Intent theo Override<br/>Confidence = 1.0"]
        C9 -- "Không" --> C11["Gửi Text sang AI Service để phân loại"]

        C12["Tiếp nhận kết quả phân loại Intent"] --> C13{"Confidence >= 0.60?"}
        C13 -- "Không" --> C14["Gán Intent = UNCLEAR"]
        C13 -- "Có" --> C15["Gán Intent theo kết quả AI"]

        C16["Lưu tin nhắn USER vào DB"]
    end

    subgraph Lane_AI ["🤖 LÀN 4: DỊCH VỤ AI (FASTAPI & GEMINI)"]
        %% STT
        C4 --> D1["SpeechToTextService:<br/>Gemini Audio Transcription"]
        D1 --> D2{"Chuyển đổi âm thanh<br/>thành công?"}
        D2 -- "Thất bại/Không rõ" --> D2_Err["Ném lỗi 422: Không thể nhận diện giọng nói"]
        D2 -- "Thành công" --> D3["Trả về transcript tiếng Việt"]
        
        %% OCR
        C6 --> D4["OcrService:<br/>Gemini Vision / VietOCR Unified"]
        D4 --> D5{"Nhận diện ký tự<br/>thành công?"}
        D5 -- "Không có chữ" --> D5_Err["Ném lỗi 422: Ảnh không có nội dung chữ"]
        D5 -- "Thành công" --> D6["Trả về OCR Text"]

        %% Intent
        C11 --> D7["IntentClassifierService:<br/>PhoBERT / Rule Matching Engine"]
        D7 --> D8["Dự đoán nhãn & độ tin cậy:<br/>- ADD_TRANSACTION<br/>- QUERY_SPENDING<br/>- CHITCHAT<br/>- OUT_OF_SCOPE"]
        D8 --> D9["Trả về { intent, confidence }"]
    end

    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        C16 --> E1[("Ghi bản ghi vào bảng<br/>chat_messages:<br/>- role: 'USER'<br/>- textContent<br/>- payloadJson")]
    end

    %% Kết nối liên làn
    D2_Err --> B3_Err
    D5_Err --> B3_Err
    D3 --> C8
    D6 --> C8
    C7 --> C8
    C10 --> C16
    D9 --> C12
    C14 --> C16
    C15 --> C16
    E1 --> B5_Route

    %% Style
    classDef startEnd fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px;
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px;
    classDef errorNode fill:#ffcdd2,stroke:#c62828,stroke-width:2px;
    class A1,B4_End,B6_End startEnd;
    class C1,C2,C9,C13,D2,D5 decision;
    class C1_Err,D2_Err,D5_Err,B3_Err errorNode;
```

---

## 3.1.2. QUY TRÌNH GHI NHẬN GIAO DỊCH TÀI CHÍNH ĐA PHƯƠNG THỨC BẰNG AI

### 1. Mục tiêu và Phạm vi
Quy trình này giải quyết bài toán:
- Nhận diện các thành phần của một giao dịch từ câu nói tự nhiên hoặc hóa đơn (`amount`, `transaction_type`, `date`, `category`, `account`, `note`, `merchant`).
- **Nguyên tắc an toàn tài chính (Safety First):** Không bao giờ tự ý ghi sổ kế toán ngay lập tức. Hệ thống khởi tạo một **PendingAction (Giao dịch chờ duyệt)** có thời hạn 15 phút và hiển thị thẻ Preview để người dùng kiểm tra.
- Khi người dùng bấm **[Xác nhận]** hoặc **[Lưu sau chỉnh sửa]**: Hệ thống chính thức ghi vào cơ sở dữ liệu, trừ/cộng số dư tài khoản, đối soát hạn mức ngân sách tháng và kích hoạt lời khuyên thông minh từ Mascot.

### 2. Các làn bơi tham gia (Swimlanes)
- **User:** Kiểm tra thông tin preview, quyết định bấm Xác nhận, Sửa lại hoặc Hủy bỏ.
- **Mobile App:** Render thẻ tương tác UI xác nhận giao dịch; gửi lệnh confirm/edit/reject.
- **Backend System:** `TransactionDraftService`, `CategoryClassifierService`, `WalletsService`, `TransactionsService`, `BudgetsService`, `MascotAdviceService`.
- **AI Service:** `GeminiClient` bóc tách giao dịch tự nhiên (`/extract-transaction` và `/extract-receipt`).
- **Database:** Bảng `pending_actions`, `transactions`, `accounts`, `budgets`.

---

### 3. Biểu đồ hoạt động UML (Activity Diagram with Swimlanes)

```mermaid
flowchart TD
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        U_Start(["Bắt đầu"]) --> U_Wait["Nhận thẻ Preview giao dịch trên màn hình"]
        U_Wait --> U_Choose{"Người dùng tương tác thế nào?"}
        U_Choose -- "1. Bấm [Xác nhận]" --> U_Confirm["Gửi lệnh xác nhận giao dịch"]
        U_Choose -- "2. Bấm [Chỉnh sửa]" --> U_Edit["Mở Modal: Điều chỉnh số tiền/danh mục/ví rồi bấm Lưu"]
        U_Choose -- "3. Bấm [Hủy bỏ]" --> U_Reject["Gửi lệnh từ chối giao dịch"]
        U_Choose -- "4. Không tương tác > 15 phút" --> U_Timeout["Bỏ qua tương tác"]
    end

    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        A_Render["Render Thẻ Preview giao dịch:<br/>- Tên khoản chi, Số tiền, Ngày giờ<br/>- Tên ví, Danh mục được gợi ý<br/>- 3 nút bấm tương tác"]
        A_Render --> U_Wait
        U_Confirm --> A_SendConfirm["Gửi POST /api/v1/chat/actions/:id/confirm"]
        U_Edit --> A_SendConfirm
        U_Reject --> A_SendReject["Gửi POST /api/v1/chat/actions/:id/reject"]
        A_ShowSuccess["Hiển thị thông báo ghi nhận thành công<br/>kèm lời khuyên tài chính từ Mascot"] --> A_End(["Kết thúc"])
        A_ShowCancel["Hiển thị thông báo đã hủy giao dịch"] --> A_End
    end

    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        %% Giai đoạn tạo Draft
        B_DraftIn["Nhận yêu cầu ADD_TRANSACTION"] --> B_CallAI["Gọi Gemini trích xuất thông tin giao dịch"]
        B_RecAI["Nhận kết quả bóc tách từ AI"] --> B_ValAmount{"Có số tiền hợp lệ<br/>(1.000 ₫ <= Amount <= 100 tỷ)?"}
        
        B_ValAmount -- "Không có số tiền" --> B_NeedAmount["Tạo tin nhắn Mascot hỏi lại số tiền<br/>(needAmount template)"]
        B_ValAmount -- "Vượt trần an toàn" --> B_WarnAmount["Tạo tin nhắn cảnh báo số tiền bất thường<br/>(amountTooLarge template)"]
        
        B_ValAmount -- "Hợp lệ" --> B_MatchAcc["Xác định tài khoản thanh toán<br/>(Ưu tiên thẻ được nhắc tới / Ví mặc định)"]
        B_MatchAcc --> B_MatchCat["CategoryClassifierService:<br/>Đối chiếu danh mục chi tiêu trong ví"]
        
        B_MatchCat --> B_CreatePending["Tạo bản ghi PendingAction (Draft)<br/>- toolName: 'draft_transaction'<br/>- status: 'PENDING'<br/>- expiresAt: now + 15 phút"]
        
        B_CreatePending --> B_GenMsg["Tạo tin nhắn Mascot CONFIRMATION_PROMPT<br/>kèm previewPayload"]

        %% Giai đoạn Xử lý Xác nhận
        A_SendConfirm --> B_ProcConfirm{"Kiểm tra trạng thái<br/>PendingAction?"}
        B_ProcConfirm -- "Đã EXPIRED / REJECTED" --> B_ErrExpired["Trả lỗi: Bản nháp đã hết hạn hoặc bị hủy"]
        B_ProcConfirm -- "Hợp lệ (PENDING)" --> B_SaveReal["TransactionsService.create():<br/>Ghi bản ghi giao dịch chính thức"]
        
        B_SaveReal --> B_UpdateAcc["AccountsService.updateBalance():<br/>Cộng thu nhập / Trừ chi phí trong ví"]
        B_UpdateAcc --> B_CheckBudget["BudgetsService.checkProgress():<br/>Tính toán lại tiến độ ngân sách tháng"]
        
        B_CheckBudget --> B_AdviceCheck{"MascotAdviceService:<br/>Kích hoạt lời khuyên?"}
        B_AdviceCheck -- "Vượt hoặc sát ngân sách" --> B_WarnAdv["Sinh lời khuyên cảnh báo thắt chặt chi tiêu"]
        B_AdviceCheck -- "Bình thường" --> B_NormalAdv["Sinh lời xác nhận giao dịch vui vẻ"]

        %% Giai đoạn Hủy
        A_SendReject --> B_ProcReject["Đánh dấu PendingAction = 'REJECTED'"]

        %% Scheduler quét hết hạn
        B_Cron["Cron Job định kỳ (Schedulers)"] --> B_ScanExpire["Quét các PendingAction có expiresAt < now"]
        B_ScanExpire --> B_MarkExpire["Cập nhật status = 'EXPIRED'"]
    end

    subgraph Lane_AI ["🤖 LÀN 4: DỊCH VỤ AI (FASTAPI & GEMINI)"]
        B_CallAI --> D_Extract["GeminiClient.extract_transaction() / parse_receipt()<br/>Schema: ExtractedTransactionResponse"]
        D_Extract --> D_Out["Trả về: { amount, type, date, name, category_hint, note }"]
        D_Out --> B_RecAI
    end

    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        B_CreatePending --> E_SavePending[("Insert vào bảng<br/>pending_actions")]
        B_GenMsg --> E_SaveMsg[("Insert vào bảng<br/>chat_messages")]
        E_SaveMsg --> A_Render

        B_SaveReal --> E_Tx[("Insert bảng transactions")]
        B_UpdateAcc --> E_Acc[("Update số dư bảng accounts")]
        B_CheckBudget --> E_Bud[("Update tiến độ bảng budgets")]
        B_ProcReject --> E_UpPendRej[("Update pending_actions<br/>status='REJECTED'")]
        B_MarkExpire --> E_UpPendExp[("Update pending_actions<br/>status='EXPIRED'")]
    end

    %% Kết nối luồng hoàn tất
    B_NeedAmount --> A_Render
    B_WarnAmount --> A_Render
    B_WarnAdv --> A_ShowSuccess
    B_NormalAdv --> A_ShowSuccess
    E_UpPendRej --> A_ShowCancel
    U_Timeout --> B_Cron

    %% Style
    classDef startEnd fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px;
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px;
    classDef errorNode fill:#ffcdd2,stroke:#c62828,stroke-width:2px;
    class U_Start,A_End startEnd;
    class U_Choose,B_ValAmount,B_ProcConfirm,B_AdviceCheck decision;
    class B_ErrExpired errorNode;
```

---

## 3.1.3. QUY TRÌNH TRUY VẤN, PHÂN TÍCH VÀ TRỰC QUAN HÓA DỮ LIỆU TÀI CHÍNH BẰNG AI

### 1. Mục tiêu và Phạm vi
Quy trình thực hiện:
- Tiếp nhận câu hỏi tài chính bằng ngôn ngữ tự nhiên từ người dùng.
- Áp dụng mô hình **Agentic Tool Calling** qua Google Gemini để chuyển đổi câu hỏi thành 1 trong 10 hàm nghiệp vụ được bảo vệ (`CannedQueryPlan`), có cơ chế dự phòng `planByRules` bằng regex/từ khóa.
- **Thực thi tính toán chính xác 100%:** Dùng SQL Aggregation trực tiếp trong PostgreSQL qua `DashboardService` và `AccountsService` (tuyệt đối scoped theo `userId` & `walletId`).
- Chuyển đổi dữ liệu số thô thành cấu trúc biểu đồ trực quan (`CHART_PIE`, `CHART_BAR`, `STAT_CARD`, `TRANSACTION_LIST`).
- Đưa số liệu thực tế vào **Persona Engine** để Gemini sinh nhận xét tài chính chuyên sâu và lời khuyên hành vi theo phong cách Mascot.

### 2. Các làn bơi tham gia (Swimlanes)
- **User:** Gửi câu hỏi tra cứu (ví dụ: *"Tháng này tôi tiêu hết bao nhiêu tiền ăn?"*, *"Kiểm tra số nợ của tôi"*).
- **Mobile App:** Render biểu đồ động và hiển thị đoạn hội thoại tư vấn của Mascot.
- **Backend System:** `QueryPlannerService`, `CannedQueryRegistry`, `DashboardService`, `ChartBuilderService`, `MascotToneService`.
- **AI Service:** `GeminiClient.plan_financial_query()` (lập kế hoạch) và `GeminiClient.chat_persona()` (sinh insight).
- **Database:** Cơ sở dữ liệu PostgreSQL thực hiện các phép tính `SUM`, `COUNT`, `GROUP BY`.

---

### 3. Biểu đồ hoạt động UML (Activity Diagram with Swimlanes)

```mermaid
flowchart TD
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        Q_Start(["Bắt đầu"]) --> Q_Input["Nhập câu hỏi tài chính:<br/>'Tháng này chi tiêu thế nào rồi?'"]
        Q_Input --> Q_Send["Gửi câu hỏi tới Trợ lý AI"]
        Q_View["Xem biểu đồ trực quan & đọc lời nhận xét của Mascot"] --> Q_End(["Kết thúc"])
    end

    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        Q_Send --> AP_Forward["Gửi POST /api/v1/chat/message<br/>{ message, walletId }"]
        AP_Render["Nhận ChatMessageResponseDto:<br/>- Giải mã payloadJson biểu đồ<br/>- Vẽ Biểu đồ tròn / Biểu đồ cột / Stat Card<br/>- Hiển thị lời thoại của Mascot"]
        AP_Render --> Q_View
    end

    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        AP_Forward --> BE_Rec["AiChatService.handleQuery()"]
        BE_Rec --> BE_LoadCat["Tải danh mục ví của người dùng"]
        BE_LoadCat --> BE_PlanReq["QueryPlannerService.plan():<br/>Khởi tạo tiến trình lập kế hoạch"]

        %% Quyết định Planning
        BE_PlanReq --> BE_GateAvail{"AI Service<br/>có phản hồi?"}
        BE_GateAvail -- "Có" --> BE_CallPlanAI["Gửi request /api/v1/model-gateway/plan-query"]
        BE_GateAvail -- "Không / Timeout" --> BE_RulePlan["planByRules(): Phân tích từ khóa<br/>BUDGET, DEBT, RULE_50_30_20, TOP..."]

        BE_RecPlan["Nhận CannedQueryPlan"] --> BE_ValFunc{"Tên hàm có thuộc<br/>10 hàm phê duyệt?"}
        BE_ValFunc -- "Không" --> BE_Unsupp["Trả về kết quả Canned Query không hỗ trợ<br/>kèm danh sách tính năng gợi ý"]
        
        BE_ValFunc -- "Hợp lệ" --> BE_ExecRegistry["CannedQueryRegistry.execute():<br/>Điều phối tới hàm nghiệp vụ tương ứng"]

        %% Phân nhánh 10 hàm nghiệp vụ
        BE_ExecRegistry --> BE_ResolveDate["resolveRange(timeRange):<br/>Xác định chính xác mốc ngày from / to"]
        BE_ResolveDate --> BE_CallDashboard["Gọi DashboardService / AccountsService<br/>thực thi truy vấn SQL"]

        %% Sau khi có dữ liệu
        BE_RecData["Tiếp nhận dữ liệu tổng hợp từ Database"] --> BE_CheckEmpty{"Dữ liệu trong kỳ<br/>có rỗng không?"}
        
        BE_CheckEmpty -- "Dữ liệu rỗng (0 giao dịch)" --> BE_NoData["Mascot sinh câu thông báo chưa có dữ liệu<br/>(noData template)"]
        BE_CheckEmpty -- "Có dữ liệu" --> BE_BuildChart["ChartBuilderService:<br/>Chuẩn hóa định dạng Pie/Bar/Card"]

        BE_BuildChart --> BE_BuildPrompt["Ghép Prompt phân tích tài chính:<br/>Số tiền thực tế + Tỷ lệ % + Bối cảnh ví + SystemPrompt"]
        BE_BuildPrompt --> BE_CallInsight["MascotToneService.sayChartInsight():<br/>Gửi sang AI để viết nhận xét"]

        BE_RecInsight["Nhận lời nhận xét từ AI"] --> BE_SaveChat["Lưu ChatMessage vào Database:<br/>- role: 'ASSISTANT'<br/>- messageType: CHART_PIE / BAR / STAT_CARD<br/>- textContent: Lời nhận xét<br/>- payloadJson: Dữ liệu vẽ biểu đồ"]

        BE_SaveChat --> BE_Ret["Trả về ChatMessageResponseDto"]
        BE_NoData --> BE_SaveChat
        BE_Unsupp --> BE_SaveChat
    end

    subgraph Lane_AI ["🤖 LÀN 4: DỊCH VỤ AI (FASTAPI & GEMINI)"]
        %% Planning
        BE_CallPlanAI --> AI_PlanRun["GeminiClient.plan_financial_query()<br/>Hiểu ngữ nghĩa tiếng Việt"]
        AI_PlanRun --> AI_PlanOut{"Bóc tách thành công?"}
        AI_PlanOut -- "Thành công" --> AI_PlanRes["QueryPlanResponse:<br/>{ function_name, time_range, category_name, direct_question }"]
        AI_PlanOut -- "Lỗi" --> BE_RulePlan
        AI_PlanRes --> BE_RecPlan

        %% Insight
        BE_CallInsight --> AI_GenRun["GeminiClient.chat_persona():<br/>Đóng vai Mascot nhận xét số liệu thực tế"]
        AI_GenRun --> AI_GenOut{"Sinh nhận xét<br/>thành công?"}
        AI_GenOut -- "Thành công" --> AI_GenText["Đoạn văn tư vấn sắc sảo, đúng tính cách"]
        AI_GenOut -- "Lỗi / Quota 429" --> AI_FallbackTpl["Lấy câu từ Template Pool định sẵn (0ms)"]
        AI_GenText --> BE_RecInsight
        AI_FallbackTpl --> BE_RecInsight
    end

    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        BE_CallDashboard --> DB_Agg[("Thực thi SQL Aggregation tối ưu:<br/>SELECT category, SUM(amount), COUNT(*)<br/>WHERE wallet_id = :walletId AND user_id = :userId<br/>AND date BETWEEN :from AND :to")]
        DB_Agg --> BE_RecData
        BE_SaveChat --> DB_InsertMsg[("Insert tin nhắn vào bảng<br/>chat_messages")]
    end

    BE_RulePlan --> BE_RecPlan
    BE_Ret --> AP_Render

    %% Style
    classDef startEnd fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px;
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px;
    class Q_Start,Q_End startEnd;
    class BE_GateAvail,BE_ValFunc,BE_CheckEmpty,AI_PlanOut,AI_GenOut decision;
```

---

## 3.1.4. QUY TRÌNH TƯ VẤN TÀI CHÍNH CÁ NHÂN HÓA VÀ QUẢN LÝ LINH VẬT (MASCOT PERSONA)

### 1. Mục tiêu và Phạm vi
Quy trình này làm nên bản sắc riêng biệt của FINORA:
- Quản lý **7 Linh vật tài chính tương ứng với 7 Phân hạng tài sản (Asset Tiers)**:
  1. **Ash** (Net Worth < 0 ₫): Kẻ sinh tồn, áp lực nợ nần, thắt lưng buộc bụng.
  2. **Penny** (0 - 1M ₫): Kế toán săn sale, tích tiểu thành đại, săn voucher.
  3. **Sage** (1M - 5M ₫): Người làm vườn, kiên nhẫn nuôi mầm cây tài chính, quy tắc 50/30/20.
  4. **Nora** (5M - 20M ₫): HLV đời sống, mascot chính, cân bằng giữa kỷ luật và tận hưởng.
  5. **Jade** (20M - 100M ₫): Chiến lược gia, tiền đẻ ra tiền, đầu tư sinh lời.
  6. **Ruby** (100M - 500M ₫): Quý cô hưởng thụ, trải nghiệm thượng lưu, dùng đồ chất lượng.
  7. **Bellingham** (500M+ ₫): Chủ tịch, tư duy vĩ mô, gom tài sản, M&A.
- Tự động nạp **System Prompt chuyên biệt từ cơ sở dữ liệu** và inject toàn bộ bối cảnh tài chính thực tế (Số dư ví, tổng nợ, tiến độ ngân sách) vào mỗi lượt thoại.
- Cơ chế **Multi-model Failover** đảm bảo phản hồi luôn sẵn sàng, không bao giờ gặp lỗi gián đoạn.

### 2. Các làn bơi tham gia (Swimlanes)
- **User:** Người dùng trò chuyện (Chitchat), yêu cầu lời khuyên (Advice) hoặc chọn đổi linh vật.
- **Mobile App:** Render Avatar linh vật, huy hiệu phân hạng và bong bóng hội thoại mang màu sắc cá tính riêng.
- **Backend System:** `MascotContextService` (tính Net Worth, giải quyết linh vật, nạp prompt), `MascotToneService`, `ModelGatewayService`.
- **AI Service:** `GeminiClient` khởi tạo ngữ cảnh thoại nhiều lượt (Multi-turn Persona Chat) kết hợp Failover.
- **Database:** Bảng `asset_tiers`, `wallets`, `accounts`, `debts`, `budgets`.

---

### 3. Biểu đồ hoạt động UML (Activity Diagram with Swimlanes)

```mermaid
flowchart TD
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        P_Start(["Bắt đầu"]) --> P_Action{"Hành vi của người dùng?"}
        P_Action -- "1. Trò chuyện / Xin lời khuyên" --> P_Chat["Gửi tin nhắn: 'Tôi có nên mua tai nghe 2 triệu không?'"]
        P_Action -- "2. Tùy chỉnh linh vật" --> P_Select["Chọn linh vật yêu thích trong Cài đặt Profile"]
        P_Read["Đọc câu trả lời cá nhân hóa theo đúng linh vật"] --> P_End(["Kết thúc"])
    end

    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        P_Chat --> PA_SendChat["Gửi POST /api/v1/chat/message"]
        P_Select --> PA_SendPref["Gửi PATCH /api/v1/users/profile { preferredMascot }"]
        PA_Render["Hiển thị Avatar Linh vật + Khung thoại mang văn phong đặc trưng"] --> P_Read
    end

    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        %% Xử lý chọn mascot thủ công
        PA_SendPref --> PB_UpdatePref["Cập nhật preferred_mascot vào bảng users"]
        
        %% Xử lý tính toán linh vật tự động
        PA_SendChat --> PB_Resolve["MascotContextService.resolveWithPrompt(userId)"]
        PB_Resolve --> PB_CheckPref{"Người dùng có chọn<br/>Mascot thủ công?"}
        
        PB_CheckPref -- "Có chọn thủ công" --> PB_UseManual["Gán mascot = preferredMascot"]
        PB_CheckPref -- "Không (Tự động)" --> PB_CalcNetWorth["Tính toán Tài sản ròng (Net Worth):<br/>Net Worth = Tổng số dư ví - Tổng dư nợ"]
        
        PB_CalcNetWorth --> PB_MatchTier["Ánh xạ Net Worth vào 1 trong 7 Phân Hạng Tài Sản:<br/>Ash / Penny / Sage / Nora / Jade / Ruby / Bellingham"]
        PB_MatchTier --> PB_SetMascot["Gán mascot theo Phân Hạng"]

        %% Nạp System Prompt & Context
        PB_UseManual --> PB_QueryPrompt["Truy vấn bảng asset_tiers để lấy System Prompt"]
        PB_SetMascot --> PB_QueryPrompt

        PB_QueryPrompt --> PB_LoadFinCtx["Tổng hợp bối cảnh tài chính thực tế:<br/>- user_balance: Số dư ví khả dụng<br/>- net_worth: Tài sản ròng<br/>- total_debt: Tổng nợ đang vay<br/>- monthly_spent / monthly_budget: Tiến độ ngân sách"]

        PB_LoadFinCtx --> PB_LoadHist["Lấy 10 tin nhắn lịch sử trò chuyện gần nhất"]
        PB_LoadHist --> PB_CallAI["MascotToneService.sayGenerated():<br/>Gửi toàn bộ sang AI Service"]

        %% Nhận kết quả
        PB_RecAI["Nhận kết quả phản hồi từ AI"] --> PB_SaveMsg["Lưu ChatMessage vào Database:<br/>- role: 'ASSISTANT'<br/>- mascot: Mã linh vật<br/>- textContent: Lời thoại sinh động"]
        PB_SaveMsg --> PB_RetDto["Trả về ChatMessageResponseDto cho App"]
    end

    subgraph Lane_AI ["🤖 LÀN 4: DỊCH VỤ AI (FASTAPI & GEMINI)"]
        PB_CallAI --> PD_BuildSys["Ghép System Instruction:<br/>Base Prompt của Linh vật + [BỐI CẢNH TÀI CHÍNH THỰC TẾ] + [LUẬT PHẢN HỒI]"]
        
        PD_BuildSys --> PD_FormatTurns["Định dạng lịch sử hội thoại chuẩn Gemini:<br/>Luân phiên nghiêm ngặt (user -> model -> user)"]

        %% Multi-model Failover
        PD_FormatTurns --> PD_TryModel1{"Gọi Model 1:<br/>gemini-2.5-flash"}
        PD_TryModel1 -- "Thành công" --> PD_Success["Nhận văn bản phản hồi"]
        PD_TryModel1 -- "Lỗi (429 Quota / 503)" --> PD_TryModel2{"Gọi Model 2:<br/>gemini-2.5-pro"}
        PD_TryModel2 -- "Thành công" --> PD_Success
        PD_TryModel2 -- "Lỗi" --> PD_TryModel3{"Gọi Model 3:<br/>gemini-2.0-flash"}
        PD_TryModel3 -- "Thành công" --> PD_Success
        PD_TryModel3 -- "Tất cả đều lỗi" --> PD_FailoverTemplate["Kích hoạt Fallback Template Pool<br/>theo Linh vật (độ trễ 0ms)"]

        PD_Success --> PD_Return["Trả về chuỗi phản hồi"]
        PD_FailoverTemplate --> PD_Return
        PD_Return --> PB_RecAI
    end

    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        PB_UpdatePref --> PE_User[("Update bảng users")]
        PB_CalcNetWorth --> PE_QueryFin[("Query số dư bảng accounts<br/>và nợ bảng debts")]
        PB_QueryPrompt --> PE_Tier[("SELECT system_prompt<br/>FROM asset_tiers")]
        PB_LoadHist --> PE_Hist[("SELECT tin nhắn từ chat_messages")]
        PB_SaveMsg --> PE_Save[("Insert tin nhắn vào chat_messages")]
    end

    PB_RetDto --> PA_Render

    %% Style
    classDef startEnd fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px;
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px;
    class P_Start,P_End startEnd;
    class P_Action,PB_CheckPref,PD_TryModel1,PD_TryModel2,PD_TryModel3 decision;
```

---

---

## 3.1.5. QUY TRÌNH BÓC TÁCH SMS VÀ NOTIFICATION NGÂN HÀNG BẰNG AI

> *Chi tiết kỹ thuật, bảng mã Regex và schema đầy đủ xem tại:* [QUY_TRINH_BOC_TACH_SMS_NOTIFICATION_NGAN_HANG_AI.md](file:///f:/Project/FINORA/business%20logic/ai/QUY_TRINH_BOC_TACH_SMS_NOTIFICATION_NGAN_HANG_AI.md)

### 1. Mục tiêu và Phạm vi
Quy trình này chịu trách nhiệm:
- Tự động bắt hoặc tiếp nhận thông báo biến động số dư từ **SMS Brandname** và **In-App OTT Notification** của các ngân hàng Việt Nam (VCB, Techcombank, MBBank, ACB, TPBank, BIDV, VPBank, Sacombank, Agribank, MSB...).
- **Cơ chế lai 2 tầng (Hybrid Engine):** Ưu tiên bóc tách siêu tốc dưới 5ms qua bộ thư viện biểu thức chính quy (Deterministic Regex Fast-Path); tự động rơi về mô hình ngôn ngữ lớn (Gemini LLM) khi gặp định dạng phức tạp hoặc cú pháp mới.
- **Bảo mật và riêng tư (Nghị định 13/2023/NĐ-CP):** Tự động bóc tách loại bỏ mã OTP, mã PIN và ẩn số tài khoản trước khi lưu trữ hoặc gọi AI.
- **Chống trùng lặp (Deduplication):** Ngăn chặn việc ghi 2 lần khi người dùng vừa quét hóa đơn hoặc nhập tay, sau đó nhận SMS trừ tiền trong cửa sổ $\pm 10$ phút.
- **Phê duyệt an toàn (Human-in-the-loop):** Toàn bộ giao dịch được đưa vào hàng đợi `PendingAction` để người dùng xác nhận bằng 1 chạm trước khi ghi sổ cái chính thức.

### 2. Các làn bơi tham gia (Swimlanes)
- **User:** Thực hiện thanh toán ngoài đời thực, nhận thông báo, xem và bấm duyệt `PendingAction`.
- **Mobile App:** Lắng nghe thông báo nền (Android `NotificationListenerService`), bóc tách loại bỏ OTP, gửi request API hoặc hỗ trợ dán thủ công (iOS Clipboard).
- **Backend System:** `SmsRegexParserService` (Regex Fast-Path), `AccountMatcherService` (ánh xạ số tài khoản), `DeduplicationService` (kiểm tra trùng lặp), `PendingActionService`.
- **AI Service:** `GeminiClient.parse_sms()` bóc tách ngữ nghĩa có cấu trúc JSON qua `SMS_PARSING_PROMPT`.
- **Database:** Bảng `pending_actions`, `transactions`, `accounts`.

---

### 3. Biểu đồ hoạt động UML (Activity Diagram with Swimlanes)

```mermaid
flowchart TD
    subgraph Lane_User ["👤 LÀN 1: NGƯỜI DÙNG (USER)"]
        S_Start(["Bắt đầu chi tiêu / nhận tiền"]) --> S_Msg["Nhận SMS / Push Notification từ Ngân hàng"]
        S_Msg --> S_Method{"Cách thức tiếp nhận?"}
        S_Method -- "1. Android Auto-listen" --> S_Auto["Ứng dụng tự động bắt thông báo"]
        S_Method -- "2. Sao chép thủ công" --> S_Paste["Dán tin nhắn vào khung Chat Finora"]
        S_ViewPrompt["Xem thẻ duyệt Pending: Số tiền, Ngân hàng, Danh mục"] --> S_UserConfirm{"Người dùng xác nhận?"}
        S_UserConfirm -- "Đồng ý" --> S_ClickConfirm["Bấm [Xác nhận lưu]"]
        S_UserConfirm -- "Chỉnh sửa" --> S_ClickEdit["Sửa danh mục/ví rồi Lưu"]
        S_UserConfirm -- "Bỏ qua" --> S_ClickCancel["Bấm [Bỏ qua / Xóa]"]
        S_ClickConfirm --> S_End(["Kết thúc"])
        S_ClickCancel --> S_End
    end

    subgraph Lane_App ["📱 LÀN 2: ỨNG DỤNG DI ĐỘNG (FLUTTER)"]
        S_Auto --> SA_Listener["NotificationListenerService / SMS Receiver"]
        S_Paste --> SA_SendAPI["Gửi POST /api/v1/transactions/parse-sms"]
        SA_Listener --> SA_Sanitize["Client Sanitizer: Kiểm tra Brandname ngân hàng<br/>Lọc bỏ OTP, mã PIN"]
        SA_Sanitize --> SA_SendAPI
        SA_ShowCard["Hiển thị Toast / Popup duyệt Pending Action"] --> S_ViewPrompt
        S_ClickConfirm --> SA_CallConfirm["Gửi POST /api/v1/pending-actions/:id/confirm"]
        S_ClickCancel --> SA_CallCancel["Gửi POST /api/v1/pending-actions/:id/cancel"]
    end

    subgraph Lane_BE ["⚙️ LÀN 3: HỆ THỐNG BACKEND (NESTJS)"]
        SA_SendAPI --> SB_Regex{"Khớp Regex Fast-Path<br/>(Top 10 Ngân hàng VN)?"}
        SB_Regex -- "Khớp (0ms, 0 Token)" --> SB_ParsedData["Đóng gói ExtractedSmsData"]
        SB_Regex -- "Không khớp / Lạ" --> SB_CallAI["Gọi finora_ai POST /api/v1/parse-sms"]
        SB_RecAI["Nhận SMSParseResponse"] --> SB_ParsedData
        
        SB_ParsedData --> SB_MapAcc["AccountsService: Tìm Account khớp số thẻ/TK của User"]
        SB_MapAcc --> SB_Dedup{"DeduplicationEngine:<br/>Trùng lặp giao dịch trong ±10 phút?"}
        
        SB_Dedup -- "Phát hiện trùng" --> SB_Merge["Hợp nhất: Cập nhật số dư cuối vào giao dịch có sẵn (Merge)"]
        SB_Dedup -- "Giao dịch mới" --> SB_CreatePending["PendingActionService.create():<br/>Tạo nháp giao dịch trạng thái PENDING"]
        
        SB_CreatePending --> SB_Notify["Bắn Push Notification / Socket.IO tới App"]
        SB_Notify --> SA_ShowCard
        
        SA_CallConfirm --> SB_ExecConfirm["Chuyển Pending sang CONFIRMED:<br/>- INSERT transactions<br/>- Cập nhật số dư accounts<br/>- Phát EVENT_NET_WORTH_CHANGED"]
        SA_CallCancel --> SB_ExecCancel["Chuyển Pending sang CANCELLED"]
    end

    subgraph Lane_AI ["🤖 LÀN 4: DỊCH VỤ AI (FASTAPI & GEMINI)"]
        SB_CallAI --> SD_Prompt["Nạp SMS_PARSING_PROMPT + Raw Message"]
        SD_Prompt --> SD_Gemini["Gemini Flash: Structured JSON Output<br/>(bank_name, type, amount, balance_after, category, desc)"]
        SD_Gemini --> SD_Return["Trả về SMSParseResponse"]
        SD_Return --> SB_RecAI
    end

    subgraph Lane_DB ["💾 LÀN 5: CƠ SỞ DỮ LIỆU (POSTGRESQL)"]
        SB_CreatePending --> SE_SavePending[("INSERT INTO pending_actions")]
        SB_ExecConfirm --> SE_SaveTrx[("INSERT INTO transactions<br/>UPDATE accounts")]
        SB_ExecCancel --> SE_Cancel[("UPDATE pending_actions (status=CANCELLED)")]
    end

    %% Style
    classDef startEnd fill:#c8e6c9,stroke:#2e7d32,stroke-width:2px;
    classDef decision fill:#fff9c4,stroke:#fbc02d,stroke-width:2px;
    class S_Start,S_End startEnd;
    class S_Method,S_UserConfirm,SB_Regex,SB_Dedup decision;
```

---

## 4. TỔNG KẾT BẢNG SO SÁNH 5 QUY TRÌNH NGHIỆP VỤ CỐT LÕI

| Tiêu Chí So Sánh | 3.1.1. Tiếp Nhận & Phân Loại | 3.1.2. Ghi Nhận Giao Dịch Đa Phương Thức | 3.1.3. Truy Vấn & Phân Tích Dữ Liệu | 3.1.4. Tư Vấn Persona & Linh Vật | 3.1.5. Bóc Tách SMS / Notification Ngân Hàng |
|---|---|---|---|---|---|
| **Đầu vào chính** | Text, File âm thanh, Ảnh hóa đơn | Câu nói chi tiêu, OCR hóa đơn, Tương tác xác nhận | Câu hỏi tự nhiên về số liệu tài chính | Lời tâm sự, câu hỏi xin lời khuyên, sự kiện đổi linh vật | Tin nhắn SMS Brandname, In-App OTT Push Notification ngân hàng |
| **Vai trò của AI** | Chuyển đổi âm thanh (STT), đọc chữ (OCR), phân loại ý định | Trích xuất thực thể tài chính (`amount`, `category`, `date`) | Lập kế hoạch truy vấn (Function Calling) & Sinh nhận xét tài chính | Đóng vai linh vật (Persona), điều biến giọng điệu theo Asset Tier | Trích xuất thực thể giao dịch ngân hàng có cấu trúc (Fallback khi Regex trượt) |
| **Cơ chế an toàn** | Giới hạn tần suất (Rate Limiter), lọc nội dung | **PendingAction:** Không ghi thẳng DB, bắt buộc người dùng duyệt | **Canned Queries:** Chỉ chạy 10 hàm SELECT được phê duyệt trước | Không đưa lời khuyên ảo, luôn bám sát số dư và tổng nợ thật | **Lọc sạch OTP/PIN**, chống ghi trùng lặp (Deduplication $\pm 10$ phút), duyệt qua Pending Action |
| **Tác động Database** | Ghi nhận tin nhắn người dùng vào `chat_messages` | Tạo nháp `pending_actions`, ghi sổ `transactions`, trừ/cộng `accounts` | Chỉ đọc (`SELECT SUM/COUNT`) qua `DashboardService`, ghi `chat_messages` | Đọc `asset_tiers`, tính Net Worth, ghi nhận tin nhắn hội thoại | Tạo nháp `pending_actions`, cập nhật số dư cuối của `accounts`, ghi sổ `transactions` |
| **Đầu ra giao diện** | Luồng xử lý chuyển tiếp nội bộ | Thẻ Preview giao dịch với 3 nút: [Xác nhận], [Sửa], [Hủy] | Biểu đồ Pie / Bar / Thẻ thống kê Stat Card + Nhận xét Mascot | Khung thoại Mascot sinh động mang màu sắc cá tính riêng | Push Notification / Popup gợi ý lưu giao dịch kèm danh mục dự đoán |

