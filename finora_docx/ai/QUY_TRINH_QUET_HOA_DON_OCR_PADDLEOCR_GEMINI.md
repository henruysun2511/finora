# QUY TRÌNH QUÉT HÓA ĐƠN BẰNG OCR – PADDLEOCR NHẬN DẠNG & GEMINI CHUẨN HÓA DỮ LIỆU GIAO DỊCH
> **Hệ sinh thái:** FINORA AI Engine (`finora_mb` ⇄ `finora_be` ⇄ `finora_ai`)  
> **Kiến trúc:** Pipeline Hybrid OCR (PaddleOCR Engine) + Large Language Model (Google Gemini Flash)  
> **Cập nhật:** 26/11/2026 – Phiên bản: 2.5 (Production Spec)

---

## MỤC LỤC
1. [Tổng Quan & Mục Tiêu Nghiệp Vụ](#1-tổng-quan--mục-tiêu-nghiệp-vụ)
2. [Sơ Đồ Kiến Trúc Luồng Tổng Thể (Master Pipeline Flowchart)](#2-sơ-đồ-kiến-trúc-luồng-tổng-thể-master-pipeline-flowchart)
3. [Giai Đoạn 1: Tiếp Nhận & Tiền Xử Lý Ảnh (Pre-processing)](#3-giai-đoạn-1-tiếp-nhận--tiền-xử-lý-ảnh-pre-processing)
4. [Giai Đoạn 2: PaddleOCR Engine – Nhận Dạng Văn Bản & Tọa Độ (Text Extraction)](#4-giai-đoạn-2-paddleocr-engine--nhận-dạng-văn-bản--tọa-độ-text-extraction)
5. [Giai Đoạn 3: Gemini LLM – Hiểu Ngữ Nghĩa & Chuẩn Hóa Cấu Trúc Giao Dịch](#5-giai-đoạn-3-gemini-llm--hiểu-ngữ-nghĩa--chuẩn-hóa-cấu-trúc-giao-dịch)
6. [Giai Đoạn 4: Xác Minh Số Học & Ánh Xạ Danh Mục (Validation & Categorization)](#6-giai-đoạn-4-xác-minh-số-học--ánh-xạ-danh-mục-validation--categorization)
7. [Sơ Đồ Tuần Tự Chi Tiết Toàn Hệ Thống (End-to-End Sequence Diagram)](#7-sơ-đồ-tuần-tự-chi-tiết-toàn-hệ-thống-end-to-end-sequence-diagram)
8. [Đặc Tả API Contract (Request / Response DTO)](#8-đặc-tả-api-contract-request--response-dto)
9. [Cơ Chế Chịu Lỗi, Xử Lý Ngoại Lệ & Fallback (Fault Tolerance)](#9-cơ-chế-chịu-lỗi-xử-lý-ngoại-lệ--fallback-fault-tolerance)
10. [Tích Hợp Giao Diện Ứng Dụng Mobile (`finora_mb`)](#10-tích-hợp-giao-diện-ứng-dụng-mobile-finora_mb)

---

## 1. TỔNG QUAN & MỤC TIÊU NGHIỆP VỤ

### 1.1. Bối cảnh & Thách thức
Hóa đơn bán lẻ tại Việt Nam (hóa đơn siêu thị, nhà hàng, quán cà phê, hóa đơn VAT xăng dầu, vé cầu đường...) có độ phức tạp rất cao:
* **Định dạng in ấn đa dạng**: Giấy in nhiệt (thermal paper) dễ mờ, nhăn, rách, mực in nhạt, font chữ kim (dot-matrix) hoặc chữ in nhiệt bị đứt nét.
* **Cấu trúc bảng linh động**: Không theo form chuẩn cố định (tên món, số lượng, đơn giá, thành tiền được bố trí so le, viết tắt hoặc nhiều cột).
* **Nhiễu ngôn ngữ tiếng Việt**: Viết tắt từ vựng địa phương, bỏ dấu tiếng Việt (VD: *TC Tien Mat*, *Giam gia KM*, *VAT 8%*, *Bia SG Special*...).

### 1.2. Giải pháp Hybrid (PaddleOCR + Gemini Flash)
Để đạt hiệu quả tối ưu cả về **tốc độ (Latency < 2.5s)**, **độ chính xác nhận diện chữ (> 95%)** và **chi phí vận hành**:
* **PaddleOCR (Lightweight Text Extractor)**: Đóng vai trò con mắt quang học, phát hiện các hộp bao văn bản (Bounding Boxes) và trích xuất chữ tiếng Việt cực nhanh trên môi trường CPU/GPU cục bộ với chi phí zero-token.
* **Google Gemini 1.5/2.0 Flash (Cognitive Reasoning Engine)**: Đóng vai trò bộ não tài chính, tiếp nhận chuỗi token văn bản kèm tọa độ hình học từ PaddleOCR để suy luận ngữ cảnh: xác định đâu là Tổng tiền thanh toán thực tế (bỏ qua tiền khách đưa, tiền thừa thối lại), ngày giờ lập phiếu, tên nhà hàng/cửa hàng và tự động phân loại danh mục chi tiêu theo hồ sơ người dùng.

```
[ Ảnh hóa đơn chụp ] ──> [ PaddleOCR (Detection + Recog) ] ──> [ Gemini Flash (Reasoning + JSON Schema) ] ──> [ Điền Form Giao Dịch ]
```

---

## 2. SƠ ĐỒ KIẾN TRÚC LUỒNG TỔNG THỂ (MASTER PIPELINE FLOWCHART)

```mermaid
flowchart TD
    %% Khối Client
    subgraph Client ["1. CLIENT LAYER (Flutter Mobile)"]
        Cam["📸 Camera HUD Locket<br/>(Hình vuông 1:1)"] --> UserCapture["Người dùng bấm Chụp / Chọn Thư viện"]
        UserCapture --> Preview["Hiển thị Preview ảnh"]
        Preview --> ConfirmBtn["Bấm 'Xác nhận'"]
    end

    %% Khối Backend Gateway
    subgraph Gateway ["2. BACKEND API GATEWAY (NestJS finora_be)"]
        ConfirmBtn --> UploadCDN["Cloudinary Storage<br/>(Lưu trữ ảnh gốc chứng từ)"]
        UploadCDN --> AuthCheck{"Xác thực JWT<br/>& Quota người dùng"}
        AuthCheck -- "Hợp lệ" --> DispatchAI["Gọi Microservice finora_ai<br/>(/api/v1/ocr/process-receipt)"]
        AuthCheck -- "Lỗi" --> AuthErr["401 Unauthorized / 429 Quota Exceeded"]
    end

    %% Khối AI Microservice
    subgraph AIService ["3. AI OCR & REASONING ENGINE (finora_ai - FastAPI)"]
        DispatchAI --> Preproc["Ảnh: Chuyển xám, khử nhiễu,<br/>xoay góc nghiêng (Dewarp/Deskew)"]
        
        %% PaddleOCR
        subgraph SubPaddle ["PaddleOCR Engine (v4 / Server Model)"]
            Preproc --> DBNet["Text Detection (DBNet)<br/>Khoanh vùng Bounding Boxes"]
            DBNet --> TextCls["Direction Classifier<br/>(Xác định góc 0° / 90° / 180° / 270°)"]
            TextCls --> SVTR["Text Recognition (SVTR / CRNN)<br/>Nhận dạng ký tự tiếng Việt"]
            SVTR --> SpatialSort["Tái tạo bố cục hình học<br/>(Top-to-Bottom, Left-to-Right)"]
        end

        %% Gemini Normalizer
        subgraph SubGemini ["Gemini Flash Reasoning Engine"]
            SpatialSort --> PromptBuilder["Ghép Text thô + Tọa độ + Danh mục người dùng<br/>vào Structured Prompt"]
            PromptBuilder --> GeminiCall["Google GenAI API<br/>(Gemini Flash - JSON Schema Mode)"]
            GeminiCall --> JSONParse["Trích xuất JSON cấu trúc chuẩn"]
        end

        %% Validation Rule
        subgraph SubValidate ["Post-Processing & Arithmetic Checker"]
            JSONParse --> MathCheck{"Kiểm tra số học:<br/>Tổng mặt hàng == Tổng tiền?"}
            MathCheck -- "Khớp / Sai lệch thuế hợp lý" --> AssignConfidence["Gán Điểm Tin Cậy (Confidence Score)"]
            MathCheck -- "Lệch bất thường" --> FlagReview["Đánh cờ Cần Người Dùng Kiểm Tra (needsReview = true)"]
            AssignConfidence --> FinalPayload["Đóng gói DTO kết quả"]
            FlagReview --> FinalPayload
        end
    end

    %% Trả về & Hoàn tất
    subgraph ClientResponse ["4. CLIENT COMPLETION (Mobile UI)"]
        FinalPayload --> NavCreate["Điều hướng qua CreateTransactionScreen"]
        NavCreate --> PreFill["Tự động điền:<br/>- Số tiền giao dịch (*)<br/>- Danh mục gợi ý (*)<br/>- Ngày giờ phát sinh<br/>- Tên cửa hàng & Ghi chú chi tiết<br/>- Đính kèm URL ảnh gốc trên TopBanner"]
        PreFill --> UserSave["Người dùng kiểm tra 1-chạm & Bấm Lưu giao dịch"]
    end
```

---

## 3. GIAI ĐOẠN 1: TIẾP NHẬN & TIỀN XỬ LÝ ẢNH (PRE-PROCESSING)

Mục tiêu giai đoạn này là chuẩn hóa ảnh hóa đơn đầu vào, loại bỏ các biến dạng quang học phổ biến do camera điện thoại gây ra trước khi đưa vào mô hình học sâu.

### 3.1. Các bước tiền xử lý ảnh
1. **Kiểm tra độ phân giải (Resolution Clamp)**:
   - Nếu ảnh > 2560px: Giảm tỷ lệ (Downsample) theo tỷ lệ khung hình với thuật toán nội suy song tuyến (Bilinear Interpolation) để giới hạn cạnh dài nhất ở 1920px (đảm bảo latency xử lý < 200ms mà không mất chi tiết chữ in nhỏ).
   - Nếu ảnh < 800px: Phóng đại bằng thuật toán Bicubic Interpolation để tăng mật độ pixel của các nét chữ in kim.
2. **Xoay thẳng góc (Deskew & Orientation Correction)**:
   - Áp dụng phép biến đổi Hough Transform hoặc PaddleOCR Direction Classifier để tự động nhận biết ảnh chụp nghiêng góc (±15°) hoặc bị ngược (90°, 180°, 270°) và tự động xoay về góc chuẩn 0°.
3. **Cân bằng sáng & Tăng độ tương phản thích nghi (CLAHE)**:
   - Chuyển đổi không gian màu RGB sang LAB.
   - Áp dụng bộ lọc `CLAHE` (Contrast Limited Adaptive Histogram Equalization) lên kênh sáng `L` để xử lý các vùng bị bóng tay che khuất hoặc đèn flash chói loá trên giấy nhiệt bóng.

---

## 4. GIAI ĐOẠN 2: PADDLEOCR ENGINE – NHẬN DẠNG VĂN BẢN & TỌA ĐỘ

PaddleOCR (v4) là framework OCR mã nguồn mở hàng đầu, tối ưu hóa cho ký tự đa ngữ bao gồm tiếng Việt có dấu.

```
[ Ảnh đã tiền xử lý ] ──> [ DBNet: Phát hiện hộp chữ ] ──> [ CRNN/SVTR: Nhận diện chữ ] ──> [ Sắp xếp hình học 2D ]
```

### 4.1. Chi tiết 3 mô hình con trong PaddleOCR:
| Thành phần | Mô hình sử dụng | Nhiệm vụ chính |
| :--- | :--- | :--- |
| **Text Detection** | **DBNet (Differentiable Binarization)** | Dự đoán bản đồ xác suất (Probability Map) để định vị chính xác đường bao đa giác (Polygon/Bounding Box) của từng dòng chữ trên hóa đơn, kể cả dòng chữ cong hoặc so le. |
| **Direction Classifier** | **MobileNetV2 / ShuffleNet** | Phân loại chiều văn bản (0° hoặc 180°) để đảo chiều chữ về đúng hướng trước khi nạp vào mạng nhận dạng. |
| **Text Recognition** | **SVTR / LCNet + CTC Loss** | Chuyển đổi ảnh cắt của từng dòng văn bản thành chuỗi ký tự UTF-8 tiếng Việt, đi kèm điểm tự tin (Confidence score từ 0.00 đến 1.00). |

### 4.2. Tái tạo không gian hình học (Spatial Reconstruction)
Sau khi nhận dạng, dữ liệu đầu ra thô gồm mảng các bounding boxes:
$$\text{Box}_i = [x_{\min}, y_{\min}, x_{\max}, y_{\max}], \quad \text{Text}_i, \quad \text{Score}_i$$

Hệ thống tiến hành thuật toán **Row Clustering & Reading Order Sorting**:
* **Nhóm dòng (Row Grouping)**: Các bounding box có khoảng cách trục dọc $\Delta y < \text{Height}_{\text{avg}} \times 0.5$ được coi là nằm trên cùng một hàng ngang.
* **Sắp xếp theo thứ tự đọc**:
  1. Hàng trên xuống hàng dưới ($y$ tăng dần).
  2. Trong cùng một hàng, sắp xếp từ trái qua phải ($x$ tăng dần).

#### Ví dụ đầu ra từ PaddleOCR (Raw Text Blocks):
```json
[
  {"text": "SIEU THI CO.OPMART NGUYEN KIEM", "box": [45, 32, 420, 58], "score": 0.98},
  {"text": "HD: 0029381  Ngay: 26/11/2026 18:35", "box": [48, 70, 480, 95], "score": 0.96},
  {"text": "1. SUA TUOI DALATMILK 450ML", "box": [50, 140, 360, 165], "score": 0.94},
  {"text": "1 x 24.500", "box": [370, 140, 440, 165], "score": 0.97},
  {"text": "24.500", "box": [460, 140, 520, 165], "score": 0.99},
  {"text": "2. BANH MI HOA CUC HARRY", "box": [50, 175, 340, 200], "score": 0.93},
  {"text": "1 x 95.000", "box": [370, 175, 440, 200], "score": 0.98},
  {"text": "95.000", "box": [460, 175, 520, 200], "score": 0.99},
  {"text": "CONG TIEN HANG:", "box": [50, 240, 220, 265], "score": 0.95},
  {"text": "119.500", "box": [440, 240, 520, 265], "score": 0.99},
  {"text": "TIEN MAT:", "box": [50, 275, 160, 300], "score": 0.96},
  {"text": "200.000", "box": [440, 275, 520, 300], "score": 0.98},
  {"text": "TIEN THOI:", "box": [50, 310, 165, 335], "score": 0.97},
  {"text": "80.500", "box": [445, 310, 520, 335], "score": 0.99}
]
```

---

## 5. GIAI ĐOẠN 3: GEMINI LLM – HIỂU NGỮ NGHĨA & CHUẨN HÓA CẤU TRÚC

Thay vì dựa vào các biểu thức quy tắc Regex truyền thống dễ vỡ (brittle), FINORA sử dụng **Google Gemini Flash** với tính năng **JSON Schema Structured Output**.

### 5.1. Vai trò của Gemini
* **Loại bỏ nhiễu**: Phân biệt chuẩn xác giữa `Tổng thanh toán` (119.500đ) với `Tiền khách đưa` (200.000đ) và `Tiền thừa thối lại` (80.500đ).
* **Trích xuất thực thể**:
  - Tên cửa hàng / Đơn vị bán hàng (`merchantName`).
  - Địa chỉ / Chi nhánh (`merchantAddress`).
  - Thời gian hóa đơn (`transactionDate` chuẩn định dạng ISO 8601 `YYYY-MM-DDTHH:mm:ssZ`).
  - Mã số hóa đơn / Mã tra cứu VAT (`invoiceCode`).
  - Danh sách mặt hàng chi tiết (`items`: tên, số lượng, đơn giá, tổng giá).
* **Ánh xạ danh mục thông minh**: Tự động chọn `categoryId` phù hợp nhất từ danh sách danh mục thu chi cá nhân của chính người dùng (được truyền kèm vào prompt).

### 5.2. Cấu trúc Prompt Engine gửi tới Gemini
```text
System Prompt:
Bạn là chuyên gia phân tích hóa đơn tài chính hàng đầu của FINORA.
Nhiệm vụ: Phân tích danh sách các đoạn văn bản OCR kèm vị trí từ một hóa đơn mua sắm tại Việt Nam để trích xuất thông tin giao dịch chuẩn xác.

Quy tắc bắt buộc:
1. "totalAmount" PHẢI là số tiền thực tế khách hàng phải trả (sau thuế, sau giảm giá/voucher). TUYỆT ĐỐI KHÔNG nhầm lẫn với tiền khách đưa (cash tendered), tiền thừa (change), điểm tích lũy hoặc tổng tiền hàng trước chiết khấu.
2. "transactionDate": Phân tích ngày giờ in trên hóa đơn sang định dạng ISO 8601. Nếu không tìm thấy giờ, đặt mặc định thời gian hiện tại.
3. "merchantName": Tìm tên thương hiệu hoặc tên cửa hàng rõ ràng nhất (thường nằm ở 3-5 dòng đầu tiên).
4. "suggestedCategory": Chọn chính xác 1 danh mục phù hợp nhất từ danh sách "USER_CATEGORIES" dưới đây dựa trên bản chất các món hàng và địa điểm:
   USER_CATEGORIES: {{userCategoriesJson}}
5. "items": Bóc tách từng món đồ, số lượng và thành tiền. Nếu hóa đơn quá mờ không thể tách từng món, trả về danh sách rỗng [].

Output Schema: Tuân thủ nghiêm ngặt theo JSON Schema.
```

### 5.3. Kết quả trích xuất JSON chuẩn hóa từ Gemini:
```json
{
  "success": true,
  "confidenceScore": 0.96,
  "merchantName": "Co.opmart Nguyễn Kiệm",
  "merchantAddress": "Nguyễn Kiệm, Phường 3, Gò Vấp, TP.HCM",
  "invoiceCode": "0029381",
  "transactionDate": "2026-11-26T18:35:00.000Z",
  "totalAmount": 119500,
  "currency": "VND",
  "paymentMethod": "CASH",
  "suggestedCategoryId": "cat-groceries-001",
  "suggestedCategoryName": "Đi chợ & Siêu thị",
  "items": [
    {
      "name": "Sữa tươi Dalatmilk 450ml",
      "quantity": 1,
      "unitPrice": 24500,
      "totalPrice": 24500
    },
    {
      "name": "Bánh mì hoa cúc Harry",
      "quantity": 1,
      "unitPrice": 95000,
      "totalPrice": 95000
    }
  ],
  "vatAmount": 0,
  "discountAmount": 0,
  "notes": "Hóa đơn mua tại Co.opmart Nguyễn Kiệm: Sữa tươi Dalatmilk 450ml, Bánh mì hoa cúc Harry"
}
```

---

## 6. GIAI ĐOẠN 4: XÁC MINH SỐ HỌC & ÁNH XẠ DANH MỤC

Sau khi nhận kết quả từ Gemini, tầng Backend thực hiện lớp xác thực số học (Deterministic Validation) để đảm bảo không xảy ra hiện tượng ảo giác (Hallucination).

### 6.1. Quy tắc kiểm chứng số học (Arithmetic Consistency Check)
$$\text{CalculatedSum} = \sum (\text{item.quantity} \times \text{item.unitPrice}) - \text{Discount} + \text{VAT}$$

* **Trường hợp 1 (Khớp hoàn toàn)**:
  $$|\text{CalculatedSum} - \text{totalAmount}| = 0 \implies \text{Confidence} = 1.0$$
* **Trường hợp 2 (Lệch làm tròn tiền tệ $\le 1.000$đ)**:
  Hệ thống tự động cân chỉnh về `totalAmount` in trên hóa đơn.
* **Trường hợp 3 (Lệch nghiêm trọng $> 5\%$)**:
  Hệ thống vẫn giữ giá trị `totalAmount`, nhưng gán cờ `needsReview = true` và hiển thị cảnh báo viền vàng trên ứng dụng di động để người dùng đối chiếu lại ảnh gốc.

---

## 7. SƠ ĐỒ TUẦN TỰ CHI TIẾT TOÀN HỆ THỐNG (END-TO-END SEQUENCE DIAGRAM)

```mermaid
sequenceDiagram
    autonumber
    actor User as 👤 Người dùng
    participant MB as 📱 Flutter Mobile (finora_mb)
    participant BE as 🌐 Backend API (finora_be)
    participant CDN as ☁️ Cloudinary Storage
    participant AI as 🧠 AI Service (finora_ai)
    participant Gemini as ✨ Google Gemini API

    User->>MB: Mở Camera HUD Locket & Bấm nút chụp
    MB->>MB: Hiển thị Preview ảnh vuông 1:1
    User->>MB: Bấm nút "Xác nhận" (màu xanh hệ thống)
    
    MB->>BE: POST /api/v1/ocr/scan-receipt (Upload File / Multipart)
    BE->>CDN: Tải ảnh lên thư mục 'finora/receipts'
    CDN-->>BE: Trả về secureUrl (https://res.cloudinary.com/...)
    
    BE->>AI: POST /ocr/process (imageUrl, userId, userCategories)
    
    rect rgb(240, 248, 255)
        note right of AI: Pipeline Nhận Dạng PaddleOCR
        AI->>AI: Tiền xử lý (CLAHE + Deskew)
        AI->>AI: DBNet Text Detection -> Hộp chữ Bounding Boxes
        AI->>AI: SVTR Text Recognition -> Ký tự tiếng Việt có dấu
        AI->>AI: Spatial Reconstruction -> Dòng văn bản theo thứ tự
    end

    rect rgb(255, 250, 240)
        note right of AI: Pipeline Chuẩn Hóa Gemini Flash
        AI->>Gemini: POST generateContent (Prompt + Raw Texts + Categories + JSON Schema)
        Gemini-->>AI: Trả về JSON Struct (Merchant, Date, Amount, Items, CategoryId)
    end

    AI->>AI: Kiểm chứng số học (Sum of items vs TotalAmount)
    AI-->>BE: Trả về DTO kết quả chuẩn hóa
    BE-->>MB: HTTP 200 OK (ReceiptScanResultDto)

    MB->>MB: Điều hướng vào CreateTransactionScreen
    MB->>MB: Tự động điền Form (Số tiền, Danh mục, Ghi chú, Ảnh TopBanner)
    MB-->>User: Giao diện sẵn sàng, người dùng kiểm tra & bấm "Lưu giao dịch"
```

---

## 8. ĐẶC TẢ API CONTRACT (REQUEST / RESPONSE DTO)

### 8.1. Endpoint quét hóa đơn
* **Method**: `POST`
* **URL**: `/api/v1/ocr/scan-receipt`
* **Content-Type**: `multipart/form-data`
* **Headers**: `Authorization: Bearer <JWT_ACCESS_TOKEN>`

### 8.2. Request Payload
```http
POST /api/v1/ocr/scan-receipt HTTP/1.1
Host: api.finora.vn
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6...
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary7MA4YWxkTrZu0gW

------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="file"; filename="receipt_camera_179569.jpg"
Content-Type: image/jpeg

[BINARY IMAGE BYTES]
------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="preferredWalletId"

w-default-01
------WebKitFormBoundary7MA4YWxkTrZu0gW--
```

### 8.3. Response Payload (200 OK)
```json
{
  "success": true,
  "statusCode": 200,
  "message": "Quét và phân tích hóa đơn thành công",
  "data": {
    "receiptUrl": "https://res.cloudinary.com/finora/image/upload/v179569/receipts/rec_98231.jpg",
    "extractedData": {
      "merchantName": "Highlands Coffee - Landmark 81",
      "transactionDate": "2026-11-26T14:20:00.000Z",
      "totalAmount": 99000,
      "currency": "VND",
      "suggestedCategoryId": "cat-coffee-003",
      "suggestedCategoryName": "Cà phê & Đồ uống",
      "paymentMethod": "BANK_TRANSFER",
      "invoiceNumber": "HD-091823",
      "confidenceScore": 0.98,
      "needsReview": false,
      "items": [
        {
          "name": "Trà sen vàng (L)",
          "quantity": 1,
          "unitPrice": 55000,
          "totalPrice": 55000
        },
        {
          "name": "Phin sữa đá (M)",
          "quantity": 1,
          "unitPrice": 44000,
          "totalPrice": 44000
        }
      ],
      "note": "Highlands Coffee: Trà sen vàng (L), Phin sữa đá (M)"
    }
  },
  "timestamp": "2026-11-26T14:20:05.120Z"
}
```

---

## 9. CƠ CHẾ CHỊU LỖI, XỬ LÝ NGOẠI LỆ & FALLBACK (FAULT TOLERANCE)

Hệ thống thiết kế theo nguyên tắc **Graceful Degradation (Suy giảm mượt mà)** nhằm đảm bảo trải nghiệm người dùng không bao giờ bị gián đoạn:

| Trường hợp lỗi | Nguyên nhân | Cơ chế xử lý Fallback của FINORA |
| :--- | :--- | :--- |
| **Ảnh quá mờ / Không phát hiện được văn bản** | Chụp rung tay, thiếu sáng, giấy trắng tinh không có mực. | PaddleOCR trả về mảng rỗng -> Backend không gọi Gemini (tiết kiệm token). Trả về thông báo: *"Không nhận dạng được chữ trên ảnh. Vui lòng chụp rõ nét hơn hoặc nhập số tiền thủ công."* Chuyển sang form tạo giao dịch với ảnh đính kèm. |
| **Gemini API Timeout (> 5s) / Rate Limit 429** | Quá tải phía Google Cloud hoặc mất kết nối mạng quốc tế. | **Fallback sang Regex Heuristic Parser**: Sử dụng tập luật biểu thức chính quy tiếng Việt quét trực tiếp trên kết quả thô của PaddleOCR để tìm các cụm từ `TỔNG CỘNG`, `THANH TOÁN`, `TIỀN MẶT` để bắt số tiền lớn nhất. |
| **Hóa đơn viết tay (Handwritten receipt)** | Chữ viết tay nguệch ngoạc khó bóc tách bảng mặt hàng. | Nhận diện tổng tiền ở cuối hóa đơn, gán `items = []`, tự động đặt tên giao dịch là *"Hóa đơn viết tay"* để người dùng nhập thêm chi tiết nếu muốn. |
| **Cloudinary Upload thất bại** | Sự cố mạng CDN. | Ứng dụng client chuyển đổi ảnh sang dạng `Data URI (Base64)` để gửi trực tiếp phân tích, bảo đảm quy trình không bị dừng lại. |

---

## 10. TÍCH HỢP GIAO DIỆN ỨNG DỤNG MOBILE (`finora_mb`)

### 10.1. Màn hình Chụp ảnh Hóa đơn (`ReceiptCaptureScreen`)
* **Khung ngắm Squircle Locket hình vuông 1:1**: Bo tròn góc lớn 38px, loại bỏ laser giả lập để người dùng tập trung căn chỉnh chứng từ.
* **Nút chụp thật màu xanh thương hiệu (`AppColors.primary`)**: Bấm vào kích hoạt camera chụp thật của hệ thống.
* **Nút trợ sáng Flash & Nút lật camera trước/sau**: Cho phép điều chỉnh môi trường chụp đủ sáng.
* **Hai trạng thái rõ ràng**:
  - *Chưa chụp*: Khung ngắm tâm focus + Nút Shutter tròn to màu xanh.
  - *Đã chụp*: Hiển thị ảnh xem trước + Nút **Hủy bỏ** và Nút **Xác nhận** (màu xanh thương hiệu).

### 10.2. Chuyển tiếp sang Màn hình Thêm Giao dịch (`CreateTransactionScreen`)
Khi bấm **Xác nhận**:
1. Hiển thị Loading Overlay: *"Đang bóc tách thông tin hóa đơn với AI..."*.
2. Tự động chuyển tiếp vào `CreateTransactionScreen`.
3. Ảnh hóa đơn được gắn trang trọng trên `ReceiptTopBanner` ở đầu màn hình.
4. Trường **Số tiền giao dịch** tự động điền sẵn số tiền OCR tìm được (ví dụ `119.500 ₫`).
5. **Danh mục** được chọn sẵn theo dự đoán chính xác nhất của Gemini.
6. Trường **Ghi chú** được tóm tắt danh sách các mặt hàng đã mua.
7. Người dùng chỉ cần liếc mắt kiểm tra lại trong 1 giây và bấm **"Lưu giao dịch"**.

---
*Tài liệu đặc tả kiến trúc được lưu trữ chính thức tại: [QUY_TRINH_QUET_HOA_DON_OCR_PADDLEOCR_GEMINI.md](file:///f:/Project/FINORA/business%20logic/ai/QUY_TRINH_QUET_HOA_DON_OCR_PADDLEOCR_GEMINI.md)*
