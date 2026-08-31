import re
import easyocr

# Initialise the OCR reader once (downloads model on first run)
reader = easyocr.Reader(["en"], gpu=False)


def extract_text(image_path: str) -> dict:
    """Run OCR on the document image and return extracted fields."""
    results = reader.readtext(image_path)
    raw_text = " ".join(item[1] for item in results)

    data = {
        "raw_text": raw_text,
        "name": "Unknown",
        "passport_number": "Unknown",
        "nationality": "Unknown",
        "dob": "Unknown",
        "expiry": "Unknown",
    }

    match = re.search(r"[A-Z]\d{7,8}", raw_text)
    if match:
        data["passport_number"] = match.group()

    return data
