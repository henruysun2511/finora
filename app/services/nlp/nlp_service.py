# pyrefly: ignore [missing-import]
from collections import OrderedDict
from datetime import datetime, timedelta
import re
import time
import unicodedata
from typing import Dict, Any, Optional
from app.services.llm.gemini_svc import gemini_client


class _TTLCache:
    """Cache LRU + TTL gọn nhẹ trong bộ nhớ cho kết quả intent/category lặp lại."""

    def __init__(self, maxsize: int = 512, ttl_seconds: int = 600):
        self._maxsize = maxsize
        self._ttl = ttl_seconds
        self._data: OrderedDict[str, tuple[float, Dict[str, Any]]] = OrderedDict()

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        item = self._data.get(key)
        if not item:
            return None
        expires_at, val = item
        if time.monotonic() > expires_at:
            self._data.pop(key, None)
            return None
        self._data.move_to_end(key)
        return dict(val)

    def set(self, key: str, value: Dict[str, Any]) -> None:
        self._data[key] = (time.monotonic() + self._ttl, dict(value))
        self._data.move_to_end(key)
        if len(self._data) > self._maxsize:
            self._data.popitem(last=False)


def strip_diacritics(text: str) -> str:
    """Loại bỏ dấu tiếng Việt để so khớp regex linh hoạt."""
    text = unicodedata.normalize('NFD', text)
    text = ''.join(c for c in text if unicodedata.category(c) != 'Mn')
    return text.replace('đ', 'd').replace('Đ', 'D').lower()

