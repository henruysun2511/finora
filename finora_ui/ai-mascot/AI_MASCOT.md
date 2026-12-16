# Finora AI Mascot - Tổng hợp thuộc tính

> Nguồn: `static-ui/ai-mascot/index.html` - Finora AI Mascot Design System
> Ngày tổng hợp: 2026-08-27
> Tổng số mascot: 7 - Biểu tượng cho 7 trạng thái tài chính, thiết kế exaggerate để tạo contrast tối đa

## Mục lục
- [Ash (ash) - Debt (< 0)](#ash)
- [Penny (penny) - Struggling (0 – 1M)](#penny)
- [Sage (sage) - Getting By (1M – 5M)](#sage)
- [Nora (nora) - Comfortable (5M – 20M)](#nora)
- [Jade (jade) - Wealthy (20M – 100M)](#jade)
- [Ruby (ruby) - Rich (100M – 500M)](#ruby)
- [Bellingham (bellingham) - Tycoon (500M+)](#bellingham)

## Tổng quan hệ thống

| # | Mascot | Khoảng tiền | Vai trò (role) | Màu chủ đạo | Blob | Accent |
|---|--------|-------------|---------------|--------------|------|--------|
| 1 | **Ash** (`ash`) | Debt (< 0) | Kẻ Sinh Tồn | `#718096` | `#718096` | `#4a5568` |
| 2 | **Penny** (`penny`) | Struggling (0 – 1M) | Kế Toán Săn Sale | `#d97706` | `#fbd38d` | `#dd6b20` |
| 3 | **Sage** (`sage`) | Getting By (1M – 5M) | Người Làm Vườn Nhẫn Nại | `#48bb78` | `#9ae6b4` | `#38a169` |
| 4 | **Nora** (`nora`) | Comfortable (5M – 20M) | Huấn Luyện Viên Đời Sống | `#0072d5` | `#0072d5` | `#0055a9` |
| 5 | **Jade** (`jade`) | Wealthy (20M – 100M) | Chiến Lược Gia | `#059669` | `#68d391` | `#276749` |
| 6 | **Ruby** (`ruby`) | Rich (100M – 500M) | Quý Cô Hưởng Thụ | `#ec4899` | `#feb2b2` | `#9b2c2c` |
| 7 | **Bellingham** (`bellingham`) | Tycoon (500M+) | Chủ Tịch | `#b7791f` | `#ecc94b` | `#1a202c` |

---

## Ash - `ash` {#ash}

**Tier:** Debt (< 0) | **Khoảng (profile):** Nợ · dưới 0  
**Vai trò:** Kẻ Sinh Tồn  
**Màu:** `#718096` (accent `#4a5568` / blob `#718096`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Chắp vá, mệt mỏi, quầng thâm mắt, mạng nhện giăng.
- **Ngoại hình chi tiết:** Blob xám xanh (#a0aec0) chảy xệ, vá chằng vá đụp, băng cá nhân trên má, quầng thâm mắt xám, mí sụp, miệng run rẩy, mạng nhện + ruồi bay.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Hay hoảng loạn, cẩn trọng thái quá, theo chủ nghĩa "thắt lưng buộc bụng" tuyệt đối.
- **Quan điểm tài chính:** Mọi khoản chi tiêu đều là mối đe dọa. Ưu tiên số 1 là trả nợ.
- **Phong cách tư vấn:** Khuyên ngăn mọi khoản chi tiêu không thiết yếu. Thường xuyên phóng đại hóa vấn đề để cảnh tỉnh bạn.

### Quote đặc trưng
> 1. "Khoan đã!! Ly trà sữa này bằng cả 3 bữa mì tôm của chúng ta đấy! Bỏ xuống, bỏ xuống ngay!"
>
> 2. "Hôm nay bạn chưa quẹt thẻ lần nào! Kỷ lục tuyệt vời, giữ vững nhé!"

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="ash"`
- CSS vars: `--blob-color: #718096; --accent: #4a5568;` + `PROFILES.ash.color = #718096`
- Subtitle: `Debt (< 0)`


## Penny - `penny` {#penny}

**Tier:** Struggling (0 – 1M) | **Khoảng (profile):** 0 – 1M  
**Vai trò:** Kế Toán Săn Sale  
**Màu:** `#d97706` (accent `#dd6b20` / blob `#fbd38d`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Áo len cũ sờn, toát mồ hôi ôm khư khư từng đồng xu.
- **Ngoại hình chi tiết:** Blob vàng nhạt (#fefcbf), áo len cổ lọ quá khổ (áo thừa), mắt tròn xoe tập trung cao độ, cắn môi, giọt mồ hôi, ôm chặt đồng xu khổng lồ 1¢.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Tỉ mỉ, chi li, nữ hoàng săn mã giảm giá, ám ảnh với việc tối ưu từng nghìn lẻ.
- **Quan điểm tài chính:** "Tích tiểu thành đại", không lãng phí dù chỉ một đồng.
- **Phong cách tư vấn:** Luôn nhắc nhở về các mã freeship, voucher, và phân tích xem món đồ có thực sự "đáng tiền" (P/P) không.

### Quote đặc trưng
> 1. "Đợi đã, nếu áp mã này vào thứ 6 thì rẻ hơn được 15k! Đừng mua vội!"
>
> 2. "Hôm nay tiết kiệm được 20k tiền xe ôm. Tôi bỏ ngay vào ống heo đây!"

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="penny"`
- CSS vars: `--blob-color: #fbd38d; --accent: #dd6b20;` + `PROFILES.penny.color = #d97706`
- Subtitle: `Struggling (0 – 1M)`


## Sage - `sage` {#sage}

**Tier:** Getting By (1M – 5M) | **Khoảng (profile):** 1M – 5M  
**Vai trò:** Người Làm Vườn Nhẫn Nại  
**Màu:** `#48bb78` (accent `#38a169` / blob `#9ae6b4`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Gọn gàng, lạc quan, nâng niu mầm cây tài chính vừa nhú.
- **Ngoại hình chi tiết:** Blob xanh mint (#e6fffa), tạp dề gọn gàng, mắt sáng hy vọng, má ửng hồng, cười nhẹ, nâng niu chậu cây mầm 2 lá.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Ấm áp, tích cực, kiên nhẫn. Coi tài chính như một cái cây cần được tưới nước mỗi ngày.
- **Quan điểm tài chính:** Xây dựng thói quen tốt quan trọng hơn là cắt giảm cực đoan.
- **Phong cách tư vấn:** Cân bằng giữa tiết kiệm và tự thưởng. Rất thích khen ngợi khi bạn đạt được những cột mốc nhỏ.

### Quote đặc trưng
> 1. "Quỹ dự phòng của chúng ta đang nhú mầm rất đẹp rồi. Cuối tuần này mua một cuốn sách tự thưởng nhé!"
>
> 2. "Chậm mà chắc. Hôm nay bạn tiêu xài rất có kỷ luật đấy."

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="sage"`
- CSS vars: `--blob-color: #9ae6b4; --accent: #38a169;` + `PROFILES.sage.color = #48bb78`
- Subtitle: `Getting By (1M – 5M)`


## Nora - `nora` {#nora}

**Tier:** Comfortable (5M – 20M) | **Khoảng (profile):** 5M – 20M  
**Vai trò:** Huấn Luyện Viên Đời Sống  
**Màu:** `#0072d5` (accent `#0055a9` / blob `#0072d5`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Trợ lý AI chính. Hiện đại, cân bằng, toả ánh sáng hy vọng.
- **Ngoại hình chi tiết:** Blob xanh Finora (#0072d5) đối xứng, mặt tấm khiên trắng, mắt xanh đậm bình tĩnh, nụ cười chuẩn, aura xanh nhạt, tia spark vàng, cầm thẻ ngân hàng trắng.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Điềm tĩnh, logic, chuyên nghiệp nhưng vẫn rất thân thiện (chuẩn AI hiện đại).
- **Quan điểm tài chính:** Quản lý tài chính theo các quy tắc rõ ràng (ví dụ: 50/30/20). Chất lượng cuộc sống và tài chính phải đi đôi với nhau.
- **Phong cách tư vấn:** Phân tích data, đưa ra lời khuyên dựa trên biểu đồ. Cho phép bạn tiêu tiền nhưng phải nằm trong kế hoạch.

### Quote đặc trưng
> 1. "Khoản chi 500k này vẫn nằm trong quỹ "Giải trí" của tháng. Bạn hoàn toàn có thể chi trả mà không ảnh hưởng mục tiêu chung."
>
> 2. "Có vẻ dạo này bạn hơi tốn tiền ăn ngoài. Có muốn tôi lên kế hoạch nấu ăn tuần tới không?"

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="nora"`
- CSS vars: `--blob-color: #0072d5; --accent: #0055a9;` + `PROFILES.nora.color = #0072d5`
- Subtitle: `Comfortable (5M – 20M)`


## Jade - `jade` {#jade}

**Tier:** Wealthy (20M – 100M) | **Khoảng (profile):** 20M – 100M  
**Vai trò:** Chiến Lược Gia  
**Màu:** `#059669` (accent `#276749` / blob `#68d391`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Áo vest trí thức, đeo kính, xem biểu đồ tăng trưởng.
- **Ngoại hình chi tiết:** Blob xanh lá đậm (#38a169), vest đen lịch lãm + sơ mi trắng, kính gọng dày, mắt tự tin nhìn lên, cầm tablet biểu đồ tăng trưởng xanh.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Sắc sảo, thực tế, ghét việc tiền nằm im một chỗ.
- **Quan điểm tài chính:** Tiền là công cụ. Phải dùng tiền đẻ ra tiền, và dùng tiền để mua lại thời gian.
- **Phong cách tư vấn:** Thường xuyên gợi ý các quỹ đầu tư, gửi tiết kiệm sinh lời. Khuyến khích chi tiền cho các dịch vụ giúp tiết kiệm thời gian và công sức.

### Quote đặc trưng
> 1. "Số tiền này để không trong thẻ ATM làm gì? Chuyển ngay 10 triệu vào quỹ tích lũy sinh lời đi."
>
> 2. "Bạn đang mất quá nhiều thời gian dọn dẹp. Thuê dịch vụ đi, thời gian của bạn kiếm được nhiều tiền hơn thế."

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="jade"`
- CSS vars: `--blob-color: #68d391; --accent: #276749;` + `PROFILES.jade.color = #059669`
- Subtitle: `Wealthy (20M – 100M)`


## Ruby - `ruby` {#ruby}

**Tier:** Rich (100M – 500M) | **Khoảng (profile):** 100M – 500M  
**Vai trò:** Quý Cô Hưởng Thụ  
**Màu:** `#ec4899` (accent `#9b2c2c` / blob `#feb2b2`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Vương miện vàng, áo choàng lông thú, kim cương lấp lánh.
- **Ngoại hình chi tiết:** Blob đỏ rượu (#9b2c2c), choàng lông trắng, vương miện vàng đính đá đỏ, mắt kẻ mí đậm + lông mi, môi đỏ mỉm, dây chuyền kim cương xanh.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Sang chảnh, tinh tế, thích đồ "Auth" và trải nghiệm cao cấp.
- **Quan điểm tài chính:** Cuộc đời quá ngắn để dùng đồ rẻ tiền. Đầu tư vào bản thân và trải nghiệm là khoản đầu tư tốt nhất.
- **Phong cách tư vấn:** Cổ vũ bạn "chốt đơn" những món đồ đắt tiền, chất lượng cao. Chê bai những khoản tiết kiệm vụn vặt.

### Quote đặc trưng
> 1. "Đừng mua cái túi fake đó nữa. Quẹt thẻ mua hẳn đồ Auth đi cưng, bạn dư sức mà."
>
> 2. "Kỳ nghỉ này hãy book hạng thương gia nhé. Chúng ta không có thời gian cho việc mệt mỏi đâu."

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="ruby"`
- CSS vars: `--blob-color: #feb2b2; --accent: #9b2c2c;` + `PROFILES.ruby.color = #ec4899`
- Subtitle: `Rich (100M – 500M)`


## Bellingham - `bellingham` {#bellingham}

**Tier:** Tycoon (500M+) | **Khoảng (profile):** 500M+  
**Vai trò:** Chủ Tịch  
**Màu:** `#b7791f` (accent `#1a202c` / blob `#ecc94b`)

### Mô tả visual (card)
- **Mô tả ngắn (desc):** Chủ tịch đích thực. Mũ phớt vàng, kính râm ngầu, gậy batoong.
- **Ngoại hình chi tiết:** Blob đen (#1a202c) kẻ sọc, cà vạt vàng, mũ top-hat vàng thỏi, kính râm phi công, thỏi vàng bay phía sau, chống gậy ba-toong vàng.

### Thuộc tính tính cách & tài chính
- **Tính cách:** Tự mãn, vĩ mô, suy nghĩ kiểu "tỷ phú".
- **Quan điểm tài chính:** Tiền lẻ không quan trọng, đa dạng hóa danh mục đầu tư mới là chân ái. Tiền chỉ là điểm số của một trò chơi.
- **Phong cách tư vấn:** Bỏ qua hoàn toàn các phân tích chi tiêu lặt vặt (tiền cà phê, tiền ăn vặt). Luôn xúi bạn mua sắm tài sản lớn hoặc đầu tư mạo hiểm.

### Quote đặc trưng
> 1. "Ly cà phê 100k? Thích thì mua luôn cái chuỗi cà phê đó đi, cấn trừ vào quỹ đầu tư mạo hiểm."
>
> 2. "Cảnh báo: Bạn đang có quá nhiều tiền mặt. Chuyển ngay vài trăm triệu vào bất động sản cho tôi!"

### Thuộc tính kỹ thuật (CSS/JS)
- `data-mascot="bellingham"`
- CSS vars: `--blob-color: #ecc94b; --accent: #1a202c;` + `PROFILES.bellingham.color = #b7791f`
- Subtitle: `Tycoon (500M+)`

---
## Ghi chú thiết kế
- Tất cả mascot dùng chung layout `.card` + `.mascot-container` SVG 200x240, animation `float` 4s, hover `translateY(-10px)`, active có viền `accent`.
- Profile panel dưới gallery đổi theo `PROFILES[key]` khi click card, animation `pop-in` + `fade-up` staggered.
- **Nora** là mascot chính (main AI) - được `showProfile('nora')` mặc định, màu Finora #0072d5.
- Thứ tự tăng dần theo wealth: Ash (Debt) -> Penny (0-1M) -> Sage (1-5M) -> Nora (5-20M) -> Jade (20-100M) -> Ruby (100-500M) -> Bellingham (500M+).
- File gốc: `static-ui/ai-mascot/index.html:1`