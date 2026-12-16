# TÀI LIỆU ĐẶC TẢ GIAO DIỆN & TRẢI NGHIỆM NGƯỜI DÙNG (UI/UX SPECIFICATION)
## MODULE: TRA CỨU TỶ GIÁ & CÔNG CỤ QUY ĐỔI TIỀN TỆ (EXCHANGE RATES & CONVERTER)
*Dự án: FINORA - Trợ lý quản lý tài chính cá nhân & nhóm thông minh*
*Phong cách thiết kế: Solarn FinTech Style (Tiện ích thông minh, Bàn tính tài chính, Dữ liệu thời gian thực)*
*Căn cứ kỹ thuật: Module `exchange-rates` (`finora_be`)*

---

## 1. TỔNG QUAN THIẾT KẾ & VAI TRÒ NGHIỆP VỤ

Trong bối cảnh người dùng Finora có nhu cầu du lịch nước ngoài, mua sắm trên các sàn thương mại điện tử quốc tế (Amazon, Taobao) hoặc nắm giữ ví đa tiền tệ (VND, USD, EUR, JPY, GBP), **Công cụ Quy đổi & Tra cứu Tỷ giá (Exchange Rates)** đóng vai trò là một tiện ích tài chính không thể thiếu:
1. **Tính toán chuyển đổi nhanh 2 chiều:** Nhập số tiền nguồn $\rightarrow$ Tự động áp dụng tỷ giá thị trường thời gian thực và hiển thị số tiền quy đổi nhận được.
2. **Bảng theo dõi tỷ giá các cặp tiền phổ biến:** Cập nhật biến động theo ngày giữa VND và các đồng tiền mạnh trên thế giới.
3. **Tích hợp liền mạch vào Chuyển tiền nội bộ:** Khi chuyển tiền giữa tài khoản USD và VND, hệ thống tự động gọi API lấy tỷ giá áp dụng ngay trong form.

---

## 2. CHI TIẾT GIAO DIỆN & WIREFRAME ASCII (ASCII WIREFRAME)

### Màn hình Quy đổi Tiền tệ & Bảng Tỷ giá (Currency Converter Screen)

```text
+-------------------------------------------------------------+
| [<] Quy đổi tiền tệ & Tỷ giá                    [🔄 Cập nhật]|
+-------------------------------------------------------------+
|                                                             |
| BỘ QUY ĐỔI TIỀN TỆ THỜI GIAN THỰC:                          |
| +---------------------------------------------------------+ |
| | BẠN CHUYỂN ĐỔI:                                         | |
| | [ 🇺🇸 USD - Đô la Mỹ                                   ▼ ] |
| | $ 100                                                   | |
| +---------------------------------------------------------+ |
|                             │                               |
|                     [ ⇅ Đảo chiều tiền ]                    |
|                             ▼                               |
| +---------------------------------------------------------+ |
| | QUY ĐỔI THÀNH:                                          | |
| | [ 🇻🇳 VND - Đồng Việt Nam                              ▼ ] |
| | ₫ 2,545,000 VND                                         | |
| +---------------------------------------------------------+ |
| Tỷ giá tham chiếu: 1 USD = 25,450 VND (Cập nhật 5 phút trước)|
|                                                             |
| BẢNG TỶ GIÁ NGOẠI TỆ HÔM NAY (SO VỚI VND):                  |
|                                                             |
| [ Cặp tiền tệ ]              [ Tỷ giá ]         [ Biến động ]|
| ----------------------------------------------------------- |
| 🇺🇸 USD / VND                 ₫ 25,450           🟢 + 0.12%  |
| 🇪🇺 EUR / VND                 ₫ 27,620           🟢 + 0.05%  |
| 🇯🇵 JPY / VND                 ₫    168.5         🔴 - 0.20%  |
| 🇬🇧 GBP / VND                 ₫ 32,850           🟢 + 0.35%  |
| 🇸🇬 SGD / VND                 ₫ 19,420           🟢 + 0.08%  |
|                                                             |
| +---------------------------------------------------------+ |
| |         [ ⇄ CHUYỂN TIỀN VÀO VÍ ĐA TIỀN TỆ ]             | |
| +---------------------------------------------------------+ |
+-------------------------------------------------------------+
```

---

## 3. BẢNG ÁNH XẠ BACKEND APIS (`finora_be/exchange-rates`)

* **Tra cứu tỷ giá 2 đồng tiền:** `GET /api/v1/exchange-rates/:from/:to` (VD: `/exchange-rates/USD/VND`).
* **Tính toán quy đổi số tiền trực tiếp:** `GET /api/v1/exchange-rates/:from/:to?amount=100` $\rightarrow$ Trả về `ConvertCurrencyResponseDto` (`originalAmount: 100`, `convertedAmount: 2545000`, `rate: 25450`, `appliedAt`).
