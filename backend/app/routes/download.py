from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse

from app.config.settings import settings
from app.services.file_service import safe_path

router = APIRouter()


@router.get("/download")
async def download_file(path: str = Query(...)):
    try:
        target = safe_path(settings.download_root_path, path)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid path")

    if not target.exists() or not target.is_file():
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(
        path=target,
        filename=target.name,
        media_type="application/octet-stream",
    )
