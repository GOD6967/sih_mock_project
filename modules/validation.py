import re


def validate_document_data(ocr_data: dict) -> dict:
    """Check whether extracted OCR fields follow expected document patterns."""
    flags = []
    is_valid = True

    passport_num = ocr_data.get("passport_number", "Unknown")
    if passport_num == "Unknown" or not re.match(r"^[A-Z]\d{7,8}$", passport_num):
        flags.append("Invalid or missing Passport Number")
        is_valid = False

    return {"is_valid": is_valid, "flags": flags}
