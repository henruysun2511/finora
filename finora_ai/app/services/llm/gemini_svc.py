import asyncio
import logging
import random
import time
from typing import Any, Optional, Type, TypeVar

from pydantic import BaseModel, Field
from google import genai
from google.genai import types

from app.core.config import settings
from app.core.resilience import EngineCircuitBreaker, parse_structured_json
from app.schemas.response.receipt import ReceiptParseResponse
from app.schemas.response.chat import SMSParseResponse
from app.schemas.response.transaction import (
    ExtractedTransactionResponse,
    ExtractedTransactionsResponse,
)
from app.schemas.response.query_plan import QueryPlanResponse
from app.services.nlp.pii_masker import mask_pii
from app.services.llm.prompts import (
    RECEIPT_PARSING_PROMPT,
    VOICE_RECEIPT_PROMPT,
    PERSONA_PROMPTS,
    SMS_PARSING_PROMPT,
    TRANSACTION_EXTRACTION_PROMPT,
    MULTI_TRANSACTION_EXTRACTION_PROMPT,
)

logger = logging.getLogger("GeminiClient")
T = TypeVar("T", bound=BaseModel)


class IntentClassificationSchema(BaseModel):
    intent: str = Field(
        description="Một trong 5 intent: add_transaction, query_spending, chitchat, out_of_scope, intent_unclear"
    )
    confidence: float = Field(default=0.9, description="Độ tin cậy từ 0.0 đến 1.0")


class CategoryClassificationSchema(BaseModel):
    category: str = Field(description="Tên danh mục phù hợp nhất từ danh sách ứng viên")
    confidence: float = Field(default=0.88, description="Độ tin cậy từ 0.0 đến 1.0")


class UnifiedNLUResponse(BaseModel):
    intent: str = Field(
        description="Một trong 5 intent: add_transaction, query_spending, chitchat, out_of_scope, intent_unclear"
    )
    confidence: float = Field(default=0.9)
    category: Optional[str] = Field(
        None, description="Danh mục chi tiêu/thu nhập nếu là add_transaction"
    )
    transaction: Optional[ExtractedTransactionResponse] = Field(
        None, description="Thông tin giao dịch nếu intent là add_transaction"
    )


def _is_non_retryable_error(err: Exception) -> bool:
    err_str = str(err).upper()
    return (
        "400" in err_str
        or "INVALID_ARGUMENT" in err_str
        or "API_KEY_INVALID" in err_str
        or "PERMISSION_DENIED" in err_str
    )


def _is_model_not_found_error(err: Exception) -> bool:
    err_str = str(err).upper()
    return "404" in err_str or "NOT_FOUND" in err_str


def _build_thinking_config(model_name: str, disable_thinking: bool) -> Any:
    """
    Disables thinking tokens for Gemini 2.5+ models on structured JSON/extraction tasks
    to eliminate 2-8s hidden reasoning latency.
    """
    if not disable_thinking or not settings.gemini_disable_thinking:
        return None
    if "2.5" not in (model_name or ""):
        return None
    thinking_cls = getattr(types, "ThinkingConfig", None)
    if thinking_cls is None:
        return None
    try:
        return thinking_cls(thinking_budget=0)
    except Exception:
        return None


