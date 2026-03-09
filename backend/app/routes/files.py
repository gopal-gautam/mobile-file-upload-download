from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel
from typing import List, Literal

from app.config.settings import settings
from app.services.file_service import safe_path

router = APIRouter()


class FileItem(BaseModel):
    name: str
    type: Literal["file", "folder"]
    size: int | None = None


class FilesResponse(BaseModel):
    items: List[FileItem]


@router.get("/files", response_model=FilesResponse)
async def list_files(path: str = Query(default="")):
    try:
        target = safe_path(settings.download_root_path, path)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid path")

    if not target.exists() or not target.is_dir():
        raise HTTPException(status_code=404, detail="Directory not found")

    items = []
    for entry in sorted(target.iterdir(), key=lambda e: (e.is_file(), e.name.lower())):
        if entry.is_dir():
            items.append(FileItem(name=entry.name, type="folder"))
        else:
            items.append(FileItem(name=entry.name, type="file", size=entry.stat().st_size))

    return FilesResponse(items=items)
