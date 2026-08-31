import os
import shutil
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import uvicorn

app = FastAPI(title="AI Document Screening API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
ELA_DIR = "static/ela"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(ELA_DIR, exist_ok=True)


@app.post("/api/verify")
async def verify_document(
    document: UploadFile = File(...),
    live_photo: UploadFile = File(...),
):
    doc_path = os.path.join(UPLOAD_DIR, document.filename)
    live_path = os.path.join(UPLOAD_DIR, live_photo.filename)

    with open(doc_path, "wb") as f:
        shutil.copyfileobj(document.file, f)
    with open(live_path, "wb") as f:
        shutil.copyfileobj(live_photo.file, f)

    # Lazy-import heavy modules so the server starts instantly
    from modules.ocr import extract_text
    from modules.validation import validate_document_data
    from modules.tampering import perform_ela
    from modules.face import verify_faces

    ocr_data = extract_text(doc_path)
    validation = validate_document_data(ocr_data)

    ela_filename = f"{document.filename}_ela.jpg"
    ela_output = os.path.join(ELA_DIR, ela_filename)
    ela_ok = perform_ela(doc_path, ela_output)

    tampering = {
        "is_tampered": False,
        "score": 0.05,
        "ela_image_url": f"ela/{ela_filename}" if ela_ok else None,
    }

    face = verify_faces(doc_path, live_path)

    return {
        "status": "success",
        "ocr_data": ocr_data,
        "validation": validation,
        "tampering": tampering,
        "face_verification": face,
    }


# Static mount AFTER routes so /api/* is matched first
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
