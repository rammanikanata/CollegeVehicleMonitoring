import cv2
import easyocr

from config import OCR_LANGUAGE


class OCRReader:

    def __init__(self):

        print("Loading EasyOCR...")

        self.reader = easyocr.Reader(
            OCR_LANGUAGE,
            gpu=False
        )

        print("EasyOCR Loaded Successfully!")

    def resize_plate(self, image):

        if image is None or image.size == 0:
            return None

        height, width = image.shape[:2]

        # License plates are usually small,
        # so enlarge them before OCR.
        scale = 4

        resized = cv2.resize(
            image,
            (width * scale, height * scale),
            interpolation=cv2.INTER_CUBIC
        )

        return resized

    def enhance_plate(self, image):

        resized = self.resize_plate(image)

        if resized is None:
            return None

        # Convert to grayscale
        gray = cv2.cvtColor(
            resized,
            cv2.COLOR_BGR2GRAY
        )

        # Mild noise reduction
        gray = cv2.GaussianBlur(
            gray,
            (3, 3),
            0
        )

        # CLAHE improves local contrast
        clahe = cv2.createCLAHE(
            clipLimit=2.0,
            tileGridSize=(8, 8)
        )

        enhanced = clahe.apply(gray)

        return enhanced

    def run_ocr(self, image):

        if image is None or image.size == 0:
            return "", 0.0

        results = self.reader.readtext(
            image,
            detail=1,
            paragraph=False,
            text_threshold=0.5,
            low_text=0.3,
            link_threshold=0.3,
            mag_ratio=1.0
        )

        if not results:
            return "", 0.0

        best_text = ""
        best_confidence = 0.0

        for result in results:

            text = result[1]
            confidence = float(result[2])

            if confidence > best_confidence:

                best_text = text
                best_confidence = confidence

        return best_text, best_confidence

    def read(self, image):

        if image is None or image.size == 0:
            return "", 0.0

        # Original enlarged plate
        resized = self.resize_plate(image)

        # Enhanced plate
        enhanced = self.enhance_plate(image)

        # OCR on original
        original_text, original_confidence = self.run_ocr(
            resized
        )

        # OCR on enhanced
        enhanced_text, enhanced_confidence = self.run_ocr(
            enhanced
        )

        print()
        print("========== OCR RESULTS ==========")

        print(
            f"Original : {original_text} "
            f"| Confidence: {original_confidence:.2f}"
        )

        print(
            f"Enhanced : {enhanced_text} "
            f"| Confidence: {enhanced_confidence:.2f}"
        )

        print("=================================")
        print()

        # -----------------------------------------
        # Don't automatically trust the highest
        # confidence result.
        #
        # Prefer original image when both results
        # are available because threshold/over-
        # processed images were producing garbage.
        # -----------------------------------------

        if original_text:

            return original_text, original_confidence

        if enhanced_text:

            return enhanced_text, enhanced_confidence

        return "", 0.0