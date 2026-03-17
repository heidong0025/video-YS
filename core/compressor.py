import os
import json
import subprocess
import platform
from typing import Optional, Dict, List, Tuple

from .ffmpeg_manager import FFMPEG_MANAGER
from .hardware_accelerator import HardwareAccelerator


class VideoCompressor:
    """视频压缩核心类"""
    
    def __init__(self):
        self.hw_accelerator = HardwareAccelerator()
        self.current_accelerator = self.hw_accelerator.detect_best_accelerator()
    
    def get_video_info(self, input_path: str) -> Dict:
        """获取视频信息"""
        try:
            ffprobe_path = FFMPEG_MANAGER.get_ffprobe()
            result = subprocess.run(
                [ffprobe_path, "-v", "quiet", "-print_format", "json",
                 "-show_format", "-show_streams", input_path],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            return json.loads(result.stdout)
        except Exception as e:
            print(f"获取视频信息失败: {e}")
            return {}
    
    def get_file_times(self, filepath: str) -> Dict:
        """获取文件的创建时间和修改时间"""
        stat = os.stat(filepath)
        return {
            "creation_time": stat.st_ctime,
            "modification_time": stat.st_mtime,
            "access_time": stat.st_atime
        }
    
    def set_file_times(self, filepath: str, times: Dict):
        """设置文件的创建时间和修改时间"""
        try:
            os.utime(filepath, (times["access_time"], times["modification_time"]))
            if platform.system() == "Windows":
                import pywintypes
                import win32file
                import win32con
                
                handle = win32file.CreateFile(
                    filepath,
                    win32file.GENERIC_WRITE,
                    win32file.FILE_SHARE_READ | win32file.FILE_SHARE_WRITE,
                    None,
                    win32con.OPEN_EXISTING,
                    0,
                    None
                )
                creation_time = pywintypes.Time(times["creation_time"])
                win32file.SetFileTime(handle, creation_time, None, None)
                handle.Close()
        except Exception as e:
            print(f"设置文件时间失败: {e}")
    
    def build_command(self, input_path: str, output_path: str, params: Dict) -> List[str]:
        """构建FFmpeg命令"""
        accelerator = params.get("accelerator", "software")
        codec = params.get("codec", "h264")
        crf = params.get("crf", 23)
        preset = params.get("preset", "medium")
        resolution = params.get("resolution", "original")
        bitrate = params.get("bitrate")
        bitrate_mode = params.get("bitrate_mode", "crf")
        maxrate = params.get("maxrate")
        fps = params.get("fps")
        audio_bitrate = params.get("audio_bitrate", "128k")
        audio_codec = params.get("audio_codec", "aac")
        audio_samplerate = params.get("audio_samplerate")
        audio_channels = params.get("audio_channels")
        audio_volume = params.get("audio_volume", "1.0")
        copy_metadata = params.get("copy_metadata", True)
        hw_preset = params.get("hw_preset", "p4")
        pix_fmt = params.get("pix_fmt", "auto")
        color_range = params.get("color_range", "auto")
        gop_size = params.get("gop_size")
        b_frames = params.get("b_frames")
        threads = params.get("threads")
        tune = params.get("tune")
        profile = params.get("profile")
        level = params.get("level")
        faststart = params.get("faststart", True)
        denoise = params.get("denoise", "关闭")
        sharpen = params.get("sharpen", "关闭")
        crop = params.get("crop", "关闭")
        rotate = params.get("rotate", "关闭")
        brightness = params.get("brightness", "0")
        contrast = params.get("contrast", "1.0")
        saturation = params.get("saturation", "1.0")
        deinterlace = params.get("deinterlace", "关闭")
        custom_filter = params.get("custom_filter", "")
        
        encoder = self.hw_accelerator.get_encoder(accelerator, codec)
        ffmpeg_path = FFMPEG_MANAGER.get_ffmpeg()
        
        cmd = [ffmpeg_path, "-i", input_path]
        
        video_filters = []
        audio_filters = []
        
        if deinterlace != "关闭":
            video_filters.append(f"{deinterlace}=mode=0")
        
        if resolution != "original":
            scale_filter = self._get_scale_filter(resolution)
            if scale_filter:
                video_filters.append(scale_filter)
        
        if crop != "关闭":
            crop_filters = {
                "16:9": "crop=iw:iw*9/16:0:(ih-iw*9/16)/2",
                "4:3": "crop=iw:iw*3/4:0:(ih-iw*3/4)/2",
                "1:1": "crop=min(iw,ih):min(iw,ih):(iw-min(iw,ih))/2:(ih-min(iw,ih))/2",
                "9:16": "crop=iw*9/16:ih:(iw-iw*9/16)/2:0"
            }
            if crop in crop_filters:
                video_filters.append(crop_filters[crop])
        
        if rotate != "关闭":
            rotate_filters = {
                "90度顺时针": "transpose=1",
                "90度逆时针": "transpose=2",
                "180度": "transpose=1,transpose=1",
                "水平翻转": "hflip",
                "垂直翻转": "vflip"
            }
            if rotate in rotate_filters:
                video_filters.append(rotate_filters[rotate])
        
        if denoise != "关闭":
            denoise_strength = {"轻度": 2, "中度": 4, "重度": 6}
            strength = denoise_strength.get(denoise, 2)
            video_filters.append(f"hqdn3d={strength}:{strength}")
        
        if sharpen != "关闭":
            sharpen_strength = {"轻度": 0.5, "中度": 1.0, "重度": 1.5}
            strength = sharpen_strength.get(sharpen, 0.5)
            video_filters.append(f"unsharp=5:5:{strength}:5:5:0")
        
        if brightness != "0" or contrast != "1.0" or saturation != "1.0":
            eq_filter = f"eq=brightness={brightness}:contrast={contrast}:saturation={saturation}"
            video_filters.append(eq_filter)
        
        if custom_filter:
            video_filters.append(custom_filter)
        
        if accelerator == "software":
            if bitrate and bitrate_mode != "crf":
                if codec == "h264":
                    cmd.extend(["-c:v", "libx264", "-b:v", bitrate])
                    if bitrate_mode == "vbr" and maxrate:
                        cmd.extend(["-maxrate", maxrate, "-bufsize", f"{int(maxrate.replace('M', '').replace('k', '')) * 2}M"])
                elif codec == "hevc":
                    cmd.extend(["-c:v", "libx265", "-b:v", bitrate])
                    if bitrate_mode == "vbr" and maxrate:
                        cmd.extend(["-maxrate", maxrate, "-bufsize", f"{int(maxrate.replace('M', '').replace('k', '')) * 2}M"])
                cmd.extend(["-preset", preset])
            else:
                if codec == "h264":
                    cmd.extend(["-c:v", "libx264", "-crf", str(crf), "-preset", preset])
                elif codec == "hevc":
                    cmd.extend(["-c:v", "libx265", "-crf", str(crf), "-preset", preset])
                else:
                    cmd.extend(["-c:v", encoder])
            
            if tune and tune != "auto":
                cmd.extend(["-tune", tune])
            if profile and profile != "auto":
                cmd.extend(["-profile:v", profile])
            if level and level != "auto":
                cmd.extend(["-level", level])
                
        elif accelerator == "nvidia":
            cmd.extend(["-c:v", encoder])
            if bitrate:
                if bitrate_mode == "cbr":
                    cmd.extend(["-b:v", bitrate, "-minrate", bitrate, "-maxrate", bitrate, "-bufsize", f"{int(bitrate.replace('M', '').replace('k', '')) * 2}M"])
                else:
                    max_rate = maxrate or bitrate
                    cmd.extend(["-b:v", bitrate, "-maxrate", max_rate, "-bufsize", f"{int(max_rate.replace('M', '').replace('k', '')) * 2}M"])
                cmd.extend(["-preset", hw_preset])
            else:
                cmd.extend(["-cq", str(crf), "-preset", hw_preset])
            if profile and profile != "auto":
                cmd.extend(["-profile:v", profile])
                
        elif accelerator == "amd":
            cmd.extend(["-c:v", encoder])
            if bitrate:
                if bitrate_mode == "cbr":
                    cmd.extend(["-rc", "cbr", "-b:v", bitrate])
                else:
                    max_rate = maxrate or bitrate
                    cmd.extend(["-rc", "vbr_peak", "-b:v", bitrate, "-maxrate", max_rate])
                cmd.extend(["-quality", "balanced"])
            else:
                quality = max(0, min(51, crf))
                cmd.extend(["-quality", "balanced", "-rc", "cqp", "-qp_i", str(quality), "-qp_p", str(quality)])
                
        elif accelerator == "intel":
            cmd.extend(["-c:v", encoder])
            if bitrate:
                if bitrate_mode == "cbr":
                    cmd.extend(["-rc", "cbr", "-b:v", bitrate])
                else:
                    max_rate = maxrate or bitrate
                    cmd.extend(["-rc", "vbr", "-b:v", bitrate, "-maxrate", max_rate])
                cmd.extend(["-look_ahead", "1"])
            else:
                qsv_quality = max(1, min(51, crf))
                cmd.extend(["-global_quality", str(qsv_quality), "-look_ahead", "1"])
        else:
            cmd.extend(["-c:v", encoder])
        
        if gop_size and gop_size != "auto":
            cmd.extend(["-g", gop_size])
        if b_frames and b_frames != "auto":
            cmd.extend(["-bf", b_frames])
        if threads and threads != "auto":
            cmd.extend(["-threads", threads])
        if pix_fmt and pix_fmt != "auto":
            cmd.extend(["-pix_fmt", pix_fmt])
        if color_range and color_range != "auto":
            cmd.extend(["-color_range", color_range])
        
        if video_filters:
            cmd.extend(["-vf", ",".join(video_filters)])
        
        if fps:
            cmd.extend(["-r", str(fps)])
        
        if audio_codec != "copy":
            cmd.extend(["-c:a", audio_codec, "-b:a", audio_bitrate])
            if audio_samplerate and audio_samplerate != "original":
                cmd.extend(["-ar", str(audio_samplerate)])
            if audio_channels and audio_channels != "original":
                cmd.extend(["-ac", str(audio_channels)])
            if audio_volume and audio_volume != "1.0":
                audio_filters.append(f"volume={audio_volume}")
        else:
            cmd.extend(["-c:a", "copy"])
        
        if audio_filters:
            cmd.extend(["-af", ",".join(audio_filters)])
        
        if copy_metadata:
            cmd.extend(["-map_metadata", "0"])
        
        movflags = []
        if faststart:
            movflags.append("+faststart")
        if movflags:
            cmd.extend(["-movflags", "".join(movflags)])
        
        cmd.extend(["-y", output_path])
        
        return cmd
    
    def _get_scale_filter(self, resolution: str) -> Optional[str]:
        """获取缩放滤镜"""
        resolutions = {
            "4K": "scale=-2:2160",
            "1080p": "scale=-2:1080",
            "720p": "scale=-2:720",
            "480p": "scale=-2:480",
            "360p": "scale=-2:360"
        }
        return resolutions.get(resolution)
    
    def compress(self, input_path: str, output_path: str, params: Dict, progress_callback=None) -> Tuple[bool, str]:
        """执行压缩"""
        original_times = self.get_file_times(input_path)
        
        cmd = self.build_command(input_path=input_path, output_path=output_path, params=params)
        
        print(f"执行命令: {' '.join(cmd)}")
        
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            
            duration = self._get_duration(input_path)
            stderr_output = []
            
            while True:
                line = process.stderr.readline()
                if not line and process.poll() is not None:
                    break
                
                try:
                    line_text = line.decode('utf-8', errors='replace')
                except:
                    line_text = line.decode('gbk', errors='replace')
                stderr_output.append(line_text)
                
                if progress_callback and duration > 0:
                    progress = self._parse_progress(line_text, duration)
                    if progress is not None:
                        progress_callback(progress)
            
            stderr_text = ''.join(stderr_output)
            
            if process.returncode == 0:
                output_size = os.path.getsize(output_path) if os.path.exists(output_path) else 0
                if output_size == 0:
                    return False, f"输出文件大小为0，可能是硬件加速不兼容。错误信息:\n{stderr_text[-2000:]}"
                self.set_file_times(output_path, original_times)
                return True, "压缩完成"
            else:
                if params.get("accelerator") != "software":
                    print(f"硬件加速失败，尝试软件编码...")
                    params_fallback = params.copy()
                    params_fallback["accelerator"] = "software"
                    return self.compress(input_path, output_path, params_fallback, progress_callback)
                return False, f"压缩失败:\n{stderr_text[-2000:]}"
                
        except Exception as e:
            return False, f"压缩出错: {str(e)}"
    
    def _get_duration(self, filepath: str) -> float:
        """获取视频时长"""
        try:
            ffprobe_path = FFMPEG_MANAGER.get_ffprobe()
            result = subprocess.run(
                [ffprobe_path, "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=noprint_wrappers=1:nokey=1", filepath],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            return float(result.stdout.strip())
        except:
            return 0
    
    def _parse_progress(self, line: str, duration: float) -> Optional[float]:
        """解析进度"""
        if "time=" in line:
            try:
                time_str = line.split("time=")[1].split()[0]
                h, m, s = time_str.split(":")
                current = int(h) * 3600 + int(m) * 60 + float(s)
                return min(current / duration * 100, 100)
            except:
                pass
        return None
