from pathlib import Path


def safe_path(base: Path, relative: str) -> Path:
    """Resolve a relative path under base, raising ValueError on traversal."""
    resolved = (base / relative).resolve()
    if not resolved.is_relative_to(base.resolve()):
        raise ValueError("Path traversal detected")
    return resolved


def sanitize_filename(name: str) -> str:
    """Strip path components and replace unsafe characters."""
    name = Path(name).name
    safe = "".join(c if c.isalnum() or c in "._- " else "_" for c in name)
    return safe or "file"
