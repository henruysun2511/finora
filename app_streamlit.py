import os
import sys

# Khắc phục lỗi xung đột protobuf giữa PaddlePaddle và Streamlit
os.environ["PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION"] = "python"

import asyncio
from pathlib import Path
import streamlit as st

# Thêm thư mục gốc vào sys.path để import được app.*
ROOT_DIR = Path(__file__).parent.resolve()
sys.path.append(str(ROOT_DIR))


from app.core.config import settings
from app.services.llm.gemini_svc import GeminiClient
from app.services.ocr.paddle_service import ocr_service
from app.services.llm.prompts import PERSONA_PROMPTS

# Cấu hình trang Streamlit
st.set_page_config(
    page_title="AI Expense Studio - Test Lab",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS để giao diện đẹp, hiện đại, dark mode xịn sò
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 800;
        background: linear-gradient(120deg, #6366f1, #a855f7, #ec4899);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        color: #94a3b8;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: #1e293b;
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 16px;
        margin-bottom: 12px;
    }
    .persona-badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.8rem;
        font-weight: 600;
        background: rgba(99, 102, 241, 0.15);
        color: #818cf8;
        border: 1px solid rgba(99, 102, 241, 0.3);
    }
    .bill-box {
        background: #ffffff;
        color: #0f172a;
        padding: 24px;
        border-radius: 12px;
        font-family: 'Courier New', Courier, monospace;
        box-shadow: 0 10px 25px rgba(0,0,0,0.3);
    }
    .bill-header {
        text-align: center;
        border-bottom: 2px dashed #94a3b8;
        padding-bottom: 12px;
        margin-bottom: 14px;
    }
    .bill-total {
        font-size: 1.3rem;
        font-weight: 800;
        color: #4f46e5;
        border-top: 2px dashed #94a3b8;
        padding-top: 10px;
        margin-top: 10px;
        display: flex;
        justify-content: space-between;
    }
