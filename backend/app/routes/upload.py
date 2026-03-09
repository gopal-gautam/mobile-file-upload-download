from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List

from app.config.settings import settings
from app.services.file_service import sanitize_filename

router = APIRouter()


class UploadResponse(BaseModel):
    success: bool
    files: List[str]


@router.post("/upload", response_model=UploadResponse)
async def upload_files(files: List[UploadFile] = File(...)):
    saved = []
    for file in files:
        filename = sanitize_filename(file.filename or "upload")
        dest = settings.upload_path / filename
        # Avoid overwriting: append a counter if file exists
        counter = 1
        stem = dest.stem
        suffix = dest.suffix
        while dest.exists():
            dest = settings.upload_path / f"{stem}_{counter}{suffix}"
            counter += 1
        try:
            content = await file.read()
            dest.write_bytes(content)
            saved.append(dest.name)
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Failed to save {filename}: {e}")
    return UploadResponse(success=True, files=saved)
