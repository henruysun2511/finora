class OCRParser:
    @staticmethod
    def parse(ocr_result) -> str:
        """
        Chuyển kết quả thô từ PaddleOCR thành văn bản có giữ nguyên cấu trúc hàng ngang
        bằng cách gom nhóm các khung chữ có tọa độ Y gần nhau.
        """
        if not ocr_result:
            return ""

        items = []
        for page in ocr_result:
            if page is None:
                continue

            # Hỗ trợ định dạng PaddleOCR 3.x / PaddleX (dict hoặc OCRResult có rec_texts & rec_polys/dt_polys)
            if hasattr(page, "get") or isinstance(page, dict):
                texts = page.get("rec_texts") or []
                polys = page.get("rec_polys") or page.get("dt_polys") or []
                for idx, text in enumerate(texts):
                    clean_text = str(text or "").strip()
                    if not clean_text or idx >= len(polys):
                        continue
                    try:
                        box = polys[idx]
                        xs = [float(pt[0]) for pt in box]
                        ys = [float(pt[1]) for pt in box]
                        x_min = min(xs)
                        y_center = (min(ys) + max(ys)) / 2.0
                        height = max(1.0, max(ys) - min(ys))
                        items.append((y_center, x_min, height, clean_text))
                    except Exception:
                        continue
                continue

            for line in page:
                # line structure (PaddleOCR v2): [ [[x1,y1], [x2,y2], [x3,y3], [x4,y4]], ("text", confidence) ]
                try:
                    box, (text, _score) = line
                    clean_text = (text or "").strip()
                    if not clean_text:
                        continue
                    xs = [pt[0] for pt in box]
                    ys = [pt[1] for pt in box]
                    x_min = min(xs)
                    y_center = (min(ys) + max(ys)) / 2.0
                    height = max(1.0, max(ys) - min(ys))
                    items.append((y_center, x_min, height, clean_text))
                except Exception:
                    continue

        if not items:
            return ""

        # Sắp xếp từ trên xuống dưới theo y_center
        items.sort(key=lambda item: item[0])

        heights = sorted(item[2] for item in items)
        median_height = heights[len(heights) // 2]
        y_tolerance = max(10.0, median_height * 0.55)

        rows = []
        current_row = [items[0]]
        current_y = items[0][0]

        for item in items[1:]:
            if abs(item[0] - current_y) <= y_tolerance:
                current_row.append(item)
                current_y = sum(r[0] for r in current_row) / len(current_row)
            else:
                rows.append(current_row)
                current_row = [item]
                current_y = item[0]
        rows.append(current_row)

        # Sắp xếp từng hàng từ trái sang phải theo x_min
        formatted_lines = []
        for row in rows:
            row.sort(key=lambda item: item[1])
            formatted_lines.append("  ".join(item[3] for item in row))

        return "\n".join(formatted_lines)
