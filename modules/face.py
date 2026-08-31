import os
import cv2
import numpy as np

# Paths to ONNX models (relative to project root)
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_YUNET_PATH = os.path.join(_BASE, "models", "yunet.onnx")
_SFACE_PATH = os.path.join(_BASE, "models", "sface.onnx")


def _detect_face(image: np.ndarray) -> np.ndarray | None:
    """Detect the largest face in the image using YuNet. Returns face bbox or None."""
    h, w = image.shape[:2]
    detector = cv2.FaceDetectorYN_create(_YUNET_PATH, "", (w, h), 0.5, 0.3, 5000)
    _, faces = detector.detect(image)

    if faces is None or len(faces) == 0:
        return None

    # Return the face with the highest confidence (last column is score)
    best = faces[np.argmax(faces[:, -1])]
    return best


def _get_embedding(image: np.ndarray, face: np.ndarray) -> np.ndarray:
    """Extract a 128-d face embedding using SFace."""
    recognizer = cv2.FaceRecognizerSF_create(_SFACE_PATH, "")
    aligned = recognizer.alignCrop(image, face)
    return recognizer.feature(aligned)


def verify_faces(doc_image_path: str, live_image_path: str) -> dict:
    """Detect faces in both images and compute cosine similarity."""
    doc_img = cv2.imread(doc_image_path)
    live_img = cv2.imread(live_image_path)

    if doc_img is None or live_img is None:
        return {"match": False, "similarity_score": 0.0, "note": "Could not read one or both images"}

    doc_face = _detect_face(doc_img)
    if doc_face is None:
        return {"match": False, "similarity_score": 0.0, "note": "No face detected in document"}

    live_face = _detect_face(live_img)
    if live_face is None:
        return {"match": False, "similarity_score": 0.0, "note": "No face detected in live photo"}

    doc_emb = _get_embedding(doc_img, doc_face)
    live_emb = _get_embedding(live_img, live_face)

    # Cosine similarity via OpenCV
    recognizer = cv2.FaceRecognizerSF_create(_SFACE_PATH, "")
    cosine_score = recognizer.match(doc_emb, live_emb, cv2.FaceRecognizerSF_FR_COSINE)
    cosine_score = round(float(cosine_score), 2)

    return {
        "match": cosine_score > 0.363,  # OpenCV recommended threshold
        "similarity_score": cosine_score,
        "note": "OpenCV 5.0 YuNet + SFace verification",
    }
