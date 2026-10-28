# pyrefly: ignore [missing-import]
import re
import unicodedata
from typing import Dict, Any, Optional
from app.services.llm.gemini_svc import GeminiClient

def strip_diacritics(text: str) -> str:
    """Loại bỏ dấu tiếng Việt để so khớp regex linh hoạt."""
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    return text.replace('đ', 'd').replace('Đ', 'D').lower()

class NLPService:
    def __init__(self):
        self._gemini = None

    @property
    def gemini(self) -> GeminiClient:
        if self._gemini is None:
            self._gemini = GeminiClient()
        return self._gemini

    # ─────────────────────────────────────────────────────────────────────────────
    # INTENT CLASSIFICATION (5 NHÁNH CHUẨN CỦA FINORA)
    # 1. add_transaction: Sinh giao dịch (chi tiêu, thu nhập, chuyển khoản)
    # 2. query_spending: Truy vấn chi tiêu (thống kê, báo cáo, bao nhiêu tiền)
    # 3. chitchat: Tán gẫu / Xin lời khuyên tài chính / Chào hỏi
    # 4. out_of_scope: Ngoài phạm vi tài chính (thời tiết, lập trình, tiền ảo, chính trị...)
    # 5. intent_unclear: Không rõ ý định (câu mơ hồ, ký tự rác, quá ngắn)
    # ─────────────────────────────────────────────────────────────────────────────
    def classify_intent_rule(self, text: str) -> Optional[Dict[str, Any]]:
        raw = (text or "").strip()
        norm = strip_diacritics(raw)

        # Nhánh 5: Không rõ ý định (Intent Unclear) - quá ngắn hoặc toàn ký tự đặc biệt
        if len(norm) <= 2 or re.match(r'^[?.!\s,]+$', raw):
            return {"intent": "intent_unclear", "confidence": 0.95}

        # Nhánh 4: Ngoài phạm vi (Out of Scope) - Các chủ đề không thuộc quản lý tài chính cá nhân
        out_of_scope_keywords = [
            r'\b(thoi tiet|du bao thoi tiet|nhiet do|mua hay nang)\b',
            r'\b(viet code|lap trinh|python|javascript|java|c\+\+|html|css|bug|fix bug)\b',
            r'\b(chinh tri|bau cu|tong thong|chu tich nuoc|chien tranh)\b',
            r'\b(bong da|ngoai hang anh|champions league|world cup|ti so|ket qua tran)\b',
            r'\b(cong thuc nau|cach nau|lam banh|che bien)\b',
            r'\b(bai tho|lam tho|viet van|dich sang tieng|giai toan|dao ham|tich phan)\b',
            r'\b(bitcoin|btc|eth|crypto|tien ao|forex|xo so|lo de|danh de|vietlott)\b',
        ]
        for p in out_of_scope_keywords:
            if re.search(p, norm):
                return {"intent": "out_of_scope", "confidence": 0.95}

        # Nhánh 2: Truy vấn chi tiêu / Báo cáo (Query Spending)
        query_spending_patterns = [
            r'\b(bao nhieu|nhieu nhat|so voi|so sanh|thong ke|bao cao|tong ket)\b',
            r'\b(tong chi|tong thu|so du|con lai|top|liet ke|danh sach giao dich|lich su giao dich)\b',
            r'\b(chi tieu thang|tieu het bao nhieu|tong tien da tieu|da chi|da tieu|ton bao nhieu)\b',
            r'\b(bieu do|danh muc nao|chi cho cai gi|ngan sach con lai|han muc con lai)\b',
            r'\b(xem|kiem tra)\s+(chi tieu|thu chi|bao cao|thong ke|so du|ngan sach)\b',
        ]
        for p in query_spending_patterns:
            if re.search(p, norm):
                return {"intent": "query_spending", "confidence": 0.95}

        # Nhánh 1: Sinh giao dịch (Add Transaction: Chi tiêu, Thu nhập, Chuyển khoản)
        # 1.a Thu nhập
        income_patterns = [
            r'\b(luong|nhan luong|tam ung|thuong|bonus|thu nhap|tien ve|hoan tien|cashback|duoc cho|duoc tang|doanh thu|tien lai|hoa hong|mung tuoi|li xi)\b',
            r'\b(nhan duoc|thu duoc|ban duoc|kiem duoc)\s+\d+',
            r'\b(bo|me|anh|chi|em|ban)\s+(cho|tang|chuyen)\s+\d+',
        ]
        for p in income_patterns:
            if re.search(p, norm):
                return {"intent": "add_transaction", "confidence": 0.95}

        # 1.b Chi tiêu / Chuyển khoản
        expense_verbs = r'\b(an|uong|mua|chi|tieu|dong|nap|mat|het|thanh toan|order|dat|chuyen khoan|chuyen tien|ck|tra no|gui tien)\b'
        money_words = r'(\d+\s*(k|canh|lit|cu|trieu|tr|nghin|ngan|dong|vnd)?|\b(tra sua|ca phe|com|pho|xang|tap hoa)\b)'
        if re.search(expense_verbs, norm) and (re.search(r'\d+', norm) or re.search(money_words, norm)):
            return {"intent": "add_transaction", "confidence": 0.95}

        # Mẫu nhanh: "phở bò 45k", "đổ xăng 50k", "mua áo 200k"
        if re.search(r'^[a-z\s]+?\s+\d+\s*(k|canh|lit|cu|tr|trieu|nghin|ngan)?$', norm.strip()):
            return {"intent": "add_transaction", "confidence": 0.92}

        # Nhánh 3: Tán gẫu / Xin lời khuyên (Chitchat)
        chitchat_patterns = [
            r'^(xin chao|chao ban|chao em|hello|hi|hey|alo|chao|ban la ai|ten gi|khoe khong)\b',
            r'\b(cam on|thank you|thanks|tam biet|bye|goodbye|ngu ngon)\b',
            r'\b(loi khuyen|tu van|nen tiet kiem|co nen mua|co nen chi|chi tieu hop ly|meo tiet kiem|lam sao de tiet kiem)\b',
        ]
        for p in chitchat_patterns:
            if re.search(p, norm):
                return {"intent": "chitchat", "confidence": 0.95}

        return None

    async def classify_intent(self, text: str) -> Dict[str, Any]:
        """Phân loại ý định chuẩn 5 nhánh FINORA (Rule-based ưu tiên + Gemini Fallback)."""
        rule_res = self.classify_intent_rule(text)
        if rule_res:
            return rule_res

        # Fallback Gemini nếu rule không khớp câu phức tạp
        try:
            prompt = f"""Bạn là bộ phân loại ý định tài chính cho ứng dụng FINORA.
Hãy phân loại câu người dùng vào đúng 1 trong 5 Intent sau:
1. add_transaction (Người dùng muốn thêm/ghi chép khoản chi tiêu, thu nhập, chuyển khoản)
2. query_spending (Người dùng muốn truy vấn, xem báo cáo, kiểm tra số dư, hỏi tháng này tiêu bao nhiêu)
3. chitchat (Người dùng chào hỏi, tán gẫu, cảm ơn hoặc xin lời khuyên tài chính)
4. out_of_scope (Nằm ngoài phạm vi quản lý tài chính: hỏi thời tiết, nhờ viết code, chính trị, thể thao, nấu ăn, giải toán)
5. intent_unclear (Không rõ ý định, câu cụt ngủn hoặc vô nghĩa)

Câu người dùng: "{text}"
Chỉ trả về JSON: {{"intent": "...", "confidence": 0.9}}"""
            res_text = await self.gemini.generate(prompt)
            match = re.search(r'\{.*\}', res_text, re.DOTALL)
            if match:
                import json
                data = json.loads(match.group(0))
                intent_val = data.get("intent", "intent_unclear").strip().lower()
                valid_intents = ["add_transaction", "query_spending", "chitchat", "out_of_scope", "intent_unclear"]
                if intent_val not in valid_intents:
                    intent_val = "intent_unclear"
                return {
                    "intent": intent_val,
                    "confidence": float(data.get("confidence", 0.85))
                }
        except Exception:
            pass

        return {"intent": "intent_unclear", "confidence": 0.50}

    # ─────────────────────────────────────────────────────────────────────────────
    # CATEGORY CLASSIFICATION
    # ─────────────────────────────────────────────────────────────────────────────
    def classify_category_rule(self, text: str) -> Optional[Dict[str, Any]]:
        norm = strip_diacritics(text)

        categories = {
            "Mua sắm": [
                r'\b(quan ao|ao so mi|so mi|ao thun|ao khoac|vay|dam|quan jean|giay|dep|tui xach|shopee|lazada|tiki|tiktok shop|sieu thi|tap hoa|my pham|son|kem duong|dong ho)\b',
                r'\b(dien thoai|laptop|ipad|tai nghe|chuot|ban phim|do gia dung|noi com|quat)\b',
            ],
            "Di chuyển": [
                r'\b(xang|do xang|grab|be|gojek|taxi|xe buyt|bus|ve tau|may bay|gui xe|sua xe|rua xe|thay nhot|cau duong|xe may)\b',
            ],
            "Ăn uống": [
                r'\b(pho|bun|(?<!so\s)mi|com|xoi|chao|banh mi|hu tieu|lau|nuong|bbq|pizza|kfc|lotteria|sushi)\b',
                r'\b(ca phe|cafe|cf|tra sua|tra|sinh to|nuoc ngot|bia|ruou|nhau|an trua|an sang|an toi|an dem|do an|snack)\b',
            ],
            "Hóa đơn & Tiện ích": [
                r'\b(tien dien|tien nuoc|tien mang|internet|wifi|tien nha|tien phong|nap the|nap dien thoai|4g|cuoc thue bao)\b',
            ],
            "Giải trí": [
                r'\b(xem phim|cinema|cgv|lotte|netflix|spotify|youtube|game|nap game|steam|du lich|khach san|homestay|bida|karaoke|bar|pub)\b',
            ],
            "Sức khỏe": [
                r'\b(thuoc|nha thuoc|kham benh|benh vien|bac si|nha khoa|rang|gym|yoga|the thao|chay bo|bao hiem)\b',
            ],
            "Giáo dục": [
                r'\b(hoc phi|tien hoc|khoa hoc|sach|vo|but|dong phuc|hoc tieng anh|ielts|toeic)\b',
            ],
            "Đầu tư": [
                r'\b(tiet kiem|gui tiet kiem|vang|chung khoan|co phieu|crypto|bitcoin|quy dau tu)\b',
            ],
        }

        for cat, patterns in categories.items():
            for p in patterns:
                if re.search(p, norm):
                    return {"category": cat, "confidence": 0.95}

        return None

    async def classify_category(self, text: str, candidates: Optional[list] = None) -> Dict[str, Any]:
        """Phân loại danh mục kết hợp Rule-based (ưu tiên) + Candidates + Gemini Fallback."""
        rule_res = self.classify_category_rule(text)
        if rule_res:
            cat = rule_res["category"]
            # Nếu có danh sách candidates của user, ưu tiên khớp chính xác hoặc gần đúng
            if candidates:
                norm_cat = strip_diacritics(cat)
                for cand in candidates:
                    if norm_cat in strip_diacritics(cand) or strip_diacritics(cand) in norm_cat:
                        return {"category": cand, "confidence": 0.95}
            return rule_res

        # Fallback Gemini nếu từ khóa lạ
        try:
            cand_str = "\n".join(f"- {c}" for c in candidates) if candidates else """- Ăn uống
- Di chuyển
- Mua sắm
- Hóa đơn & Tiện ích
- Giải trí
- Sức khỏe
- Giáo dục
- Đầu tư
- Khác"""
            prompt = f"""Hãy phân loại món/khoản chi tiêu sau vào đúng 1 trong các Danh mục sau:
{cand_str}

Nội dung: "{text}"
Chỉ trả về JSON: {{"category": "...", "confidence": 0.88}}"""
            res_text = await self.gemini.generate(prompt)
            match = re.search(r'\{.*\}', res_text, re.DOTALL)
            if match:
                import json
                data = json.loads(match.group(0))
                return {
                    "category": data.get("category", "Khác"),
                    "confidence": float(data.get("confidence", 0.85))
                }
        except Exception:
            pass

        fallback_cat = candidates[0] if (candidates and len(candidates) > 0) else "Khác"
        return {"category": fallback_cat, "confidence": 0.60}

nlp_service = NLPService()
