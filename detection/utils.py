import os
import re


def allowed_file(filename):

    allowed_extensions = {
        "jpg",
        "jpeg",
        "png",
        "webp",
    }

    return (
        "." in filename
        and filename.rsplit(
            ".",
            1
        )[1].lower()
        in allowed_extensions
    )


def ensure_directories():

    directories = [
        "uploads",
        "exports",
        "images",
        "outputs",
    ]

    for directory in directories:

        os.makedirs(
            directory,
            exist_ok=True
        )


def clean_plate_text(text):

    if not text:

        return ""

    text = text.upper()

    # Remove spaces and special characters
    text = re.sub(
        r"[^A-Z0-9]",
        "",
        text
    )

    return text


def normalize_plate_text(text):

    text = clean_plate_text(
        text
    )

    if not text:

        return ""

    chars = list(text)

    # =================================================
    # LETTER CORRECTIONS
    # First two positions should be letters
    # =================================================

    letter_map = {

        "0": "O",
        "1": "I",
        "2": "Z",
        "4": "A",
        "5": "S",
        "6": "G",
        "8": "B",
    }

    # =================================================
    # DIGIT CORRECTIONS
    # =================================================

    digit_map = {

        "O": "0",
        "Q": "0",
        "D": "0",

        "I": "1",
        "L": "1",

        "Z": "2",

        "S": "5",

        "G": "6",

        "B": "8",
    }

    # =================================================
    # STATE CODE
    # =================================================

    for i in range(
        min(2, len(chars))
    ):

        if chars[i] in letter_map:

            chars[i] = letter_map[
                chars[i]
            ]

    # =================================================
    # REGISTRATION NUMBER
    # Positions 2 and 3 should be digits
    # =================================================

    for i in range(
        2,
        min(4, len(chars))
    ):

        if chars[i] in digit_map:

            chars[i] = digit_map[
                chars[i]
            ]

    # =================================================
    # LAST FOUR CHARACTERS
    # =================================================

    if len(chars) >= 8:

        last_four_start = (
            len(chars) - 4
        )

        for i in range(
            last_four_start,
            len(chars)
        ):

            if chars[i] in digit_map:

                chars[i] = digit_map[
                    chars[i]
                ]

    return "".join(chars)


def validate_plate_text(text):

    if not text:

        return False

    # Reject incomplete OCR
    if len(text) < 8:

        return False

    # Prevent excessively long OCR
    if len(text) > 12:

        return False

    # First two characters = letters
    if not text[:2].isalpha():

        return False

    # Characters 3 and 4 = digits
    if not text[2:4].isdigit():

        return False

    # Last four characters = digits
    if not text[-4:].isdigit():

        return False

    return True


def process_plate_text(text):

    if not text:

        return ""

    normalized = normalize_plate_text(
        text
    )

    # Reject incomplete results
    if len(normalized) < 8:

        return ""

    # Validate plate structure
    if not validate_plate_text(
        normalized
    ):

        return ""

    return normalized