class GeminiClient:
    def __init__(self):
        self._client = None
        self.circuit = EngineCircuitBreaker(
            name="gemini",
            failure_threshold=settings.circuit_failure_threshold,
            cooldown_seconds=settings.circuit_cooldown_seconds,
        )

    @property
    def is_configured(self) -> bool:
        return bool((settings.gemini_api_key or "").strip())

    @property
    def client(self):
        if self._client is None:
            self._client = genai.Client(api_key=settings.gemini_api_key)
        return self._client

    def _get_model_chain(self, preferred_model: Optional[str] = None) -> list[str]:
        candidates = [
            preferred_model or settings.gemini_model,
            settings.gemini_model,
            *settings.fallback_model_list,
        ]
        unique: list[str] = []
        for m in candidates:
            if m and m not in unique:
                unique.append(m)
        return unique or ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]

    def _clone_config_for_model(
        self,
        config: Optional[types.GenerateContentConfig],
        model_name: str,
        disable_thinking: bool,
    ) -> Optional[types.GenerateContentConfig]:
        thinking_cfg = _build_thinking_config(model_name, disable_thinking)
        if config is None:
            if thinking_cfg is None:
                return None
            try:
                return types.GenerateContentConfig(thinking_config=thinking_cfg)
            except Exception:
                return None

        if thinking_cfg is None:
            return config

        try:
            return config.model_copy(update={"thinking_config": thinking_cfg})
        except Exception:
            return config

    async def _generate_with_failover(
        self,
        contents: Any,
        config: Optional[types.GenerateContentConfig] = None,
        preferred_model: Optional[str] = None,
        timeout_s: float = 5.5,
        total_timeout_s: Optional[float] = None,
        disable_thinking: bool = True,
    ):
        if not self.is_configured:
            raise RuntimeError("GEMINI_API_KEY is not configured")

        if self.circuit.is_open():
            raise RuntimeError("Gemini circuit breaker is temporarily open")

        models_to_try = self._get_model_chain(preferred_model)
        deadline = time.monotonic() + (total_timeout_s if total_timeout_s is not None else max(timeout_s * 1.6, 6.0))
        last_err: Optional[Exception] = None

        for idx, model_name in enumerate(models_to_try):
            remaining = deadline - time.monotonic()
            if remaining <= 0.4:
                break

            per_attempt_timeout = min(timeout_s, remaining)
            effective_config = self._clone_config_for_model(config, model_name, disable_thinking)

            # At most 1 short retry on the primary model for transient errors if budget allows
            max_attempts = 2 if idx == 0 else 1
            for attempt in range(max_attempts):
                remaining = deadline - time.monotonic()
                if remaining <= 0.4:
                    break
                per_attempt_timeout = min(timeout_s, remaining)
                try:
                    response = await asyncio.wait_for(
                        self.client.aio.models.generate_content(
                            model=model_name,
                            contents=contents,
                            config=effective_config,
                        ),
                        timeout=per_attempt_timeout,
                    )
                    self.circuit.record_success()
                    return response
                except Exception as e:
                    last_err = e
                    if _is_non_retryable_error(e):
                        raise e
                    if _is_model_not_found_error(e):
                        logger.warning(
                            "Model %s not found, switching to next fallback model",
                            model_name,
                        )
                        break

                    logger.warning(
                        "Model %s attempt %d failed (%s: %s)",
                        model_name,
                        attempt + 1,
                        type(e).__name__,
                        str(e)[:160],
                    )
                    if attempt < max_attempts - 1 and (deadline - time.monotonic()) > 1.2:
                        backoff = 0.25 + random.uniform(0.05, 0.2)
                        await asyncio.sleep(backoff)
                    else:
                        break

        if last_err is not None:
            opened = self.circuit.record_failure(last_err)
            if opened:
                logger.error(
                    "Gemini circuit breaker OPENED for %.1fs after consecutive failures",
                    self.circuit.cooldown_seconds,
                )
            raise last_err

        timeout_err = TimeoutError("Gemini request exceeded total deadline budget")
        self.circuit.record_failure(timeout_err)
        raise timeout_err

    async def _generate_json(
        self,
        contents: Any,
        schema: Type[T],
        temperature: float = 0.0,
        preferred_model: Optional[str] = None,
        timeout_s: float = 5.0,
        total_timeout_s: Optional[float] = None,
    ) -> T:
        config = types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=temperature,
        )
        response = await self._generate_with_failover(
            contents=contents,
            config=config,
            preferred_model=preferred_model,
            timeout_s=timeout_s,
            total_timeout_s=total_timeout_s,
            disable_thinking=True,
        )
        raw_text = getattr(response, "text", None)
        return parse_structured_json(raw_text, schema)

    async def generate(self, prompt: str) -> str:
        safe_prompt = mask_pii(prompt)
        response = await self._generate_with_failover(
            contents=safe_prompt,
            timeout_s=6.0,
            total_timeout_s=9.0,
            disable_thinking=True,
        )
        return (response.text or "").strip()

    async def parse_receipt(self, text: str) -> ReceiptParseResponse:
        safe_text = mask_pii(text)
        prompt = RECEIPT_PARSING_PROMPT.format(text=safe_text)
        return await self._generate_json(
            contents=prompt,
            schema=ReceiptParseResponse,
            temperature=0.0,
            timeout_s=6.5,
            total_timeout_s=9.5,
        )

    async def parse_receipt_image(
        self,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
    ) -> ReceiptParseResponse:
        """
        Single-pass multimodal receipt image -> structured ReceiptParseResponse JSON.
        Only used when OCR_PRIMARY=gemini and STRICT_LOCAL_MEDIA_PRIVACY=false.
        """
        prompt = (
            "Hãy đọc trực tiếp hình ảnh hóa đơn tiếng Việt này và trích xuất chính xác toàn bộ "
            "thông tin (merchant_name, merchant_address, customer_name, items, subtotal, tax, tip, "
            "total_amount, currency, date YYYY-MM-DD) theo đúng JSON schema. "
            "Không tự bịa dữ liệu nếu ảnh không có; trường không rõ để null; "
            "total_amount là tổng tiền thanh toán cuối cùng, không nhầm với tiền khách đưa hay tiền thối."
        )
        return await self._generate_json(
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            schema=ReceiptParseResponse,
            temperature=0.0,
            timeout_s=8.0,
            total_timeout_s=11.0,
        )

    async def parse_voice_receipt(
        self,
        audio_bytes: bytes,
        mime_type: str,
    ) -> ReceiptParseResponse:
        return await self._generate_json(
            preferred_model=settings.gemini_voice_model,
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                VOICE_RECEIPT_PROMPT,
            ],
            schema=ReceiptParseResponse,
            temperature=0.0,
            timeout_s=8.0,
            total_timeout_s=11.0,
        )

    async def chat_persona(
        self,
        message: str,
        persona: str = "nora",
        custom_system_prompt: str | None = None,
        user_balance: float | None = None,
        monthly_budget: float | None = None,
        monthly_spent: float | None = None,
        total_debt: float | None = None,
        net_worth: float | None = None,
        history: list | None = None,
    ) -> str:
        # 1. Ưu tiên số 1: systemPrompt lấy trực tiếp từ database AssetTier của backend
        if custom_system_prompt and custom_system_prompt.strip():
            base_instruction = custom_system_prompt.strip()
        else:
            # 2. Fallback dự phòng nếu backend không truyền systemPrompt
            base_instruction = PERSONA_PROMPTS.get(persona) or PERSONA_PROMPTS.get("nora") or ""

        context_info = []
        if user_balance is not None:
            context_info.append(f"- Số dư ví khả dụng hiện tại: {user_balance:,.0f} VND")
        if net_worth is not None and net_worth != user_balance:
            context_info.append(f"- Tổng tài sản ròng (Net Worth): {net_worth:,.0f} VND")
        if total_debt is not None and total_debt > 0:
            context_info.append(f"- Tổng dư nợ đang vay: {total_debt:,.0f} VND (Cần lưu ý kiểm soát trả nợ!)")
        if monthly_spent is not None:
            context_info.append(f"- Tổng chi tiêu trong tháng này: {monthly_spent:,.0f} VND")
        if monthly_budget is not None and monthly_budget > 0:
            context_info.append(f"- Hạn mức ngân sách tháng này: {monthly_budget:,.0f} VND")
            if monthly_spent is not None:
                pct = (monthly_spent / monthly_budget) * 100
                context_info.append(f"- Tiến độ ngân sách: Đã sử dụng {pct:.1f}%")
                if pct >= 100:
                    context_info.append("- Trạng thái ngân sách: ĐÃ VƯỢT TRẦN (Cảnh báo đỏ!)")
                elif pct >= 80:
                    context_info.append("- Trạng thái ngân sách: SẮP VƯỢT TRẦN (Cảnh báo vàng)")

        system_instruction = base_instruction
        if context_info:
            system_instruction += "\n\n[BỐI CẢNH TÀI CHÍNH THỰC TẾ CỦA NGƯỜI DÙNG]:\n" + "\n".join(context_info)
            system_instruction += (
                "\n\n[HƯỚNG DẪN PHẢN HỒI THEO BỐI CẢNH]:\n"
                "- Khi trò chuyện, chào hỏi hoặc đưa ra lời khuyên (chitchat/advice), hãy LUÔN ĐỂ MẮT và linh hoạt lồng ghép khéo léo bối cảnh số dư, ngân sách thực tế này của người dùng theo đúng tính cách của bạn (ví dụ: nhắc nhở thắt lưng buộc bụng nếu ngân sách cạn/đang nợ; hoặc khích lệ, gợi ý mục tiêu tích lũy nếu số dư dồi dào).\n"
                "- Tuyệt đối không đưa ra lời khuyên chung chung xa rời thực tế ví tiền của người dùng."
            )

        raw_turns = []
        if history:
            for item in history[-10:]:
                if isinstance(item, dict):
                    role_val = item.get("role") or ""
                    text_val = item.get("content") or item.get("text") or ""
                else:
                    role_val = getattr(item, "role", "")
                    text_val = getattr(item, "content", "") or getattr(item, "text", "")

                text_clean = mask_pii(str(text_val or "").strip())
                if not text_clean:
                    continue
                role_norm = "user" if str(role_val).lower() in ("user", "human") else "model"
                raw_turns.append((role_norm, text_clean))

        current_user_text = mask_pii(str(message or "").strip())
        raw_turns.append(("user", current_user_text))

        merged_turns = []
        for role, text in raw_turns:
            if not text:
                continue
            if merged_turns and merged_turns[-1][0] == role:
                merged_turns[-1] = (role, f"{merged_turns[-1][1]}\n{text}")
            else:
                merged_turns.append((role, text))

        while merged_turns and merged_turns[0][0] != "user":
            merged_turns.pop(0)

        contents = [
            types.Content(
                role=role,
                parts=[types.Part.from_text(text=text)],
            )
            for role, text in merged_turns
        ]

        if not contents:
            contents = [
                types.Content(
                    role="user",
                    parts=[types.Part.from_text(text=current_user_text or "Xin chào!")],
                )
            ]

        response = await self._generate_with_failover(
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.7,
            ),
            timeout_s=6.5,
            total_timeout_s=9.0,
            disable_thinking=True,
        )

        return response.text or ""

    async def parse_sms(self, text: str) -> SMSParseResponse:
        safe_text = mask_pii(text)
        prompt = SMS_PARSING_PROMPT.format(text=safe_text)
        parsed = await self._generate_json(
            contents=prompt,
            schema=SMSParseResponse,
            temperature=0.0,
            timeout_s=5.0,
            total_timeout_s=7.5,
        )
        parsed.raw_message = text
        return parsed

    async def extract_text_from_image(
        self,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
    ) -> str:
        prompt = (
            "Hãy đọc và trích xuất toàn bộ chữ trên hình ảnh này thành văn bản tiếng Việt "
            "chính xác theo thứ tự từ trên xuống dưới. Chỉ trả về nội dung chữ được đọc từ ảnh, "
            "không thêm lời chào hay giải thích."
        )
        response = await self._generate_with_failover(
            preferred_model=settings.gemini_model,
            contents=[
                types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
                prompt,
            ],
            timeout_s=7.5,
            total_timeout_s=10.5,
            disable_thinking=True,
        )
        return (response.text or "").strip()

    async def transcribe_audio(
        self,
        audio_bytes: bytes,
        mime_type: str = "audio/mp3",
    ) -> str:
        prompt = (
            "Hãy nghe và chuyển đoạn âm thanh tiếng Việt này thành văn bản chính xác nhất. "
            "Chỉ trả về nội dung câu nói bằng tiếng Việt, không kèm định dạng markdown hay giải thích."
        )
        response = await self._generate_with_failover(
            preferred_model=settings.gemini_voice_model,
            contents=[
                types.Part.from_bytes(data=audio_bytes, mime_type=mime_type),
                prompt,
            ],
            timeout_s=6.5,
            total_timeout_s=9.0,
            disable_thinking=True,
        )
        return (response.text or "").strip()

    async def extract_transaction(
        self,
        text: str,
        today: str | None = None,
    ) -> ExtractedTransactionResponse:
        from datetime import datetime, timedelta

        now = datetime.now()
        today_str = today or now.strftime("%Y-%m-%d")
        yesterday_str = (now - timedelta(days=1)).strftime("%Y-%m-%d")
        day_before_str = (now - timedelta(days=2)).strftime("%Y-%m-%d")

        safe_text = mask_pii(text)
        prompt = TRANSACTION_EXTRACTION_PROMPT.format(
            text=safe_text,
            today=today_str,
            yesterday=yesterday_str,
            day_before=day_before_str,
        )

        return await self._generate_json(
            contents=prompt,
            schema=ExtractedTransactionResponse,
            temperature=0.0,
            timeout_s=4.0,
            total_timeout_s=5.5,
        )

    async def extract_transactions(
        self,
        text: str,
        today: str | None = None,
    ) -> ExtractedTransactionsResponse:
        from datetime import datetime, timedelta

        now = datetime.now()
        today_str = today or now.strftime("%Y-%m-%d")
        yesterday_str = (now - timedelta(days=1)).strftime("%Y-%m-%d")
        day_before_str = (now - timedelta(days=2)).strftime("%Y-%m-%d")

        safe_text = mask_pii(text)
        prompt = MULTI_TRANSACTION_EXTRACTION_PROMPT.format(
            text=safe_text,
            today=today_str,
            yesterday=yesterday_str,
            day_before=day_before_str,
        )

        return await self._generate_json(
            contents=prompt,
            schema=ExtractedTransactionsResponse,
            temperature=0.0,
            timeout_s=6.5,
            total_timeout_s=9.5,
        )

    async def classify_intent_json(self, text: str) -> IntentClassificationSchema:
        safe_text = mask_pii(text)
        prompt = f"""Bạn là bộ phân loại ý định tài chính cho ứng dụng FINORA.
Hãy phân loại câu người dùng vào đúng 1 trong 5 intent sau:
1. add_transaction (thêm/ghi chép chi tiêu, thu nhập, chuyển khoản)
2. query_spending (truy vấn, xem báo cáo, kiểm tra số dư, hỏi đã tiêu bao nhiêu)
3. chitchat (chào hỏi, tán gẫu, cảm ơn hoặc xin lời khuyên tài chính)
4. out_of_scope (ngoài phạm vi tài chính: thời tiết, code, chính trị, thể thao, nấu ăn, giải toán)
5. intent_unclear (không rõ ý định, câu cụt ngủn hoặc vô nghĩa)

Câu người dùng: "{safe_text}" """
        return await self._generate_json(
            contents=prompt,
            schema=IntentClassificationSchema,
            temperature=0.0,
            timeout_s=3.5,
            total_timeout_s=5.0,
        )

    async def classify_category_json(
        self,
        text: str,
        candidates: list | None = None,
    ) -> CategoryClassificationSchema:
        safe_text = mask_pii(text)
        cand_str = "\n".join(f"- {c}" for c in candidates) if candidates else (
            "- Ăn uống\n- Di chuyển\n- Mua sắm\n- Hóa đơn & Tiện ích\n"
            "- Giải trí\n- Sức khỏe\n- Giáo dục\n- Đầu tư\n- Khác"
        )
        prompt = f"""Phân loại khoản thu/chi sau vào đúng 1 danh mục trong danh sách:
{cand_str}

Nội dung: "{safe_text}" """
        return await self._generate_json(
            contents=prompt,
            schema=CategoryClassificationSchema,
            temperature=0.0,
            timeout_s=3.5,
            total_timeout_s=5.0,
        )

    async def analyze_nlu(
        self,
        text: str,
        categories: list | None = None,
        today: str | None = None,
    ) -> UnifiedNLUResponse:
        from datetime import datetime, timedelta

        now = datetime.now()
        today_str = today or now.strftime("%Y-%m-%d")
        yesterday_str = (now - timedelta(days=1)).strftime("%Y-%m-%d")
        safe_text = mask_pii(text)
        cats_str = ", ".join(str(c) for c in (categories or []) if c) or (
            "Ăn uống, Di chuyển, Mua sắm, Hóa đơn & Tiện ích, Giải trí, Sức khỏe, Giáo dục, Đầu tư, Khác"
        )
        prompt = f"""Bạn là bộ phân tích ngôn ngữ tự nhiên hợp nhất (Unified NLU) của ứng dụng tài chính FINORA.
Mốc thời gian hôm nay: {today_str} (hôm qua: {yesterday_str}).

Nhiệm vụ trong 1 lần phân tích:
1. Phân loại intent vào đúng 1 trong 5 giá trị: add_transaction, query_spending, chitchat, out_of_scope, intent_unclear.
2. Nếu intent là add_transaction:
   - Chọn category phù hợp nhất trong: {cats_str}
   - Trích xuất transaction (name, amount theo VNĐ quy đổi k=1000/tr=1000000/cưa đôi nếu chia tiền, type EXPENSE/INCOME, date YYYY-MM-DD, location, note). Không nhầm ngày tháng thành amount.
3. Nếu intent khác add_transaction: để transaction = null, category = null.

Câu người dùng: "{safe_text}" """
        return await self._generate_json(
            contents=prompt,
            schema=UnifiedNLUResponse,
            temperature=0.0,
            timeout_s=4.5,
            total_timeout_s=6.5,
        )

    async def plan_financial_query(
        self,
        text: str,
        categories: list | None = None,
        today: str | None = None,
    ) -> QueryPlanResponse:
        cats_str = ", ".join(
            [c if isinstance(c, str) else c.get("name", "") for c in (categories or []) if c]
        ) or "Ăn uống, Di chuyển, Mua sắm, Hóa đơn & Tiện ích, Giải trí, Sức khỏe, Giáo dục"
        safe_text = mask_pii(text)
        prompt = f"""Bạn là bộ điều phối truy vấn tài chính (Query Planner / Function Calling Agent) cho trợ lý tài chính cá nhân FINORA.
Nhiệm vụ: Phân tích ngữ nghĩa câu hỏi tự nhiên của người dùng và chọn chính xác 1 trong 10 hàm nghiệp vụ đã được phê duyệt cùng các tham số cần thiết.

Danh sách 10 hàm nghiệp vụ (Function Definitions):
1. 'get_debt_summary': Người dùng hỏi về nợ, số nợ, tiền nợ, các khoản nợ, đi vay, cho vay, ai nợ mình, mình nợ ai, nợ quá hạn, trả nợ (Ví dụ: "số nợ tháng này bao nhiêu", "ai đang nợ tôi", "tôi nợ bao nhiêu", "nợ nần thế nào").
2. 'get_wallet_balances': Người dùng hỏi về số dư ví, tài khoản ngân hàng còn bao nhiêu tiền, tiền trong ví còn lại, kiểm tra số dư hiện tại (Ví dụ: "ví còn bao nhiêu tiền", "số dư hiện tại", "tài khoản còn tiền không").
3. 'get_budget_health': Người dùng hỏi về ngân sách, hạn mức chi tiêu, tình hình ngân sách, có bị bội chi không, tốc độ tiêu tiền mỗi ngày (burn rate), dự báo bao giờ hết tiền.
4. 'get_rule_50_30_20': Người dùng hỏi về quy tắc 50/30/20, cơ cấu chi tiêu thiết yếu (50%) - hưởng thụ (30%) - tích lũy (20%), cân đối tài chính.
5. 'get_spending_habits': Người dùng hỏi về thói quen chi tiêu, hay tiêu tiền vào thứ mấy trong tuần, khung giờ nào tiêu nhiều nhất (sáng/trưa/tối/đêm), heatmap chi tiêu.
6. 'get_cashflow_savings': Người dùng hỏi về dòng tiền ròng (thu trừ chi), tháng này để dành / tiết kiệm được bao nhiêu, tỷ lệ tiết kiệm (savings rate).
7. 'compare_periods': Người dùng so sánh chi tiêu giữa 2 kỳ (tháng này so với tháng trước, tuần này so với tuần trước, chi tiêu tăng hay giảm bao nhiêu).
8. 'get_recent_transactions': Người dùng muốn xem/liệt kê danh sách các giao dịch gần đây, vừa chi những gì, lịch sử giao dịch mới nhất.
9. 'get_top_categories': Người dùng hỏi về TOP chi tiêu, danh mục nào tốn tiền nhất, khoản nào chi nhiều nhất, top 3/top 5 tiêu tốn nhất.
10. 'get_spending_summary': Người dùng hỏi tổng chi tiêu, tổng thu nhập, cơ cấu chi tiêu chung trong kỳ (hôm nay, tuần này, tháng này), hoặc hỏi chi riêng cho 1 danh mục cụ thể (vd: "tháng này chi bao nhiêu tiền ăn", "tiền cà phê tuần này").

Quy tắc bóc tách tham số:
- time_range: TODAY (hôm nay), YESTERDAY (hôm qua), THIS_WEEK (tuần này), LAST_WEEK (tuần trước), THIS_MONTH (tháng này), LAST_MONTH (tháng trước). Mặc định 'THIS_MONTH' nếu người dùng không nói rõ thời gian.
- category_name: Tên danh mục người dùng hỏi riêng (nếu có, đối chiếu với: {cats_str}).
- limit: Số lượng số nguyên (nếu có nói top 3, top 5, 10 giao dịch gần đây).
- direct_question: Tóm tắt thật ngắn gọn câu hỏi cụ thể của người dùng để trả lời đúng trọng tâm.

Câu hỏi của người dùng: "{safe_text}"
Mốc thời gian hôm nay: {today or "hôm nay"}
"""
        return await self._generate_json(
            contents=prompt,
            schema=QueryPlanResponse,
            temperature=0.0,
            timeout_s=4.0,
            total_timeout_s=5.5,
        )


# Singleton tái sử dụng HTTP connection pool trên toàn service
gemini_client = GeminiClient()
