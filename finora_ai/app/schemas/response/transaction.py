# pyrefly: ignore [missing-import]
from pydantic import BaseModel, Field
from typing import List, Optional

class ExtractedTransactionResponse(BaseModel):
    name: str = Field(description="Tên món hàng hoặc dịch vụ ngắn gọn, ví dụ: 'Ăn lẩu', 'Đổ xăng', 'Cà phê', 'Tiền phòng trọ'")
    amount: Optional[float] = Field(None, description="Số tiền chính xác dạng số sau khi tính toán chia tiền (nếu có, vd: 1tr2 chia 4 -> 300000)")
    type: str = Field(default="EXPENSE", description="EXPENSE hoặc INCOME")
    date: Optional[str] = Field(None, description="Ngày giao dịch định dạng YYYY-MM-DD dựa theo mốc thời gian hiện tại")
    location: Optional[str] = Field(None, description="Địa điểm hoặc tên quán nếu có, ví dụ: 'Phê La', 'Circle K', 'Quán Cô Ba'")
    note: Optional[str] = Field(None, description="Ghi chú chi tiết nếu có, ví dụ: 'Chia tiền cùng 3 bạn'")


class ExtractedTransactionsResponse(BaseModel):
    transactions: List[ExtractedTransactionResponse] = Field(
        default_factory=list,
        description="Danh sách tất cả các giao dịch tách biệt được nhắc tới trong tin nhắn",
    )
