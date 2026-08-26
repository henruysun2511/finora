# pyrefly: ignore [missing-import]
from paddleocr import PaddleOCR


def main():
    ocr = PaddleOCR(
        lang="vi",
        device="gpu:0",
    )

    result = ocr.ocr(
        "tests/images/canva-hoá-đơn-kinh-doanh-thực-phẩm-xanh-lá-đơn-sắc-t-6Q-ZUnWNY.jpg",
        cls=True
    )

    for page in result:
        print(page)


if __name__ == "__main__":
    main()