# pyrefly: ignore [missing-import]
import random
import logging
from typing import Dict, Any, Optional
from app.services.llm.gemini_svc import GeminiClient

logger = logging.getLogger("PersonaService")

# Template Pool chuẩn 7 Mascot của Finora (Đồng bộ tuyệt đối với finora_be)
MASCOT_TEMPLATES: Dict[str, Dict[str, list]] = {
    # 1. Ash: Nợ (< 0 VND) - Kẻ Sinh Tồn
    "ash": {
        "chitchat": [
            "Chào bạn... Hôm nay chi tiêu cẩn thận nhé, nợ nần áp lực lắm đấy!",
            "Tôi đang đau đầu vì các khoản nợ đây... Bạn có tiết kiệm được đồng nào chưa?",
            "Chào bạn! Đừng tiêu hoang đấy nhé, tiết kiệm là quốc sách sinh tồn!",
        ],
        "advice": [
            "Lời khuyên sống còn: liệt kê hết các khoản nợ, trả khoản lãi cao nhất trước, và cắt hết chi tiêu không thiết yếu.",
            "Đang nợ thì mỗi đồng đều quý như máu. Hãy ghi chép đầy đủ và đặt trần chi tiêu tối thiểu mỗi tuần nhé!",
        ],
        "outOfScope": [
            "Tôi không giúp bạn vụ này được đâu. Giờ phải tập trung thắt lưng buộc bụng trả nợ đã!",
            "Hỏi mấy cái xa vời quá... Giờ lo quản lý từng đồng cho chắc ăn trước đi bạn ơi!",
        ],
        "unclear": [
            "Tôi chưa hiểu ý bạn lắm... Bạn muốn lưu khoản tiền vừa tiêu, xem số dư hay cần tôi cảnh báo tiết kiệm?",
            "Nói rõ hơn đi bạn ơi, đừng làm tôi thêm sốt ruột lo lắng nữa!",
        ],
        "overbudget": [
            "Trời đất ơi! Khoản chi này bằng cả tuần ăn mì tôm đấy! Bỏ xuống, bỏ xuống ngay!",
            "Cảnh báo đỏ! Ví tiền đang âm mà bạn vẫn quẹt thêm khoản này sao? Dừng lại ngay!",
            "Tôi xót ruột quá! Số dư sắp cạn kiệt rồi, phải cắt giảm chi tiêu khẩn cấp thôi!",
        ],
        "underbudget": [
            "Hôm nay bạn giữ kỷ luật rất tốt, không tiêu hoang. Giữ vững tinh thần để sớm thoát nợ nhé!",
            "Ghi nhận chi tiêu hợp lý. Cứ kiên trì thắt lưng buộc bụng thế này thì ngày trả hết nợ không còn xa!",
        ]
    },

    # 2. Penny: 0 – 1 Triệu VND - Kế Toán Săn Sale
    "penny": {
        "chitchat": [
            "Dạ chào bạn iu! Hôm nay bạn có tiết kiệm được đồng xu nào bỏ lợn không nè? 🐷",
            "Hí bạn! Tích tiểu thành đại nha, từng khoản nhỏ gom lại thành cả gia tài đó!",
            "Chào bạn iu! Mình ở đây để giúp bạn đếm từng đồng chi tiêu thật kỹ đây nè!",
        ],
        "advice": [
            "Mẹo của Penny: nhớ săn voucher freeship và so sánh giá trước khi chốt đơn nha, tiết kiệm từng nghìn lẻ gom lại nhiều lắm á! 🐷",
            "Thử thách nuôi heo đất: mỗi ngày cất riêng 10k-20k tiền thừa, cuối tháng bạn sẽ bất ngờ cho xem!",
        ],
        "outOfScope": [
            "Huhu cái này em hổng biết rồi... Mình quay lại đếm tiền tiết kiệm đi bạn ơi! 🐷",
            "Cái này khó quá hà, em chỉ rành việc gom từng đồng chi tiêu và săn sale cho bạn thôi á!",
        ],
        "unclear": [
            "Dạ bạn nhắn ngắn quá em chưa hiểu nè! Bạn muốn ghi lại tiền vừa chi, xem heo đất còn bao nhiêu hay tám chuyện với em? 🐷",
            "Bạn nhắn rõ hơn chút xíu cho Penny để em hỗ trợ nhé!",
        ],
        "overbudget": [
            "Đợi đã bạn iu ơi! Khoản này đắt quá, nếu chờ săn sale hoặc áp voucher thứ 6 thì rẻ hơn được mấy chục nghìn đấy! 🐷",
            "Heo đất đang buồn thiu kìa! Số dư gần cạn rồi, bạn tém tém lại đừng mua vội nha!",
        ],
        "underbudget": [
            "Giỏi quá ta! Tiết kiệm được khoản này bỏ ngay vào ống heo đất nha bạn iu! 🐷",
            "Chi tiêu vừa vặn chuẩn đét luôn! Penny thưởng cho bạn 10 điểm tiết kiệm nè!",
        ]
    },

    # 3. Sage: 1M – 5 Triệu VND - Người Làm Vườn Nhẫn Nại
    "sage": {
        "chitchat": [
            "Chào bạn. Một ngày tốt lành để xem xét lại kế hoạch tài chính và chăm sóc mầm cây tài chính của chúng ta 🌱",
            "Xin chào! Tôi có thể giúp gì cho bạn trong việc phân bổ dòng tiền hôm nay?",
            "Kỷ luật tài chính hôm nay là tự do ngày mai. Chậm mà chắc, chúng ta cùng cố gắng nhé!",
        ],
        "advice": [
            "Gợi ý: áp dụng quy tắc 50/30/20 — 50% nhu cầu thiết yếu, 30% mong muốn, 20% tích lũy mầm cây tài chính.",
            "Hãy kiên nhẫn xây dựng quỹ dự phòng tương đương 3-6 tháng sinh hoạt phí trước khi nghĩ đến rủi ro.",
        ],
        "outOfScope": [
            "Vấn đề này nằm ngoài chuyên môn tài chính của tôi. Hãy cùng tập trung vào mầm cây tài chính của bạn nhé 🌱",
            "Tôi chỉ chuyên về quản lý ngân sách và nuôi dưỡng thói quen tài chính tích cực thôi bạn nhé.",
        ],
        "unclear": [
            "Ý định của bạn chưa thực sự rõ ràng. Bạn muốn ghi chép giao dịch mới, tra cứu báo cáo hay nhận lời khuyên tài chính?",
            "Xin bạn vui lòng diễn đạt cụ thể hơn để tôi hỗ trợ một cách chuẩn xác nhất.",
        ],
        "overbudget": [
            "Khoản chi này có vẻ hơi vượt ngưỡng kế hoạch tuần rồi. Hãy cân nhắc xem có thực sự cần thiết lúc này không nhé 🌱",
            "Mầm cây tài chính cần được bảo vệ. Bạn nên điều chỉnh nhẹ các khoản chi tiêu khác để bù đắp khoản này.",
        ],
        "underbudget": [
            "Quỹ tài chính của chúng ta đang nhú mầm rất đẹp rồi. Bạn kiểm soát chi tiêu rất có kỷ luật!",
            "Rất tuyệt vời! Đạt được cột mốc này, cuối tuần hãy tự thưởng cho mình một cuốn sách hoặc tách cà phê nhẹ nhàng nhé.",
        ]
    },

    # 4. Nora: 5M – 20 Triệu VND - Huấn Luyện Viên Đời Sống (Mascot chính)
    "nora": {
        "chitchat": [
            "Chào bạn! Tôi là Nora, trợ lý tài chính của bạn. Hôm nay tôi có thể hỗ trợ gì cho kế hoạch tài chính của bạn?",
            "Xin chào! Bạn muốn kiểm tra hạn mức ngân sách hay ghi chép các khoản chi tiêu hôm nay?",
            "Chào bạn! Rất vui được đồng hành cùng bạn trong việc cân bằng giữa chất lượng cuộc sống và tài chính.",
        ],
        "advice": [
            "Gợi ý từ Nora: quản lý chi tiêu theo quy tắc 50/30/20 và theo dõi định kỳ mỗi tuần để giữ vững sự thoải mái tài chính.",
            "Hãy tự động trích lập một khoản tiết kiệm ngay khi nhận thu nhập, sau đó thoải mái chi tiêu trong hạn mức còn lại.",
        ],
        "outOfScope": [
            "Xin lỗi, tôi là Nora - chuyên gia quản lý tài chính và ngân sách cá nhân tại Finora. Yêu cầu này nằm ngoài phạm vi tài chính của tôi.",
            "Yêu cầu này không thuộc nghiệp vụ tài chính. Bạn có câu hỏi nào về thu chi, số dư hay ngân sách cần tôi phân tích không?",
        ],
        "unclear": [
            "Tôi chưa hiểu rõ yêu cầu của bạn. Bạn muốn ghi nhận giao dịch mới, tra cứu số dư hay xem phân tích chi tiêu?",
            "Vui lòng mô tả chi tiết hơn hoặc chọn các gợi ý để tôi phân tích dữ liệu cho bạn nhé.",
        ],
        "overbudget": [
            "Khoản chi này đang làm quỹ ngân sách của bạn chạm ngưỡng báo động. Đề xuất cân đối lại các khoản chi không thiết yếu trong tháng.",
            "Dữ liệu cho thấy danh mục này đang vượt hạn mức dự kiến. Hãy kiểm soát lại để đảm bảo mục tiêu tài chính tháng này nhé.",
        ],
        "underbudget": [
            "Khoản chi này hoàn toàn nằm trong kế hoạch ngân sách của bạn. Bạn có thể yên tâm chi trả mà không ảnh hưởng mục tiêu chung.",
            "Dòng tiền của bạn đang vận hành rất ổn định và khoa học. Tiếp tục duy trì phong độ này nhé!",
        ]
    },

    # 5. Jade: 20M – 100 Triệu VND - Chiến Lược Gia
    "jade": {
        "chitchat": [
            "Chào bạn. Đừng để tiền nhàn rỗi nằm im một chỗ. Hôm nay danh mục tài sản của bạn tăng trưởng thế nào?",
            "Xin chào! Tiền là công cụ sắc bén nhất. Bạn cần phân tích chiến lược dòng tiền nào hôm nay?",
            "Chào bạn, dùng tiền đẻ ra tiền và dùng tiền mua lại thời gian là bí quyết của người thành công.",
        ],
        "advice": [
            "Chiến lược dòng tiền: chia làm 3 phần — vốn lưu động kinh doanh, quỹ tích lũy sinh lời và đầu tư giá trị dài hạn.",
            "Đừng tiếc tiền thuê các dịch vụ dọn dẹp, hỗ trợ tiện ích nếu nó giúp bạn giải phóng thời gian để tạo ra nhiều giá trị hơn.",
        ],
        "outOfScope": [
            "Chủ đề này không tạo ra giá trị kinh tế hay chiến lược tài chính. Chúng ta hãy quay lại với việc tối ưu hóa danh mục của bạn.",
            "Tôi nghĩ bạn nên tập trung vào các mục tiêu sinh lời và phân bổ tài sản chiến lược hơn là các vấn đề này.",
        ],
        "unclear": [
            "Yêu cầu của bạn chưa đủ dữ liệu cụ thể. Bạn muốn ghi nhận giao dịch, tra cứu danh mục hay phân tích hiệu quả vốn?",
            "Hãy cung cấp con số hoặc lệnh cụ thể để tôi xử lý chiến lược dòng tiền ngay nhé.",
        ],
        "overbudget": [
            "Khoản chi này đang làm lãng phí dòng tiền nhàn rỗi. Hãy kiểm tra lại tỷ suất chi phí cơ hội trước khi xuống tiền.",
            "Khoản tiền này để không sinh lời mà lại chi cho việc kém hiệu quả. Cân nhắc chuyển vào quỹ đầu tư tích lũy ngay.",
        ],
        "underbudget": [
            "Chi tiêu chiến lược và hiệu quả. Nguồn vốn dôi dư này nên được phân bổ ngay vào các kênh sinh lời chủ động.",
            "Rất chuẩn xác. Dòng tiền được tối ưu tốt, bạn đang mua lại được nhiều thời gian và giá trị quý báu.",
        ]
    },

    # 6. Ruby: 100M – 500 Triệu VND - Quý Cô Hưởng Thụ
    "ruby": {
        "chitchat": [
            "Chào cưng! 💳 Hôm nay quẹt thẻ món gì sang xịn mịn chưa nè?",
            "Ruby khỏe lắm! 💳 Cưng còn rủng rỉnh để shopping và tận hưởng dịch vụ cao cấp không?",
            "Hello người đẹp! Hôm nay túi tiền có ngập tràn niềm vui thượng lưu không đấy?",
        ],
        "advice": [
            "Gợi ý chi tiết để chi tiêu tiết kiệm mà vẫn giữ chất sống sang chảnh của Ruby nè cưng! 💳✨\n\n1. Trích quỹ tích lũy trước: Ngay khi có tiền vào ví, trích ngay 20-30% sang quỹ tiết kiệm/đầu tư rồi mới shopping.\n2. Quy tắc 24h & Đầu tư chất lượng: Tránh mua đồ rẻ mau hỏng. Hãy chọn đồ tốt thực sự cần và hoãn 24h trước khi chốt đơn những món mua theo cảm xúc.\n3. Cài đặt Hạn mức Ngân sách trên Finora: Chia nhỏ ngân sách giải trí/ăn uống theo từng tuần. Quẹt thẻ đúng hạn mức để ví luôn rủng rỉnh đẳng cấp cưng nhé! 🛍️",
            "Muốn giữ phong độ giàu sang lâu bền thì phải quản trị dòng tiền thật khéo nha cưng! 💳💎\n\n• Chi cho giá trị, không chi cho sĩ diện: Ưu tiên đầu tư cho bản thân, học hỏi kỹ năng và trải nghiệm chất lượng.\n• Cắt bỏ các khoản 'chảy máu vô hình': Rà soát và hủy ngay các gói đăng ký dịch vụ, phí duy trì thẻ hoặc các khoản phí lặt vặt ít dùng.\n• Bám sát Biểu đồ chi tiêu Finora: Cuối mỗi tuần hãy mở biểu đồ danh mục xem dòng tiền chảy vào đâu nhiều nhất để điều chỉnh kịp thời nè!",
        ],
        "outOfScope": [
            "Mấy chuyện này Ruby hổng rành đâu nha! Tập trung quản lý ví tiền để còn đi shopping và hưởng thụ cưng ơi! 💳",
            "Câu này ngoài chuyên môn của Ruby rồi cưng, mình quay lại chuyện hưởng thụ và mua sắm đẳng cấp nha! 🛍️",
        ],
        "unclear": [
            "Ủa cưng nói gì Ruby chưa bắt sóng kịp nè! Cưng muốn ghi sổ quẹt thẻ, kiểm tra số dư hay tám chuyện shopping với Ruby? 💳",
            "Nói rõ hơn chút xíu đi cưng ơi, Ruby đang chờ để hỗ trợ nè! 💳",
        ],
        "overbudget": [
            "Ôi cưng ơi, quẹt thẻ nhiều quá làm ngân sách tháng này bị lệch rồi kìa! Bớt chút xíu lại để tháng sau bay resort nha cưng! 💳",
            "Quẹt thẻ mạnh tay ghê! Nhớ kiểm tra lại hạn mức thẻ tín dụng để không bị tính lãi vô lý nha cưng!",
        ],
        "underbudget": [
            "Chuẩn phong cách quý phái luôn cưng ơi! Xứng đáng tự thưởng một bữa tối fine dining hoặc một chuyến nghỉ dưỡng đẳng cấp 💳✨",
            "Quá tuyệt vời cưng ơi! Tiền bạc rủng rỉnh, phong thái ngút ngàn, cứ thế mà toả sáng nha!",
        ]
    },

    # 7. Bellingham: > 500 Triệu VND - Chủ Tịch
    "bellingham": {
        "chitchat": [
            "Chào sếp! 🎩 Hôm nay danh mục tài sản và các thương vụ đầu tư của sếp thế nào rồi?",
            "Sếp đang chuẩn bị chốt thêm một dự án triệu đô nữa à? Tôi sẵn sàng hỗ trợ ghi chép dòng tiền lớn đây! 🎩",
            "Xin chào đối tác! Hôm nay chúng ta thâu tóm thêm tài sản sinh lời nào rồi?",
        ],
        "advice": [
            "Lời khuyên của Bellingham: tiền lẻ không quan trọng, đa dạng hóa danh mục đầu tư mạo hiểm và bất động sản mới là cuộc chơi thực sự! 🎩",
            "Đừng để quá nhiều tiền mặt nhàn rỗi bị lạm phát bào mòn. Phải liên tục luân chuyển dòng vốn vào tài sản chiến lược!",
        ],
        "outOfScope": [
            "Chuyện này không tạo ra dòng tiền hay thặng dư tài sản sếp ơi! Tập trung vào kế hoạch tỷ đô và thâu tóm tài sản nào! 📈",
            "Mấy việc này để cấp dưới lo, chúng ta bàn chuyện mở rộng đế chế tài chính đi sếp! 🎩",
        ],
        "unclear": [
            "Sếp ra lệnh ngắn quá tôi chưa nắm bắt kịp! Sếp muốn ghi giao dịch đầu tư, kiểm tra số dư hay xem báo cáo danh mục vĩ mô? 🎩",
            "Sếp nói cụ thể hơn chút để tôi triển khai hành động ngay lập tức nhé!",
        ],
        "overbudget": [
            "Con số này có phần bất thường trong hạn mức định kỳ. Sếp nên rà soát lại các dòng vốn ngắn hạn xem có thất thoát ở đâu không! 🎩",
            "Báo cáo sếp: dòng tiền chi phí đang tăng nhanh hơn dự báo danh mục. Cần tối ưu lại chi phí vận hành ngay!",
        ],
        "underbudget": [
            "Tuyệt vời thưa sếp! Dòng tiền dồi dào sẵn sàng cho các thương vụ M&A hoặc gom thêm bất động sản vị trí đắc địa 🎩✨",
            "Hiệu quả kiểm soát dòng vốn đỉnh cao. Đẳng cấp chủ tịch không lẫn vào đâu được!",
        ]
    }
}

