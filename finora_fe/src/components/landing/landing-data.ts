export interface TextExample {
  id: "coffee" | "lunch" | "salary";
  label: string;
  message: string;
  amount: string;
  kind: "Chi tiêu" | "Thu nhập";
  category: string;
}

export const TEXT_EXAMPLES: TextExample[] = [
  {
    id: "coffee",
    label: "Mua cà phê 45 nghìn",
    message: "Sáng nay uống cà phê hết 45 nghìn.",
    amount: "45.000 ₫",
    kind: "Chi tiêu",
    category: "Ăn uống",
  },
  {
    id: "lunch",
    label: "Ăn trưa 85 nghìn",
    message: "Trưa nay ăn cơm hết 85 nghìn.",
    amount: "85.000 ₫",
    kind: "Chi tiêu",
    category: "Ăn uống",
  },
  {
    id: "salary",
    label: "Nhận lương 15 triệu",
    message: "Hôm nay tôi nhận lương 15 triệu.",
    amount: "15.000.000 ₫",
    kind: "Thu nhập",
    category: "Lương",
  },
];

export const AI_QUERY_CATEGORIES = [
  { label: "Ăn uống", percent: 42, color: "#0072d5" },
  { label: "Mua sắm", percent: 26, color: "#fc9f30" },
  { label: "Di chuyển", percent: 17, color: "#00a19b" },
  { label: "Khác", percent: 15, color: "#6b55df" },
] as const;

export const AI_QUERY_CASHFLOW = [
  { week: "T1", valueLabel: "1,2 tr", height: 26 },
  { week: "T2", valueLabel: "1,8 tr", height: 40 },
  { week: "T3", valueLabel: "2,5 tr", height: 55 },
  { week: "T4", valueLabel: "4,5 tr", height: 89 },
] as const;

export type AdviceToneKey = "gentle" | "balanced" | "roast";
export type AdviceSensitivityKey = "all" | "anomaly" | "silent";

export const ADVICE_TONES: Record<AdviceToneKey, { label: string; message: string }> = {
  gentle: {
    label: "Dịu dàng",
    message:
      "Bạn đã dùng 80% ngân sách ăn uống rồi. Không sao đâu, mình cùng xem còn những khoản nào cần ưu tiên nhé!",
  },
  balanced: {
    label: "Cân bằng",
    message:
      "Bạn đã sử dụng 80% ngân sách ăn uống tháng này. Có thể kiểm tra các khoản chi còn lại trước khi đặt thêm mục tiêu nhé.",
  },
  roast: {
    label: "Cà khịa",
    message:
      "Ngân sách ăn uống đã chạy tới 80% rồi! Mình xem lại kế hoạch trước khi ví phải xin nghỉ phép nhé.",
  },
};

export const ADVICE_SENSITIVITY_COPY: Record<AdviceSensitivityKey, { label: string; info: string }> = {
  all: {
    label: "Tất cả chi tiêu",
    info: "Nhận xét và đưa ra lời khuyên sau mọi giao dịch.",
  },
  anomaly: {
    label: "Chỉ khi bất thường",
    info: "Chỉ chủ động nhắc khi vượt hạn mức hoặc có dấu hiệu bất thường.",
  },
  silent: {
    label: "Im lặng",
    info: "Mascot không chủ động hiện lời khuyên sau giao dịch.",
  },
};

export const MASCOT_SAMPLE_BALANCES = [
  -2_000_000,
  500_000,
  3_000_000,
  12_000_000,
  45_000_000,
  200_000_000,
  650_000_000,
] as const;

export const RECENT_LEDGER_ROWS = [
  { name: "Cà phê", amount: "−45.000 ₫", positive: false },
  { name: "Nhận lương", amount: "+15.000.000 ₫", positive: true },
  { name: "Di chuyển", amount: "−100.000 ₫", positive: false },
  { name: "Mua sắm", amount: "−350.000 ₫", positive: false },
] as const;

