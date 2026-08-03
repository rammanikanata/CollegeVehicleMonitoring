import easyocr
import re

from config import OCR_LANGUAGE


class OCRReader:
    """
    Reads text from a cropped license plate image.
    """

    def __init__(self):
        print("Loading EasyOCR...")
        self.reader = easyocr.Reader(OCR_LANGUAGE)
        print("EasyOCR Loaded Successfully!")

    def clean_text(self, text):
        """
        Remove unwanted characters from OCR result.
        """

        text = text.upper()

        # Keep only letters and numbers
        text = re.sub(r'[^A-Z0-9]', '', text)

        return text

    def read(self, plate_image):
        """
        Read text from the license plate image.
        """

        if plate_image is None or plate_image.size == 0:
            return ""

        results = self.reader.readtext(plate_image)

        if not results:
            return ""

        # Take the highest confidence result
        text = results[0][1]

        return self.clean_text(text)