class OCRParser:
    @staticmethod
    def parse(ocr_result) -> str:
        """
        Parses the raw PaddleOCR result into a readable text string.
        
        Args:
            ocr_result: The raw output from PaddleOCR.ocr()
            
        Returns:
            str: The extracted text, with each line separated by a newline.
        """
        if not ocr_result:
            return ""

        extracted_texts = []
        for page in ocr_result:
            if page is None:
                continue
            for line in page:
                # line structure: [ [[x1,y1], [x2,y2], [x3,y3], [x4,y4]], ("text", confidence) ]
                box, (text, score) = line
                extracted_texts.append(text)
        
        # Join lines with newlines
        return "\n".join(extracted_texts)