</style>
""", unsafe_allow_html=True)

# Khởi tạo Gemini Client trong Session State
if "gemini_client" not in st.session_state:
    st.session_state.gemini_client = GeminiClient()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

import concurrent.futures

def run_async(coro):
    """Helper chạy async coroutine độc lập qua ThreadPoolExecutor mà không cần cài thêm thư viện phụ."""
    with concurrent.futures.ThreadPoolExecutor(max_workers=1) as executor:
        future = executor.submit(lambda: asyncio.run(coro))
        return future.result()


# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("### ⚡ AI Expense Studio")
    st.caption("Microservice Kiểm Thử Toàn Diện")
    st.divider()

    menu = st.radio(
        "Chọn tính năng kiểm tra:",
        [
            "📸 1. Nhận Diện Hóa Đơn (OCR)",
            "🎙️ 2. Voice Bóc Tách Chi Tiêu",
            "🤖 3. Chatbot Đa Cá Tính (Persona)",
            "📩 4. Phân Tích SMS Ngân Hàng",
        ],
        index=0
    )

    st.divider()
    st.markdown("#### ⚙️ Cấu Hình Bối Cảnh")
    user_balance = st.number_input(
        "Số dư tài khoản ví (VND):",
        value=85000,
        step=10000,
        format="%d",
        help="Bối cảnh số dư để Persona AI phản hồi tương ứng"
    )
    monthly_budget = st.number_input(
        "Ngân sách chi tiêu tháng (VND):",
        value=3000000,
        step=500000,
        format="%d"
    )

    st.divider()
    st.caption(f"🧠 Model: `{settings.gemini_model}`")
    st.caption(f"🎙️ Audio Model: `{settings.gemini_voice_model}`")

# ==================== TAB 1: OCR HÓA ĐƠN ====================
if menu == "📸 1. Nhận Diện Hóa Đơn (OCR)":
    st.markdown('<div class="main-header">📸 Nhận Diện Hóa Đơn (OCR)</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Chụp ảnh từ Camera/Webcam hoặc tải ảnh hóa đơn lên để PaddleOCR trích xuất chữ và Gemini bóc tách cấu trúc.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.2], gap="large")

    with col1:
        st.markdown("#### 1. Nguồn Ảnh Hóa Đơn")
        input_method = st.radio("Cách cung cấp ảnh:", ["📸 Chụp từ Webcam / Camera", "📁 Tải ảnh từ máy", "🖼️ Dùng ảnh mẫu có sẵn"], horizontal=True)

        image_bytes = None

        if input_method == "📸 Chụp từ Webcam / Camera":
            camera_pic = st.camera_input("Hướng camera vào hóa đơn và bấm Chụp:")
            if camera_pic:
                image_bytes = camera_pic.getvalue()

        elif input_method == "📁 Tải ảnh từ máy":
            uploaded_file = st.file_uploader("Chọn ảnh hóa đơn (JPG, PNG, WEBP):", type=["jpg", "jpeg", "png", "webp"])
            if uploaded_file:
                image_bytes = uploaded_file.getvalue()
                st.image(image_bytes, caption="Ảnh đã chọn", use_container_width=True)

        elif input_method == "🖼️ Dùng ảnh mẫu có sẵn":
            sample_dir = ROOT_DIR / "tests" / "images"
            if sample_dir.exists():
                samples = list(sample_dir.glob("*.jpg")) + list(sample_dir.glob("*.png")) + list(sample_dir.glob("*.jpeg"))
                if samples:
                    selected_sample = st.selectbox("Chọn ảnh mẫu:", samples, format_func=lambda x: x.name)
                    if selected_sample:
                        image_bytes = selected_sample.read_bytes()
                        st.image(image_bytes, caption=f"Ảnh mẫu: {selected_sample.name}", use_container_width=True)
                else:
                    st.info("Chưa có ảnh trong thư mục tests/images/")
            else:
                st.info("Thư mục tests/images/ không tồn tại.")

        btn_ocr = st.button("🚀 Bóc Tách Hóa Đơn Bằng AI", type="primary", use_container_width=True, disabled=(image_bytes is None))

    with col2:
        st.markdown("#### 2. Kết Quả Bóc Tách")
        if btn_ocr and image_bytes:
            with st.spinner("⏳ Bước 1/2: PaddleOCR đang nhận diện chữ tiếng Việt từ ảnh..."):
                try:
                    ocr_text = ocr_service.process_image(image_bytes)
                except Exception as e:
                    st.error(f"Lỗi PaddleOCR: {e}")
                    ocr_text = None

            if ocr_text:
                with st.spinner("⏳ Bước 2/2: Gemini AI đang phân tích dữ liệu hóa đơn..."):
                    try:
                        receipt_data = run_async(st.session_state.gemini_client.parse_receipt(ocr_text))
                        
                        # Hiển thị dạng Bill giấy đẹp mắt
                        st.markdown(f"""
                        <div class="bill-box">
                            <div class="bill-header">
                                <h3 style="margin:0; font-size:1.4rem;">{receipt_data.merchant_name or "HÓA ĐƠN BÁN LẺ"}</h3>
                                <p style="margin:4px 0; font-size:0.85rem; color:#475569;">{receipt_data.merchant_address or ""}</p>
                                {f'<p style="margin:2px 0; font-weight:600;">Khách hàng: {receipt_data.customer_name}</p>' if receipt_data.customer_name else ''}
                            </div>
                        """, unsafe_allow_html=True)

                        # Bảng chi tiết mặt hàng
                        if receipt_data.items:
                            items_display = []
                            for it in receipt_data.items:
                                items_display.append({
                                    "Mặt hàng": it.name or "N/A",
                                    "SL": it.quantity if it.quantity is not None else 1,
                                    "Đơn giá (VND)": f"{it.unit_price:,.0f}" if it.unit_price else "-",
                                    "Thành tiền (VND)": f"{it.total:,.0f}" if it.total else "-"
                                })
                            st.table(items_display)
                        else:
                            st.write("*(Không phát hiện danh sách món)*")

                        curr = receipt_data.currency or "VND"
                        subtotal_str = f"{receipt_data.subtotal:,.0f} {curr}" if receipt_data.subtotal else "-"
                        tax_str = f"{receipt_data.tax:,.0f} {curr}" if receipt_data.tax else "0 đ"
                        total_str = f"{receipt_data.total_amount:,.0f} {curr}" if receipt_data.total_amount else "0 đ"

                        st.markdown(f"""
                            <div style="font-size:0.9rem; line-height:1.6; margin-top:10px;">
                                <div style="display:flex; justify-content:space-between;"><span>Tạm tính:</span> <span>{subtotal_str}</span></div>
                                <div style="display:flex; justify-content:space-between;"><span>Thuế VAT:</span> <span>{tax_str}</span></div>
                                <div class="bill-total"><span>TỔNG THANH TOÁN:</span> <span>{total_str}</span></div>
                            </div>
                        """, unsafe_allow_html=True)

                        if receipt_data.bank_name or receipt_data.bank_account_number:
                            st.markdown(f"""
                            <div style="margin-top:14px; padding:10px; background:#f1f5f9; border-radius:8px; font-size:0.85rem; border:1px solid #cbd5e1;">
                                <strong>💳 Thông tin chuyển khoản:</strong><br>
                                Ngân hàng: <b>{receipt_data.bank_name or '-'}</b><br>
                                Chủ TK: <b>{receipt_data.bank_account_name or '-'}</b><br>
                                Số TK: <b>{receipt_data.bank_account_number or '-'}</b>
                            </div>
                            """, unsafe_allow_html=True)

                        st.markdown('</div>', unsafe_allow_html=True)

                        # Tabs xem Raw OCR Text và JSON
                        with st.expander("🔍 Xem Raw OCR Text & JSON Output"):
                            tab_raw, tab_json = st.tabs(["Văn bản PaddleOCR", "JSON Structured Data"])
                            with tab_raw:
                                st.text_area("PaddleOCR text trích xuất được:", value=ocr_text, height=200)
                            with tab_json:
                                st.json(receipt_data.model_dump())

                    except Exception as e:
                        st.error(f"Lỗi Gemini bóc tách hóa đơn: {e}")
            else:
                st.warning("PaddleOCR không nhận diện được chữ nào từ ảnh này. Vui lòng thử ảnh rõ nét hơn.")
        else:
            st.info("👈 Hãy chọn hoặc chụp một ảnh hóa đơn bên trái rồi bấm **Bóc Tách Hóa Đơn Bằng AI**.")


# ==================== TAB 2: VOICE BÓC TÁCH ====================
elif menu == "🎙️ 2. Voice Bóc Tách Chi Tiêu":
    st.markdown('<div class="main-header">🎙️ Voice Bóc Tách Chi Tiêu</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Mô hình Gemini Audio tự động lắng nghe giọng nói tiếng Việt, nhận diện tiếng lóng (cành, củ, lít, k) và quy đổi ngoại tệ.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.2], gap="large")

    with col1:
        st.markdown("#### 1. Thu Âm Hoặc Tải File Audio")
        voice_source = st.radio("Chọn nguồn âm thanh:", ["🎙️ Ghi âm trực tiếp (Microphone)", "📁 Tải file âm thanh (.mp3, .wav, .m4a)", "🎵 Dùng file âm thanh mẫu (test_voice.mp3)"], horizontal=False)

        audio_bytes = None
        audio_mime = "audio/mp3"

        if voice_source == "🎙️ Ghi âm trực tiếp (Microphone)":
            if hasattr(st, "audio_input"):
                audio_mic = st.audio_input("Bấm micro để ghi âm lời nói của bạn:")
                if audio_mic:
                    audio_bytes = audio_mic.getvalue()
                    audio_mime = "audio/wav"
            else:
                st.info("Trình duyệt hỗ trợ tải file âm thanh bên dưới hoặc ghi âm bằng công cụ hệ thống.")

        elif voice_source == "📁 Tải file âm thanh (.mp3, .wav, .m4a)":
            uploaded_audio = st.file_uploader("Chọn file audio:", type=["mp3", "wav", "m4a", "ogg"])
            if uploaded_audio:
                audio_bytes = uploaded_audio.getvalue()
                audio_mime = uploaded_audio.type or "audio/mp3"
                st.audio(audio_bytes, format=audio_mime)

        elif voice_source == "🎵 Dùng file âm thanh mẫu (test_voice.mp3)":
            sample_voice = ROOT_DIR / "tests" / "test_voice.mp3"
            if sample_voice.exists():
                audio_bytes = sample_voice.read_bytes()
                audio_mime = "audio/mp3"
                st.audio(audio_bytes, format="audio/mp3")
                st.caption(f"Đã nạp file mẫu: `{sample_voice.name}`")
            else:
                st.info("File tests/test_voice.mp3 không tồn tại.")

        st.markdown("""
        **💡 Câu nói mẫu khuyên dùng để test độ nhạy của AI:**
        - *"Hôm nay ăn bát phở bò tái lăn 55 cành với cốc trà đá 5k"*
        - *"Mua một đôi giày 1 triệu 2 với 3 đôi tất 50k"*
        - *"Mua cái áo thun 50 đô và cái nón 100 cành"*
        - *"Đổ xăng xe hết một lít với thay dầu nhớt 150k"*
        """)

        btn_voice = st.button("⚡ Phân Tích Giọng Nói Chi Tiêu", type="primary", use_container_width=True, disabled=(audio_bytes is None))

    with col2:
        st.markdown("#### 2. Kết Quả Bóc Tách Hóa Đơn")
        if btn_voice and audio_bytes:
            with st.spinner("⏳ Gemini Audio đang phân tích âm thanh, bóc tách khoản chi và chuẩn hóa tiền tệ..."):
                try:
                    receipt = run_async(st.session_state.gemini_client.parse_voice_receipt(audio_bytes, audio_mime))
                    
                    st.success("Bóc tách thành công từ giọng nói!")
                    curr = receipt.currency or "VND"
                    
                    col_m1, col_m2 = st.columns(2)
                    with col_m1:
                        st.metric(label="Tổng số tiền nhận diện", value=f"{receipt.total_amount:,.0f} {curr}" if receipt.total_amount else "0 VND")
                    with col_m2:
                        st.metric(label="Cửa hàng / Người bán", value=receipt.merchant_name or "Không nhắc đến")

                    st.markdown("##### Danh sách các món / khoản chi:")
                    if receipt.items:
                        items_table = []
                        for it in receipt.items:
                            items_table.append({
                                "Mặt hàng": it.name or "Khoản chi",
                                "Số lượng": it.quantity if it.quantity is not None else 1,
                                "Đơn giá": f"{it.unit_price:,.0f} {curr}" if it.unit_price else "-",
                                "Thành tiền": f"{it.total:,.0f} {curr}" if it.total else "-"
                            })
                        st.table(items_table)
                    else:
                        st.write("*(Không có chi tiết mặt hàng)*")

                    with st.expander("🔍 Xem cấu trúc JSON Output"):
                        st.json(receipt.model_dump())

                except Exception as e:
                    st.error(f"Lỗi bóc tách âm thanh: {e}")
        else:
            st.info("👈 Hãy ghi âm hoặc chọn file audio bên trái rồi bấm **Phân Tích Giọng Nói Chi Tiêu**.")


# ==================== TAB 3: CHATBOT ĐA CÁ TÍNH ====================
elif menu == "🤖 3. Chatbot Đa Cá Tính (Persona)":
    st.markdown('<div class="main-header">🤖 Chatbot Tư Vấn Tài Chính Đa Cá Tính</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tương tác trực tiếp với các tính cách AI khác nhau. AI sẽ dựa vào số dư ví thực tế để đưa ra phản ứng và lời khuyên chuẩn xác.</div>', unsafe_allow_html=True)

    # Chọn Mascot (7 Linh vật tài chính của Finora)
    persona_options = {
        "nora": ("⚡ Nora - HLV Đời Sống (5M-20M)", "Mascot chính. Cân bằng giữa tận hưởng cuộc sống và kỷ luật 50/30/20."),
        "ash": ("🕸️ Ash - Kẻ Sinh Tồn (< 0 VND)", "Đang nợ nần! Hoảng loạn, cẩn trọng thái quá, thắt lưng buộc bụng tuyệt đối để trả nợ."),
        "penny": ("🐷 Penny - Kế Toán Săn Sale (0-1M)", "Khởi đầu chật vật. Tỉ mỉ, chi li, nữ hoàng săn voucher freeship, đếm từng đồng lẻ."),
        "sage": ("🌱 Sage - Người Làm Vườn (1M-5M)", "Đủ sống đang vươn lên. Ấm áp, kiên nhẫn, chăm sóc mầm cây tài chính mỗi ngày."),
        "jade": ("📈 Jade - Chiến Lược Gia (20M-100M)", "Khá giả, tích lũy tốt. Dùng tiền đẻ ra tiền, ghét tiền nằm im, dùng tiền mua lại thời gian."),
        "ruby": ("👑 Ruby - Quý Cô Hưởng Thụ (100M-500M)", "Thượng lưu giàu có. Sang chảnh, tinh tế, thích đồ Auth và trải nghiệm cao cấp 💳."),
        "bellingham": ("🎩 Bellingham - Chủ Tịch (500M+)", "Tài phiệt siêu giàu. Tư duy vĩ mô, đa dạng hóa danh mục đầu tư mạo hiểm và bất động sản."),
        "custom": ("🎭 Tự Tùy Biến (Custom)", "Nhập System Prompt riêng của bạn để định hình bất kỳ nhân vật nào.")
    }

    selected_p_key = st.selectbox(
        "Chọn tính cách trợ lý AI:",
        list(persona_options.keys()),
        format_func=lambda k: f"{persona_options[k][0]} — {persona_options[k][1]}"
    )

    custom_prompt = None
    if selected_p_key == "custom":
        custom_prompt = st.text_area(
            "Nhập System Prompt tùy biến của bạn:",
            value="Bạn là một cố vấn tài chính người ngoài hành tinh đến từ sao Hỏa, rất ngạc nhiên trước thói quen tiêu tiền bằng giấy của người Trái Đất..."
        )

    # Context Bar
    col_c1, col_c2, col_c3 = st.columns([1, 1, 1])
    with col_c1:
        st.info(f"💰 Số dư ví hiện tại: **{user_balance:,.0f} VND**")
    with col_c2:
        st.info(f"🎯 Ngân sách tháng: **{monthly_budget:,.0f} VND**")
    with col_c3:
        if st.button("🔄 Làm mới cuộc trò chuyện"):
            st.session_state.chat_history = []
            st.rerun()

    # Gợi ý nhanh
    st.markdown("**Gợi ý tin nhắn thử nghiệm:**")
    quick_col1, quick_col2, quick_col3 = st.columns(3)
    quick_msg = None
    if quick_col1.button("🧋 Vừa order cốc trà sữa 70k full topping"):
        quick_msg = "Tôi vừa order một cốc trà sữa 70k full topping uống cho sướng mồm."
    if quick_col2.button("🍜 Ví còn 50k, làm sao sống qua tuần này?"):
        quick_msg = "Ví tôi hiện tại chỉ còn đúng 50k thôi, làm thế nào để sống sót qua tuần này đây?"
    if quick_col3.button("📊 Lương 12 củ nên tiết kiệm thế nào?"):
        quick_msg = "Tháng này lương tôi 12 triệu thì nên phân bổ chi tiêu và tiết kiệm như thế nào là hợp lý?"

    # Hiển thị lịch sử chat
    for chat in st.session_state.chat_history:
        with st.chat_message(chat["role"], avatar="👤" if chat["role"] == "user" else "🤖"):
            st.markdown(chat["content"])

    # Xử lý input từ chat hoặc gợi ý
    user_prompt = st.chat_input("Nhập câu hỏi hoặc tâm sự về chi tiêu...")
    if quick_msg:
        user_prompt = quick_msg

    if user_prompt:
        # Thêm câu hỏi vào UI
        st.session_state.chat_history.append({"role": "user", "content": user_prompt})
        with st.chat_message("user", avatar="👤"):
            st.markdown(user_prompt)

        # Gọi Gemini
        with st.chat_message("assistant", avatar="🤖"):
            with st.spinner("Đang phản hồi theo tính cách..."):
                try:
                    reply = run_async(
                        st.session_state.gemini_client.chat_persona(
                            message=user_prompt,
                            persona=selected_p_key,
                            custom_system_prompt=custom_prompt,
                            user_balance=user_balance,
                            monthly_budget=monthly_budget,
                            history=st.session_state.chat_history[:-1]
                        )
                    )
                    st.markdown(reply)
                    st.session_state.chat_history.append({"role": "assistant", "content": reply})
                except Exception as e:
                    st.error(f"Lỗi gọi Gemini: {e}")


# ==================== TAB 4: PHÂN TÍCH SMS NGÂN HÀNG ====================
elif menu == "📩 4. Phân Tích SMS Ngân Hàng":
    st.markdown('<div class="main-header">📩 Phân Tích SMS Biến Động Số Dư</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Trích xuất giao dịch từ tin nhắn SMS thông báo biến động số dư ngân hàng (VCB, Techcombank, MB, ACB, TPBank...).</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1.2], gap="large")

    with col1:
        st.markdown("#### 1. Nhập Tin Nhắn SMS")
        sample_choice = st.selectbox(
            "Chọn tin nhắn mẫu:",
            [
                "Tự nhập tin nhắn",
                "Vietcombank (Chi ăn uống Highland)",
                "MBBank (Nhận lương công ty)",
                "Techcombank (Thanh toán tiền điện nước)"
            ]
        )

        sms_default = ""
        if sample_choice == "Vietcombank (Chi ăn uống Highland)":
            sms_default = "VCB: -250,000VND vao 12:30 20/09/2026. SD: 4,520,000VND. ND: Thanh toan tien an trua Highland Coffee tai toa nha Landmark"
        elif sample_choice == "MBBank (Nhận lương công ty)":
            sms_default = "MB: TK 123456789 GD: +15,000,000VND 10/09/26 09:15. So du: 18,250,000VND. ND: CONG TY ABC TRA LUONG THANG 9/2026"
        elif sample_choice == "Techcombank (Thanh toán tiền điện nước)":
            sms_default = "TCB: TK 1903889922 GD: -1,200,000VND 15/09/26 18:40. ND: TIEN DIEN NUOC THANG 9/2026"

        sms_text = st.text_area("Nội dung SMS:", value=sms_default, height=120, placeholder="Dán nội dung tin nhắn SMS vào đây...")
        btn_sms = st.button("⚡ Phân Tích SMS", type="primary", use_container_width=True, disabled=not sms_text.strip())

    with col2:
        st.markdown("#### 2. Dữ Liệu Bóc Tách Được")
        if btn_sms and sms_text.strip():
            with st.spinner("Đang bóc tách thông tin giao dịch..."):
                try:
                    res = run_async(st.session_state.gemini_client.parse_sms(sms_text.strip()))
                    
                    st.success("Đã phân tích xong!")
                    
                    col_s1, col_s2 = st.columns(2)
                    with col_s1:
                        st.metric("Ngân hàng", res.bank_name or "N/A")
                        st.metric("Số tiền giao dịch", f"{res.amount:,.0f} VND" if res.amount else "N/A")
                    with col_s2:
                        type_label = "Chi tiêu (Expense)" if res.transaction_type == "expense" else ("Thu nhập (Income)" if res.transaction_type == "income" else res.transaction_type)
                        st.metric("Loại giao dịch", type_label)
                        st.metric("Danh mục dự đoán", res.category or "Khác")

                    st.markdown(f"**Mô tả giao dịch:** `{res.description or 'N/A'}`")
                    if res.balance_after:
                        st.markdown(f"**Số dư sau GD:** `{res.balance_after:,.0f} VND`")

                    with st.expander("🔍 Xem cấu trúc JSON Output"):
                        st.json(res.model_dump())

                except Exception as e:
                    st.error(f"Lỗi phân tích SMS: {e}")
        else:
            st.info("👈 Dán tin nhắn SMS bên trái rồi bấm **Phân Tích SMS** để xem kết quả.")
