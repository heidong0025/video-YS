import subprocess
import platform
from typing import Dict, List, Optional

from .ffmpeg_manager import FFMPEG_MANAGER


class HardwareAccelerator:
    """硬件加速检测和管理"""
    
    NVIDIA = "nvidia"
    AMD = "amd"
    INTEL = "intel"
    SOFTWARE = "software"
    
    def __init__(self):
        self.available_encoders = self._get_available_encoders()
    
    def _get_available_encoders(self) -> str:
        """获取FFmpeg支持的所有编码器"""
        try:
            ffmpeg_path = FFMPEG_MANAGER.get_ffmpeg()
            result = subprocess.run(
                [ffmpeg_path, "-encoders"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            return result.stdout
        except Exception:
            return ""
    
    def detect_best_accelerator(self) -> str:
        """检测最佳硬件加速方案"""
        if "h264_nvenc" in self.available_encoders or "hevc_nvenc" in self.available_encoders:
            return self.NVIDIA
        elif "h264_amf" in self.available_encoders or "hevc_amf" in self.available_encoders:
            return self.AMD
        elif "h264_qsv" in self.available_encoders or "hevc_qsv" in self.available_encoders:
            return self.INTEL
        return self.SOFTWARE
    
    def get_encoder(self, accelerator: str, codec: str = "h264") -> str:
        """获取指定加速器的编码器名称"""
        encoders = {
            self.NVIDIA: {"h264": "h264_nvenc", "hevc": "hevc_nvenc", "av1": "av1_nvenc"},
            self.AMD: {"h264": "h264_amf", "hevc": "hevc_amf", "av1": "av1_amf"},
            self.INTEL: {"h264": "h264_qsv", "hevc": "hevc_qsv", "av1": "av1_qsv"},
            self.SOFTWARE: {"h264": "libx264", "hevc": "libx265", "av1": "libaom-av1"}
        }
        return encoders.get(accelerator, {}).get(codec, "libx264")
    
    def get_available_accelerators(self) -> Dict[str, str]:
        """获取所有可用的加速器"""
        accelerators = {"software": "软件编码 (CPU)"}
        
        if "h264_nvenc" in self.available_encoders:
            accelerators[self.NVIDIA] = "NVIDIA NVENC"
        if "h264_amf" in self.available_encoders:
            accelerators[self.AMD] = "AMD AMF"
        if "h264_qsv" in self.available_encoders:
            accelerators[self.INTEL] = "Intel Quick Sync"
        
        return accelerators