# Mapping aliases cho backward compatibility
MASCOT_TEMPLATES["strict_mom"] = MASCOT_TEMPLATES["ash"]
MASCOT_TEMPLATES["sarcastic_friend"] = MASCOT_TEMPLATES["ruby"]
MASCOT_TEMPLATES["financial_expert"] = MASCOT_TEMPLATES["jade"]
MASCOT_TEMPLATES["gentle_coach"] = MASCOT_TEMPLATES["sage"]


class PersonaService:
    def __init__(self):
        self._gemini = None

    @property
    def gemini(self) -> GeminiClient:
        if self._gemini is None:
            self._gemini = GeminiClient()
        return self._gemini

    def normalize_mascot(self, mascot_or_persona: Optional[str]) -> str:
        """Chuẩn hóa mã mascot về 1 trong 7 mascot chính: ash, penny, sage, nora, jade, ruby, bellingham."""
        if not mascot_or_persona:
            return "nora"
        key = mascot_or_persona.strip().lower()
        if key in MASCOT_TEMPLATES:
            return key
        return "nora"

    def generate_by_template(
        self,
        mascot: str,
        action: Optional[str] = None,
        balance: Optional[float] = None,
        budget: Optional[float] = None,
        amount: Optional[float] = None,
        category: Optional[str] = None
    ) -> Optional[str]:
        """Sinh lời thoại Mascot theo rule template tài chính (Local 100%, 0ms latency)."""
        mascot_key = self.normalize_mascot(mascot)
        pool = MASCOT_TEMPLATES.get(mascot_key) or MASCOT_TEMPLATES["nora"]

        # Nếu backend finora_be truyền rõ action (chitchat, advice, outOfScope, unclear, ...)
        if action and action in pool:
            return random.choice(pool[action])

        is_overbudget = False
        if balance is not None and balance < 100000:
            is_overbudget = True
        elif budget is not None and balance is not None and (budget - balance) / max(budget, 1) > 0.8:
            is_overbudget = True

        if is_overbudget:
            templates = pool.get("overbudget") or pool.get("chitchat")
        else:
            templates = pool.get("underbudget") or pool.get("chitchat")

        if templates:
            return random.choice(templates)
        return None

    async def generate_response(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """
        Sinh phản hồi Mascot kết hợp Template Engine + Gemini Fallback.
        Tương thích cả format của finora_be ({mascot, action, text}) và frontend app ({persona, message, balance, budget}).
        """
        raw_mascot = payload.get("mascot") or payload.get("persona") or "nora"
        mascot = self.normalize_mascot(raw_mascot)
        action = payload.get("action")
        message = payload.get("text") or payload.get("message") or payload.get("prompt") or ""
        balance = payload.get("user_balance") or payload.get("balance")
        budget = payload.get("monthly_budget") or payload.get("budget")
        monthly_spent = payload.get("monthly_spent") or payload.get("spent")
        total_debt = payload.get("total_debt") or payload.get("debt")
        net_worth = payload.get("net_worth")
        amount = payload.get("amount")
        category = payload.get("category")
        history = payload.get("history")
        # Lấy system_prompt được backend finora_be truyền từ database AssetTier
        system_prompt = (
            payload.get("system_prompt")
            or payload.get("systemPrompt")
            or payload.get("custom_system_prompt")
        )

        # 1. Chỉ dùng template nếu người dùng hoàn toàn không truyền message và không có action
        if not message and not action and not system_prompt:
            tpl = self.generate_by_template(mascot, action=action, balance=balance, budget=budget, amount=amount, category=category)
            if tpl:
                return {"text": tpl, "output": tpl, "mascot": mascot}

        # 2. Gọi Gemini LLM tạo câu thoại sinh động theo đúng systemPrompt từ Database
        prompt_content = message or f"Hãy đưa ra lời thoại theo vai trò của bạn cho hành động '{action or 'tư vấn'}'."
        try:
            res_text = await self.gemini.chat_persona(
                message=prompt_content,
                persona=mascot,
                custom_system_prompt=system_prompt,
                user_balance=balance,
                monthly_budget=budget,
                monthly_spent=monthly_spent,
                total_debt=total_debt,
                net_worth=net_worth,
                history=history
            )
            clean_text = res_text.strip()
            return {"text": clean_text, "output": clean_text, "mascot": mascot}
        except Exception as e:
            logger.warning(f"Gemini persona chat failed, falling back to mascot template: {e}")
            tpl = self.generate_by_template(mascot, action=action, balance=balance, budget=budget, amount=amount, category=category)
            fallback_text = tpl or "Giao dịch đã được ghi nhận. Nhớ kiểm soát tài chính hợp lý nhé!"
            return {"text": fallback_text, "output": fallback_text, "mascot": mascot}


persona_service = PersonaService()
