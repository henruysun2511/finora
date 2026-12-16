from typing import Optional
from pydantic import BaseModel, Field

class QueryPlanResponse(BaseModel):
    function_name: str = Field(
        ...,
        description="Tên 1 trong 10 hàm Canned Query: get_debt_summary, get_wallet_balances, get_budget_health, get_rule_50_30_20, get_spending_habits, get_cashflow_savings, compare_periods, get_recent_transactions, get_top_categories, get_spending_summary"
    )
    time_range: str = Field(
        default="THIS_MONTH",
        description="Mốc thời gian: TODAY, YESTERDAY, THIS_WEEK, LAST_WEEK, THIS_MONTH, LAST_MONTH"
    )
    category_name: Optional[str] = Field(
        default=None,
        description="Tên danh mục cụ thể nếu người dùng hỏi riêng cho 1 danh mục (ví dụ 'Ăn uống', 'Di chuyển', 'Mua sắm')"
    )
    limit: Optional[int] = Field(
        default=None,
        description="Giới hạn số lượng kết quả (ví dụ top 3, top 5, 10 giao dịch gần đây)"
    )
    direct_question: Optional[str] = Field(
        default=None,
        description="Tóm tắt ngắn gọn câu hỏi cụ thể của người dùng để hệ thống trả lời trực diện con số"
    )
    confidence: float = Field(
        default=0.95,
        description="Độ tin cậy của phân loại (0.0 - 1.0)"
    )
