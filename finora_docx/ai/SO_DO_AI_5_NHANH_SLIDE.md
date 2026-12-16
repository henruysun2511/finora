# SƠ ĐỒ LUỒNG AI 5 NHÁNH FINORA (SLIDE PRESENTATION)

> **Tài liệu trực quan hóa 5 nhánh xử lý của Trợ lý AI (Nora AI Mascot)**  
> **Dành cho:** Trình chiếu Slide, Báo cáo đồ án, Tài liệu kiến trúc hệ thống

---

## 1. Sơ Đồ Mermaid 5 Nhánh Xử Lý (Slide-Ready)

```mermaid
flowchart TD
    %% ============================================================
    %% CẤU HÌNH PHONG CÁCH MÀU SẮC CHO SLIDE (THEME FINTECH)
    %% ============================================================
    classDef inputStyle fill:#0F172A,stroke:#38BDF8,stroke-width:2px,color:#FFFFFF;
    classDef nlpStyle fill:#1E293B,stroke:#0072D6,stroke-width:2.5px,color:#FFFFFF;
    
    classDef b1Style fill:#052E16,stroke:#10B981,stroke-width:2px,color:#FFFFFF;
    classDef b2Style fill:#1E1B4B,stroke:#8B5CF6,stroke-width:2px,color:#FFFFFF;
    classDef b3Style fill:#1E3A8A,stroke:#3B82F6,stroke-width:2px,color:#FFFFFF;
    classDef b4Style fill:#3B0764,stroke:#D946EF,stroke-width:2px,color:#FFFFFF;
    classDef b5Style fill:#451A03,stroke:#F59E0B,stroke-width:2px,color:#FFFFFF;

    classDef dataStyle fill:#0A0A0A,stroke:#64748B,stroke-width:2px,stroke-dasharray: 4 4,color:#FFFFFF;
    classDef outStyle fill:#18181B,stroke:#E2E8F0,stroke-width:1.5px,color:#FFFFFF;

    %% ============================================================
    %% 1. TẦNG ĐẦU VÀO ĐA PHƯƠNG THỨC
    %% ============================================================
    subgraph IN ["1. ĐẦU VÀO ĐA PHƯƠNG THỨC (MULTI-MODAL INPUT)"]
        direction LR
        InVoice["🎤 Giọng nói<br/><i>(PhoWhisper STT)</i>"]:::inputStyle
        InText["💬 Tin nhắn Text<br/><i>(Tự nhiên)</i>"]:::inputStyle
        InBill["📸 Ảnh hóa đơn<br/><i>(VietOCR)</i>"]:::inputStyle
    end

    %% ============================================================
    %% 2. TẦNG NÃO BỘ PHÂN LOẠI Ý ĐỊNH
    %% ============================================================
    subgraph NLP ["2. BỘ NÃO PHÂN LOẠI Ý ĐỊNH (INTENT CLASSIFIER)"]
        Router{"🤖 Phân Loại Ý Định<br/><b>(PhoBERT / Rule-based)</b><br/>Độ tin cậy > 0.7"}:::nlpStyle
    end

    IN --> Router

    %% ============================================================
    %% 3. TẦNG 5 NHÁNH XỬ LÝ NGHIỆP VỤ (5 BUSINESS BRANCHES)
    %% ============================================================
    subgraph BRANCHES ["3. ĐẶC TẢ 5 NHÁNH NGHIỆP VỤ CHUYÊN BIỆT"]
        
        %% Nhánh 1
        subgraph B1 ["NHÁNH 1: GHI CHÉP GIAO DỊCH"]
            B1_Action["✍️ <b>ADD_TRANSACTION</b><br/>Bóc tách: Tiền, Danh mục, Tài khoản<br/>Tạo thẻ nháp PendingAction (15 phút)"]:::b1Style
        end

        %% Nhánh 2
        subgraph B2 ["NHÁNH 2: TRUY VẤN & PHÂN TÍCH"]
            B2_Action["📊 <b>QUERY_SPENDING</b><br/>QueryPlanner + 10 Canned Queries<br/><i>(Biểu đồ tròn, cột, 50/30/20, Sổ nợ)</i>"]:::b2Style
        end

        %% Nhánh 3
        subgraph B3 ["NHÁNH 3: TƯ VẤN & CHITCHAT"]
            B3_Action["🎭 <b>CHITCHAT / ADVICE</b><br/>Mascot Advice & Tone Service<br/><i>(7 linh vật cá nhân hóa theo AssetTier)</i>"]:::b3Style
        end

        %% Nhánh 4
        subgraph B4 ["NHÁNH 4: NGOÀI PHẠM VI"]
            B4_Action["🚫 <b>OUT_OF_SCOPE</b><br/>Nhận diện câu hỏi không liên quan<br/><i>(Từ chối lịch sự, hướng về tài chính)</i>"]:::b4Style
        end

        %% Nhánh 5
        subgraph B5 ["NHÁNH 5: Ý ĐỊNH MƠ HỒ"]
            B5_Action["❓ <b>INTENT_UNCLEAR</b><br/>Confidence thấp hoặc câu nói cụt ngủn<br/><i>(Sinh câu hỏi làm rõ + Nút gợi ý)</i>"]:::b5Style
        end
    end

    %% Điều hướng 5 nhánh
    Router -->|"1. Ý định chi tiêu"| B1_Action
    Router -->|"2. Ý định tra cứu"| B2_Action
    Router -->|"3. Tâm sự / Lời khuyên"| B3_Action
    Router -->|"4. Lạc đề (thời tiết, code...)"| B4_Action
    Router -->|"5. Không rõ nghĩa"| B5_Action

    %% ============================================================
    %% 4. TẦNG DỮ LIỆU THỰC TẾ (CHỐNG ẢO GIÁC SỐ DƯ)
    %% ============================================================
    subgraph DATA ["4. DỮ LIỆU & BẢO MẬT"]
        DB[("🛡️ <b>PostgreSQL Database</b><br/>- Giao dịch thực tế<br/>- Dashboard Service SQL<br/><i>(Zero-Hallucination)</i>")]:::dataStyle
    end

    B1_Action -->|"Chỉ ghi khi User ấn Xác nhận"| DB
    B2_Action <-->|"Truy vấn SQL số dư & chi tiêu thực"| DB
    B3_Action -.->|"Đọc ngữ cảnh tài chính ví"| DB

    %% ============================================================
    %% 5. TẦNG KẾT XUẤT CHO CLIENT (FLUTTER)
    %% ============================================================
    subgraph OUT ["5. GIAO DIỆN PHẢN HỒI (CLIENT UI)"]
        direction LR
        Out1["🃏 <b>Thẻ duyệt 2 lớp</b><br/>(Xác nhận / Sửa / Hủy)"]:::outStyle
        Out2["📈 <b>Biểu đồ FL Chart</b><br/>(Tròn / Cột / Heatmap)"]:::outStyle
        Out3["💬 <b>Lời khuyên Mascot</b><br/>(7 giọng điệu riêng)"]:::outStyle
        Out4["💡 <b>Quick Action Chips</b><br/>(Các nút bấm gợi ý)"]:::outStyle
    end

    B1_Action --> Out1
    B2_Action --> Out2
    B3_Action & B4_Action --> Out3
    B5_Action --> Out4
```

