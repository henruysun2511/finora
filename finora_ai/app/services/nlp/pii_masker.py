import re

# Regex che thông tin nhạy cảm (PII & dữ liệu tín dụng/thẻ) trước khi gửi text ra dịch vụ Cloud LLM
_PHONE_RE = re.compile(r"(?<!\d)(?:\+84|0)(?:3|5|7|8|9)\d{8}(?!\d)")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")

# Số thẻ ngân hàng/tín dụng dạng nhóm 4 số (VD: 4111 2222 3333 4444 hoặc 9704-1234-5678-9012)
_CARD_GROUPED_RE = re.compile(r"(?<!\d)\d{4}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}(?!\d)")

# Số thẻ tín dụng/ghi nợ viết liền 16 chữ số với đầu số phổ biến (Visa 4, Master 5/2, JCB 35, Napas 9704)
_CARD_CONTIGUOUS_RE = re.compile(
    r"(?<!\d)(?:4\d{15}|5[1-5]\d{14}|2[2-7]\d{14}|35\d{14}|9704\d{12})(?!\d)"
)

# Mã bảo mật CVV/CVC/OTP/PIN
_SECRET_CODE_RE = re.compile(
    r"(?i)(\b(?:cvv|cvc|otp|pin|mã\s*otp|mã\s*pin|mã\s*xác\s*thực|mã\s*bảo\s*mật)\b[\s:.\-#]*)(\d{3,8})\b"
)

# Mã hợp đồng vay / hồ sơ tín dụng / CIC / sổ tiết kiệm (hỗ trợ cả tiếng Việt có dấu và không dấu)
_CREDIT_CONTRACT_RE = re.compile(
    r"(?i)(\b(?:"
    r"h[oợ]p\s*[đd][oồ]ng(?:\s*(?:vay|t[ií]n\s*d[uụ]ng))?"
    r"|s[oố]\s*h[đd]|m[aã]\s*h[đd]"
    r"|m[aã]\s*(?:kho[aả]n\s*)?vay"
    r"|m[aã]\s*cic|h[oồ]\s*s[oơ]\s*cic|cic"
    r"|s[oổ]\s*ti[eế]t\s*ki[eệ]m"
    r"|th[eẻ]\s*t[ií]n\s*d[uụ]ng"
    r")\b[\s:.\-#]*)([A-Z0-9][A-Z0-9\-/]{4,24})\b"
)

# Số tài khoản ngân hàng / mã giao dịch theo ngữ cảnh
_BANK_CONTEXT_RE = re.compile(
    r"(?i)(\b(?:stk|số\s*tk|tài\s*khoản|số\s*thẻ|thẻ|account|acct|card|mã\s*gd|mã\s*giao\s*dịch|ref|trace)\b[\s:.\-#]*)"
    r"(\d[\d\s\-]{5,20}\d)"
)

# CCCD / CMND theo ngữ cảnh
_CCCD_CONTEXT_RE = re.compile(
    r"(?i)(\b(?:cccd|cmnd|cmt|căn\s*cước)\b[\s:.\-#]*)(\d{9}|\d{12})\b"
)

# Hộ chiếu theo ngữ cảnh (1 chữ cái + 7-8 chữ số)
_PASSPORT_CONTEXT_RE = re.compile(
    r"(?i)(\b(?:hộ\s*chiếu|passport)\b[\s:.\-#]*)([A-Z]\d{7,8})\b"
)


def mask_pii(text: str) -> str:
    """
    Che thông tin nhạy cảm (số điện thoại, email, số tài khoản/thẻ tín dụng, CVV/OTP,
    mã hợp đồng vay/CIC, CCCD, hộ chiếu) trên văn bản thô trước khi gửi ra LLM bên ngoài,
    nhưng luôn giữ nguyên số tiền giao dịch (45000, 200.000đ, 15 triệu...).
    """
    if not text:
        return text

    masked = _EMAIL_RE.sub("[EMAIL_MASKED]", text)
    masked = _CARD_GROUPED_RE.sub("[CARD_MASKED]", masked)
    masked = _CARD_CONTIGUOUS_RE.sub("[CARD_MASKED]", masked)
    masked = _SECRET_CODE_RE.sub(r"\1[SECRET_MASKED]", masked)
    masked = _CCCD_CONTEXT_RE.sub(r"\1[ID_MASKED]", masked)
    masked = _PASSPORT_CONTEXT_RE.sub(r"\1[PASSPORT_MASKED]", masked)
    masked = _CREDIT_CONTRACT_RE.sub(r"\1[CREDIT_ID_MASKED]", masked)
    masked = _BANK_CONTEXT_RE.sub(r"\1[ACCOUNT_MASKED]", masked)
    masked = _PHONE_RE.sub("[PHONE_MASKED]", masked)
    return masked