class NLPService:
    def __init__(self):
        self._intent_cache = _TTLCache(maxsize=512, ttl_seconds=600)
        self._category_cache = _TTLCache(maxsize=512, ttl_seconds=600)

    @property
    def gemini(self):
        return gemini_client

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
        """Phân loại ý định chuẩn 5 nhánh FINORA (Rule-based + Cache + Gemini Structured JSON Fallback)."""
        rule_res = self.classify_intent_rule(text)
        if rule_res:
            return rule_res

        cache_key = strip_diacritics((text or "").strip())
        cached = self._intent_cache.get(cache_key)
        if cached:
            return cached

        # Fallback Gemini dùng response_schema (không parse regex)
        try:
            res = await self.gemini.classify_intent_json(text)
            intent_val = (res.intent or "intent_unclear").strip().lower()
            valid_intents = ["add_transaction", "query_spending", "chitchat", "out_of_scope", "intent_unclear"]
            if intent_val not in valid_intents:
                intent_val = "intent_unclear"
            result = {
                "intent": intent_val,
                "confidence": float(res.confidence or 0.85),
            }
            self._intent_cache.set(cache_key, result)
            return result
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
            "Lương & Thu nhập": [
                r'\b(luong|nhan luong|thuong|bonus|thu nhap|hoan tien|cashback|mung tuoi|li xi)\b',
            ],
        }

        for cat, patterns in categories.items():
            for p in patterns:
                if re.search(p, norm):
                    return {"category": cat, "confidence": 0.95}

        return None

    async def classify_category(self, text: str, candidates: Optional[list] = None) -> Dict[str, Any]:
        """Phân loại danh mục kết hợp Rule-based (ưu tiên) + Cache + Gemini Structured JSON Fallback."""
        rule_res = self.classify_category_rule(text)
        if rule_res:
            cat = rule_res["category"]
            if candidates:
                norm_cat = strip_diacritics(cat)
                for cand in candidates:
                    if norm_cat in strip_diacritics(cand) or strip_diacritics(cand) in norm_cat:
                        return {"category": cand, "confidence": 0.95}
            return rule_res

        cand_key = ",".join(str(c) for c in (candidates or []))
        cache_key = f"{strip_diacritics((text or '').strip())}|{cand_key}"
        cached = self._category_cache.get(cache_key)
        if cached:
            return cached

        try:
            res = await self.gemini.classify_category_json(text, candidates)
            result = {
                "category": res.category or "Khác",
                "confidence": float(res.confidence or 0.85),
            }
            self._category_cache.set(cache_key, result)
            return result
        except Exception:
            pass

        fallback_cat = candidates[0] if (candidates and len(candidates) > 0) else "Khác"
        return {"category": fallback_cat, "confidence": 0.60}

    def extract_transaction_local(self, text: str, today: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Trích xuất giao dịch nhanh tại local cho các câu phổ biến tiếng Việt (0ms, không gọi LLM).
        Trả về None nếu câu phức tạp (nhiều khoản, chia tiền lẻ phức tạp, ngoại tệ) để fallback sang Gemini.
        """
        raw = (text or "").strip()
        if not raw:
            return None
        norm = strip_diacritics(raw)

        # Bỏ qua local nếu có dấu hiệu nhiều món hoặc ngoại tệ hoặc ngày dạng dd/mm
        if any(sep in norm for sep in [" va ", " roi ", " voi ", ",", ";", "usd", "$", "do la"]):
            return None
        if re.search(r'\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b', norm):
            return None

        # Parse số tiền tiếng Việt: 45k, 1tr2, 1.5tr, 50 nghin, 2 lit, 3 cu, 50000
        # Đặt từ khóa dài trước (trieu trước tr) để regex khớp trọn đơn vị
        amount_match = re.search(
            r'(\d+(?:[.,]\d+)?)\s*(trieu|chai|tr|cu|m)\s*(\d+)?\b|'
            r'(\d+(?:[.,]\d+)?)\s*(nghin|ngan|canh|loet|lit|dong|vnd|k|d)\b|'
            r'\b(\d{4,12})\b',
            norm,
        )
        if not amount_match:
            return None

        amount: float = 0.0
        if amount_match.group(1):
            base = float(amount_match.group(1).replace(",", "."))
            amount = base * 1_000_000
            if amount_match.group(3):
                sub = amount_match.group(3)
                amount += float(sub) * (10 ** (6 - len(sub)))
        elif amount_match.group(4):
            base = float(amount_match.group(4).replace(",", "."))
            unit = amount_match.group(5)
            if unit in ("lit", "loet"):
                amount = base * 100_000
            elif unit in ("k", "nghin", "ngan", "canh"):
                amount = base * 1_000
            else:
                amount = base
        elif amount_match.group(6):
            amount = float(amount_match.group(6))

        if amount <= 0:
            return None

        # Hỗ trợ chia tiền đơn giản: "cưa đôi", "chia 2/3/4"
        note = None
        split_match = re.search(r'\bchia\s+(\d+)\b', norm)
        if "cua doi" in norm:
            note = f"Chia đôi từ tổng {int(amount):,}đ".replace(",", ".")
            amount = round(amount / 2.0)
        elif split_match:
            n_people = int(split_match.group(1))
            if n_people > 1:
                note = f"Chia {n_people} người từ tổng {int(amount):,}đ".replace(",", ".")
                amount = round(amount / n_people)

        # Xác định loại INCOME vs EXPENSE
        tx_type = "EXPENSE"
        if re.search(r'\b(luong|nhan luong|thuong|bonus|thu nhap|hoan tien|cashback|ban duoc|nhan duoc|mung tuoi|li xi)\b', norm):
            tx_type = "INCOME"

        # Xác định ngày
        now = datetime.now()
        base_date = datetime.strptime(today, "%Y-%m-%d") if today else now
        if "hom qua" in norm:
            tx_date = (base_date - timedelta(days=1)).strftime("%Y-%m-%d")
        elif "hom kia" in norm:
            tx_date = (base_date - timedelta(days=2)).strftime("%Y-%m-%d")
        else:
            tx_date = base_date.strftime("%Y-%m-%d")

        # Làm sạch tên giao dịch ngắn gọn
        cleaned = raw[:amount_match.start()] + " " + raw[amount_match.end():]
        cleaned = re.sub(
            r'(?i)\b(vừa|mới|hôm nay|hôm qua|hôm kia|sáng nay|trưa nay|chiều nay|tối nay|hết|mất|giúp mình|nha|nhé|ạ|chia \d+ người|cưa đôi)\b',
            ' ',
            cleaned,
        )
        cleaned = re.sub(r'\s+', ' ', cleaned).strip(" ,.-")
        name = (cleaned[:1].upper() + cleaned[1:]) if cleaned else ("Thu nhập" if tx_type == "INCOME" else "Chi tiêu")

        return {
            "name": name,
            "amount": float(amount),
            "type": tx_type,
            "date": tx_date,
            "location": None,
            "note": note,
        }

    async def analyze_unified(
        self,
        text: str,
        categories: Optional[list] = None,
        today: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Unified NLU (Local-first Hybrid):
        1. Chạy Rule-based Intent + Local Extractor + Rule Category trước (0ms, không gửi cloud).
        2. Nếu câu phức tạp không xử lý hết ở local -> gọi 1 lần Gemini duy nhất (đã che PII).
        """
        rule_intent = self.classify_intent_rule(text)
        if rule_intent:
            intent = rule_intent["intent"]
            if intent != "add_transaction":
                return {
                    "intent": intent,
                    "confidence": rule_intent["confidence"],
                    "category": None,
                    "transaction": None,
                    "source": "local",
                }
            local_tx = self.extract_transaction_local(text, today)
            if local_tx:
                cat_res = await self.classify_category(text, categories)
                return {
                    "intent": "add_transaction",
                    "confidence": rule_intent["confidence"],
                    "category": cat_res.get("category"),
                    "transaction": local_tx,
                    "source": "local",
                }

        # Fallback 1-hop Gemini (text đã được mask_pii bên trong gemini_client)
        res = await self.gemini.analyze_nlu(text, categories=categories, today=today)
        return {
            "intent": res.intent,
            "confidence": float(res.confidence),
            "category": res.category,
            "transaction": res.transaction.model_dump() if res.transaction else None,
            "source": "gemini",
        }

nlp_service = NLPService()
