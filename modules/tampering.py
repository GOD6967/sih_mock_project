import os
from PIL import Image, ImageChops, ImageEnhance


def perform_ela(image_path: str, output_path: str, quality: int = 90) -> bool:
    """Generate an Error Level Analysis (ELA) image to highlight tampering."""
    try:
        original = Image.open(image_path).convert("RGB")

        temp_path = image_path + ".temp.jpg"
        original.save(temp_path, "JPEG", quality=quality)
        recompressed = Image.open(temp_path)

        diff = ImageChops.difference(original, recompressed)

        max_diff = max(ex[1] for ex in diff.getextrema()) or 1
        scale = 255.0 / max_diff

        ela_image = ImageEnhance.Brightness(diff).enhance(scale)
        ela_image.save(output_path)

        os.remove(temp_path)
        return True
    except Exception as e:
        print(f"ELA Error: {e}")
        return False