---

## 2. Bảng Tóm Tắt 5 Nhánh Nghiệp Vụ

| Nhánh Ý định | Cơ chế Nhận diện | Xử lý Backend | Kết quả Client |
| :--- | :--- | :--- | :--- |
| **1. `ADD_TRANSACTION`** | PhoBERT NLP + Regex tiền & ví | Tạo thẻ nháp `PendingAction` | Thẻ giao dịch tương tác 2 lớp (Xác nhận / Sửa / Hủy) |
| **2. `QUERY_SPENDING`** | PhoBERT NLP + Từ khóa thời gian / danh mục | `QueryPlanner` gọi 1 trong 10 hàm Canned Query | Biểu đồ trực quan FL Chart (Tròn, Cột, Heatmap) |
| **3. `CHITCHAT / ADVICE`** | Nhận diện câu chào hỏi, lời khuyên tài chính | `MascotToneService` (Gemini 2.5 Flash) | Tin nhắn văn bản chuẩn tính cách 7 Mascot |
| **4. `OUT_OF_SCOPE`** | Nhận diện câu hỏi ngoài phạm vi (thời tiết, code...) | `OutScopeHandler` từ chối lịch thiệp | Tin nhắn từ chối khéo léo & định hướng về dòng tiền |
| **5. `INTENT_UNCLEAR`** | Confidence < 0.7 hoặc câu nói cụt ngủn ("tiền bạc") | Tạo câu hỏi làm rõ + sinh `clarifyActions` | Bong bóng chat kèm các nút bấm Quick Action Chips |

