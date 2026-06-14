import os
from typing import Optional, List
from ..core import ftp_client


def upload_file_to_ftp(
    file_content: bytes,
    remote_path: str,
    filename: str,
) -> str:
    """上传文件到FTP"""
    import io
    file_obj = io.BytesIO(file_content)
    full_path = ftp_client.upload_file(file_obj, remote_path)
    return full_path


def generate_ftp_path(
    device_no: str,
    file_type: str,
    filename: str,
) -> str:
    """生成FTP路径"""
    from datetime import datetime
    date_str = datetime.now().strftime("%Y%m%d")
    return f"{file_type}/{device_no}/{date_str}/{filename}"


def allowed_file(filename: str, allowed_extensions: List[str]) -> bool:
    """检查文件扩展名是否允许"""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in allowed_extensions


def get_file_extension(filename: str) -> str:
    """获取文件扩展名"""
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def format_file_size(size_bytes: int) -> str:
    """格式化文件大小"""
    for unit in ["B", "KB", "MB", "GB"]:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"