export const BUDGET_SUMMARY_LINES = [
  { label: "Ăn uống", percent: 80, detail: "1,6 / 2 triệu ₫", color: "#fc9f30" },
  { label: "Di chuyển", percent: 45, detail: "450k / 1 triệu ₫", color: "#00a19b" },
  { label: "Mua sắm", percent: 27, detail: "405k / 1,5 triệu ₫", color: "#0072d5" },
] as const;

export const USD_TO_VND_RATE = 26036.55;

export interface LandingScreenItem {
  image: string;
  category: string;
  title: string;
  description: string;
}

export const REAL_SCREENS: LandingScreenItem[] = [
  {
    image: "home.png",
    category: "KHỞI ĐẦU",
    title: "Màn hình chính",
    description: "Tài sản, thao tác nhanh và gợi ý đồng hành cùng Nora AI.",
  },
  {
    image: "ai-pending-action.png",
    category: "TRỢ LÝ AI",
    title: "AI xác nhận giao dịch",
    description: "Ghi nhận câu lệnh tự nhiên và chờ bạn xác nhận trước khi lưu.",
  },
  {
    image: "ai-chart.png",
    category: "TRỢ LÝ AI",
    title: "AI trả lời bằng biểu đồ",
    description: "Hỏi về chi tiêu và xem ngay phân tích trực quan trong cuộc trò chuyện.",
  },
  {
    image: "ai-ocr.png",
    category: "TRỢ LÝ AI",
    title: "Gửi hóa đơn cho AI",
    description: "AI đọc hóa đơn, trích xuất thông tin và tạo giao dịch chờ xác nhận.",
  },
  {
    image: "messages.png",
    category: "TIN NHẮN",
    title: "Danh sách hội thoại",
    description: "Tìm, xem lịch sử và mở cuộc trò chuyện với bạn bè.",
  },
  {
    image: "chat-detail.png",
    category: "TIN NHẮN",
    title: "Trò chuyện trực tiếp",
    description: "Trao đổi cùng bạn bè trong cuộc trò chuyện riêng.",
  },
  {
    image: "dashboard.png",
    category: "TỔNG QUAN",
    title: "Dashboard tài chính",
    description: "Theo dõi thu nhập, chi tiêu, tỷ lệ tích lũy và dòng tiền.",
  },
  {
    image: "transactions.png",
    category: "THU CHI",
    title: "Sổ giao dịch",
    description: "Tra cứu và xem lại các khoản thu chi cùng thông tin chi tiết.",
  },
  {
    image: "wallet-detail.png",
    category: "VÍ & TÀI KHOẢN",
    title: "Ví và nguồn tiền",
    description: "Quản lý số dư, tài khoản ngân hàng và các nguồn tiền.",
  },
  {
    image: "budgets.png",
    category: "NGÂN SÁCH",
    title: "Ngân sách chủ động",
    description: "Theo dõi hạn mức theo danh mục để luôn chủ động với kế hoạch.",
  },
  {
    image: "loans.png",
    category: "VAY & CHO VAY",
    title: "Sổ ghi nợ",
    description: "Theo dõi khoản vay, khoản cho vay, lịch trả và nhắc nợ.",
  },
  {
    image: "split-create.png",
    category: "CHIA TIỀN",
    title: "Chia hóa đơn",
    description: "Chọn giao dịch và chia chi phí với bạn bè minh bạch.",
  },
  {
    image: "shared-wallet.png",
    category: "VÍ NHÓM",
    title: "Ví dùng chung",
    description: "Cùng quản lý số dư và hoạt động tài chính của nhóm.",
  },
  {
    image: "feed.png",
    category: "CỘNG ĐỒNG",
    title: "Bảng tin cộng đồng",
    description: "Chia sẻ hoạt động và kết nối với bạn bè trong Finora.",
  },
];

export const SCREEN_COLUMNS = [
  ["home.png", "wallet-detail.png", "transactions.png", "dashboard.png"],
  ["ai-pending-action.png", "ai-ocr.png", "ai-chart.png"],
  ["budgets.png", "loans.png", "shared-wallet.png", "split-create.png"],
  ["feed.png", "messages.png", "chat-detail.png"],
] as const;

export type DashboardPeriodKey = "Tuần" | "Tháng" | "Quý" | "Năm";

