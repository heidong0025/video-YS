import os
import platform
import subprocess
import shutil
import zipfile
import urllib.request
from typing import Optional


class FFmpegManager:
    """FFmpeg管理器 - 自动检测和配置FFmpeg"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.ffmpeg_path = None
        self.ffprobe_path = None
        self._setup_ffmpeg()
    
    def _setup_ffmpeg(self):
        """设置FFmpeg路径"""
        self.ffmpeg_path = self._find_ffmpeg()
        self.ffprobe_path = self._find_ffprobe()
        
        if not self.ffmpeg_path:
            self._download_ffmpeg()
    
    def _get_ffmpeg_dir(self) -> str:
        """获取FFmpeg目录"""
        return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ffmpeg")
    
    def _find_ffmpeg(self) -> Optional[str]:
        """查找FFmpeg可执行文件"""
        ffmpeg_dir = self._get_ffmpeg_dir()
        
        if platform.system() == "Windows":
            local_ffmpeg = os.path.join(ffmpeg_dir, "bin", "ffmpeg.exe")
            if os.path.exists(local_ffmpeg):
                return local_ffmpeg
        else:
            local_ffmpeg = os.path.join(ffmpeg_dir, "bin", "ffmpeg")
            if os.path.exists(local_ffmpeg):
                return local_ffmpeg
        
        system_ffmpeg = shutil.which("ffmpeg")
        if system_ffmpeg:
            return system_ffmpeg
        
        try:
            import imageio_ffmpeg
            return imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            pass
        
        return None
    
    def _find_ffprobe(self) -> Optional[str]:
        """查找FFprobe可执行文件"""
        ffmpeg_dir = self._get_ffmpeg_dir()
        
        if platform.system() == "Windows":
            local_ffprobe = os.path.join(ffmpeg_dir, "bin", "ffprobe.exe")
            if os.path.exists(local_ffprobe):
                return local_ffprobe
        else:
            local_ffprobe = os.path.join(ffmpeg_dir, "bin", "ffprobe")
            if os.path.exists(local_ffprobe):
                return local_ffprobe
        
        system_ffprobe = shutil.which("ffprobe")
        if system_ffprobe:
            return system_ffprobe
        
        if self.ffmpeg_path:
            ffmpeg_dir_path = os.path.dirname(self.ffmpeg_path)
            if platform.system() == "Windows":
                ffprobe_candidate = os.path.join(ffmpeg_dir_path, "ffprobe.exe")
            else:
                ffprobe_candidate = os.path.join(ffmpeg_dir_path, "ffprobe")
            if os.path.exists(ffprobe_candidate):
                return ffprobe_candidate
        
        return None
    
    def _download_ffmpeg(self):
        """下载FFmpeg"""
        ffmpeg_dir = self._get_ffmpeg_dir()
        os.makedirs(ffmpeg_dir, exist_ok=True)
        
        system = platform.system()
        machine = platform.machine().lower()
        
        if system == "Windows":
            if machine in ["amd64", "x86_64", "x64"]:
                url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
            else:
                url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
        elif system == "Darwin":
            url = "https://evermeet.cx/ffmpeg/getrelease/ffmpeg/zip"
        else:
            print("Linux用户请使用包管理器安装FFmpeg: sudo apt install ffmpeg")
            return
        
        print(f"正在下载FFmpeg...")
        try:
            zip_path = os.path.join(ffmpeg_dir, "ffmpeg.zip")
            urllib.request.urlretrieve(url, zip_path)
            
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(ffmpeg_dir)
            
            os.remove(zip_path)
            
            for root, dirs, files in os.walk(ffmpeg_dir):
                for f in files:
                    if f == "ffmpeg.exe" or f == "ffmpeg":
                        self.ffmpeg_path = os.path.join(root, f)
                    elif f == "ffprobe.exe" or f == "ffprobe":
                        self.ffprobe_path = os.path.join(root, f)
            
            print("FFmpeg下载完成!")
        except Exception as e:
            print(f"下载FFmpeg失败: {e}")
    
    def get_ffmpeg(self) -> str:
        """获取FFmpeg路径"""
        if not self.ffmpeg_path:
            raise FileNotFoundError("未找到FFmpeg，请手动下载并放入ffmpeg目录")
        return self.ffmpeg_path
    
    def get_ffprobe(self) -> str:
        """获取FFprobe路径"""
        if not self.ffprobe_path:
            raise FileNotFoundError("未找到FFprobe")
        return self.ffprobe_path
    
    def is_available(self) -> bool:
        """检查FFmpeg是否可用"""
        return self.ffmpeg_path is not None and os.path.exists(self.ffmpeg_path)


FFMPEG_MANAGER = FFmpegManager()
