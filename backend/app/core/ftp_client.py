import ftplib
import os
from typing import Optional, BinaryIO
from ..core.config import settings


class FTPClient:
    def __init__(self):
        self.host = settings.FTP_HOST
        self.port = settings.FTP_PORT
        self.username = settings.FTP_USERNAME
        self.password = settings.FTP_PASSWORD
        self.base_path = settings.FTP_BASE_PATH
    
    def connect(self) -> ftplib.FTP:
        ftp = ftplib.FTP()
        ftp.connect(self.host, self.port)
        ftp.login(self.username, self.password)
        return ftp
    
    def upload_file(self, file_content: BinaryIO, remote_path: str) -> str:
        """上传文件到FTP服务器"""
        ftp = self.connect()
        try:
            # 创建目录
            self._ensure_directory(ftp, remote_path)
            
            # 上传文件
            ftp.storbinary(f"STOR {remote_path}", file_content)
            
            # 返回完整的远程路径
            full_path = f"{self.base_path}/{remote_path}"
            return full_path
        finally:
            ftp.quit()
    
    def download_file(self, remote_path: str, local_path: str):
        """从FTP服务器下载文件"""
        ftp = self.connect()
        try:
            with open(local_path, "wb") as f:
                ftp.retrbinary(f"RETR {remote_path}", f.write)
        finally:
            ftp.quit()
    
    def delete_file(self, remote_path: str):
        """删除FTP服务器上的文件"""
        ftp = self.connect()
        try:
            ftp.delete(remote_path)
        finally:
            ftp.quit()
    
    def list_files(self, remote_path: str) -> list:
        """列出FTP服务器目录中的文件"""
        ftp = self.connect()
        try:
            files = []
            ftp.retrlines(f"LIST {remote_path}", files.append)
            return files
        finally:
            ftp.quit()
    
    def _ensure_directory(self, ftp: ftplib.FTP, path: str):
        """确保目录存在，不存在则创建"""
        directory = os.path.dirname(path)
        if not directory:
            return
        
        # 分割路径
        parts = directory.split("/")
        current_path = ""
        
        for part in parts:
            if not part:
                current_path = "/"
                continue
            
            current_path = f"{current_path}/{part}" if current_path else part
            
            try:
                ftp.cwd(current_path)
            except ftplib.error_perm:
                ftp.mkd(current_path)
                ftp.cwd(current_path)


ftp_client = FTPClient()