export interface DashboardPeriodData {
  labels: string[];
  income: number[];
  expense: number[];
  shares: [number, number, number, number];
}

export const DASHBOARD_PERIODS: Record<DashboardPeriodKey, DashboardPeriodData> = {
  Tuần: {
    labels: ["T2", "T3", "T4", "T5", "T6", "T7", "CN"],
    income: [0.5, 0, 3.5, 0.3, 0, 0.4, 0],
    expense: [0.4, 0.7, 0.5, 1.2, 0.6, 0.9, 0.5],
    shares: [44, 24, 18, 14],
  },
  Tháng: {
    labels: ["Tuần 1", "Tuần 2", "Tuần 3", "Tuần 4"],
    income: [1.5, 11, 1.5, 1],
    expense: [1.1, 1.9, 0.8, 1.2],
    shares: [42, 26, 17, 15],
  },
  Quý: {
    labels: ["T10", "T11", "T12"],
    income: [14, 16, 15],
    expense: [4.6, 6, 5],
    shares: [40, 28, 18, 14],
  },
  Năm: {
    labels: ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T12"],
    income: [12, 13, 14, 15, 13, 14, 16, 15, 14, 17, 16, 15],
    expense: [5, 4.4, 6, 5.5, 4.8, 5.2, 6.5, 5, 4.9, 5.6, 6, 5],
    shares: [41, 27, 17, 15],
  },
};

export const DASHBOARD_SHARE_COLORS = ["#fc9f30", "#6b55df", "#00a19b", "#df4b9d"] as const;
export const DASHBOARD_SHARE_NAMES = ["Ăn uống", "Mua sắm", "Di chuyển", "Khác"] as const;
export const WEEKDAY_LABELS = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"] as const;

export const REPORT_METRICS = [
  { label: "Thu nhập tháng", value: "15.000.000 ₫" },
  { label: "Chi tiêu tháng", value: "5.000.000 ₫" },
  { label: "Tài sản ròng", value: "24.580.000 ₫" },
  { label: "Chênh lệch thu chi", value: "+10.000.000 ₫" },
] as const;

export const SOCIAL_ITEMS = [
  {
    icon: "♧",
    bg: "#eaf3ff",
    color: "#0072d5",
    title: "Bạn bè & bảng tin",
    description: "Kết nối, quản lý bạn bè và theo dõi hoạt động cộng đồng.",
  },
  {
    icon: "•••",
    bg: "#e9f8f6",
    color: "#00a19b",
    title: "Tin nhắn trực tiếp",
    description: "Trò chuyện và trao đổi về các hoạt động tài chính với bạn bè.",
  },
  {
    icon: "◉",
    bg: "#fff0df",
    color: "#b26600",
    title: "Thông báo theo thời gian thực",
    description: "Nhận cập nhật về lời mời, giao dịch và sự kiện liên quan.",
  },
  {
    icon: "◎",
    bg: "#ede9ff",
    color: "#6b55df",
    title: "Tài chính chung",
    description: "Kết hợp ví nhóm, chia tiền và tương tác với các thành viên.",
  },
] as const;

export const SECURITY_CARDS = [
  {
    icon: "✓",
    bg: "#eaf3ff",
    color: "#0072d5",
    title: "Đăng nhập & bảo mật",
    description: "Đăng nhập tài khoản, Google OAuth và mã PIN theo thiết lập ứng dụng.",
  },
  {
    icon: "✦",
    bg: "#e9f8f6",
    color: "#00a19b",
    title: "Onboarding",
    description: "Thiết lập ví và người bạn AI khi bắt đầu.",
  },
  {
    icon: "◐",
    bg: "#ede9ff",
    color: "#6b55df",
    title: "Tùy biến giao diện",
    description: "Chủ đề giao diện và lối tắt thao tác nhanh.",
  },
  {
    icon: "◉",
    bg: "#fff0df",
    color: "#b26600",
    title: "Cài đặt thông báo",
    description: "Điều chỉnh thông báo, phong cách và độ nhạy của mascot.",
  },
] as const;
