import re

# Regex che thông tin nhạy cảm (PII) trước khi gửi text ra dịch vụ Cloud LLM
_PHONE_RE = re.compile(r'(?<!\d)(?:\+84|0)(?:3|5|7|8|9)\d{8}(?!\d)')
_EMAIL_RE = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b')
_BANK_CONTEXT_RE = re.compile(
    r'(?i)(\b(?:stk|số\s*tk|tài\s*khoản|số\s*thẻ|thẻ|account|acct|card|mã\s*gd|mã\s*giao\s*dịch|ref|trace)\b[\s:.\-#]*)'
    r'(\d[\d\s\-]{5,20}\d)'
)
_CCCD_CONTEXT_RE = re.compile(
    r'(?i)(\b(?:cccd|cmnd|cmt|căn\s*cước)\b[\s:.\-#]*)(\d{9}|\d{12})\b'
)
_CARD_GROUPED_RE = re.compile(r'(?<!\d)\d{4}[\s\-]\d{4}[\s\-]\d{4}[\s\-]\d{4}(?!\d)')


def mask_pii(text: str) -> str:
    """
    Che thông tin nhạy cảm (số điện thoại, email, số tài khoản/thẻ, CCCD)
    trên văn bản thô trước khi gửi ra LLM bên ngoài, giữ nguyên số tiền giao dịch.
    """
    if not text:
        return text

    masked = _EMAIL_RE.sub('[EMAIL_MASKED]', text)
    masked = _CARD_GROUPED_RE.sub('[CARD_MASKED]', masked)
    masked = _CCCD_CONTEXT_RE.sub(r'\1[ID_MASKED]', masked)
    masked = _BANK_CONTEXT_RE.sub(r'\1[ACCOUNT_MASKED]', masked)
    masked = _PHONE_RE.sub('[PHONE_MASKED]', masked)
    return masked

