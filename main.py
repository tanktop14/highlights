from fastapi import FastAPI, UploadFile, File
import shutil
import uuid
import os
from fastapi.middleware.cors import CORSMiddleware

from highlights import generate_highlights

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"

os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------
# 1. UPLOAD + START PROCESSING
# ---------------------------
@app.post("/generate")
async def generate(file: UploadFile = File(...)):

    job_id = str(uuid.uuid4())

    input_path = os.path.join(UPLOAD_DIR, f"{job_id}.mp4")
    output_path = os.path.join(OUTPUT_DIR, f"{job_id}_output.mp4")

    # Datei speichern
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Highlight generieren
    result_path = generate_highlights(input_path)

    # Output verschieben
    os.rename(result_path, output_path)

    return {
        "job_id": job_id,
        "download_url": f"/download/{job_id}"
    }

# ---------------------------
# 2. DOWNLOAD ENDPOINT
# ---------------------------
from fastapi.responses import FileResponse

@app.get("/download/{job_id}")
def download(job_id: str):

    file_path = os.path.join(OUTPUT_DIR, f"{job_id}_output.mp4")

    return FileResponse(
        file_path,
        media_type="video/mp4",
        filename="highlights.mp4"
    )