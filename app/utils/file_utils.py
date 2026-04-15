from pathlib import Path


def allowed_file(filename: str, allowed_extensions: set[str]) -> bool:
    if "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in allowed_extensions


def safe_filename(file_name: str) -> str:
    invalid = '<>:"/\\|?*\n\r\t'
    output = "".join("_" if ch in invalid else ch for ch in file_name).strip(" .")
    return output or "uploaded_file"


def ensure_suffix(file_path: Path, suffix: str) -> Path:
    if file_path.suffix.lower() == suffix.lower():
        return file_path
    return file_path.with_suffix(suffix)
