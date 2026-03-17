import tkinter as tk
from tkinter import ttk
from typing import Dict, Optional, Callable

from config import BITRATE_OPTIONS, AUDIO_BITRATE_OPTIONS
from core import VideoCompressor


class AdvancedModeFrame(ttk.LabelFrame):
    """高级模式设置框架"""
    
    def __init__(self, parent, compressor: VideoCompressor, on_params_changed: Optional[Callable] = None):
        super().__init__(parent, text="高级模式设置", padding="5")
        self.compressor = compressor
        self.on_params_changed = on_params_changed
        
        self._setup_ui()
    
    def _setup_ui(self):
        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        video_frame = ttk.Frame(notebook, padding="5")
        notebook.add(video_frame, text="视频设置")
        self._setup_video_settings(video_frame)
        
        audio_frame = ttk.Frame(notebook, padding="5")
        notebook.add(audio_frame, text="音频设置")
        self._setup_audio_settings(audio_frame)
        
        filter_frame = ttk.Frame(notebook, padding="5")
        notebook.add(filter_frame, text="滤镜设置")
        self._setup_filter_settings(filter_frame)
        
        advanced_frame = ttk.Frame(notebook, padding="5")
        notebook.add(advanced_frame, text="高级选项")
        self._setup_advanced_options(advanced_frame)
    
    def _setup_video_settings(self, parent):
        row = 0
        ttk.Label(parent, text="编码器:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.codec_var = tk.StringVar(value="h264")
        codec_combo = ttk.Combobox(parent, textvariable=self.codec_var,
                                   values=["h264", "hevc", "av1"], state="readonly", width=15)
        codec_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="硬件加速:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.hw_accel_var = tk.StringVar(value=self.compressor.current_accelerator)
        self.hw_combo = ttk.Combobox(parent, textvariable=self.hw_accel_var,
                                     state="readonly", width=15)
        self._update_hw_options()
        self.hw_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 1
        ttk.Label(parent, text="码率模式:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.bitrate_mode_var = tk.StringVar(value="crf")
        bitrate_mode_combo = ttk.Combobox(parent, textvariable=self.bitrate_mode_var,
                                          values=["crf", "cbr", "vbr"], state="readonly", width=15)
        bitrate_mode_combo.grid(row=row, column=1, padx=5, pady=3)
        bitrate_mode_combo.bind("<<ComboboxSelected>>", self._on_bitrate_mode_change)
        
        ttk.Label(parent, text="编码预设:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.preset_var = tk.StringVar(value="medium")
        preset_combo = ttk.Combobox(parent, textvariable=self.preset_var,
                                    values=["ultrafast", "superfast", "veryfast", "faster", 
                                           "fast", "medium", "slow", "slower", "veryslow"],
                                    state="readonly", width=12)
        preset_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 2
        ttk.Label(parent, text="CRF质量:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.crf_var = tk.IntVar(value=23)
        self.crf_scale = ttk.Scale(parent, from_=0, to=51, variable=self.crf_var,
                             orient=tk.HORIZONTAL, length=150)
        self.crf_scale.grid(row=row, column=1, padx=5, pady=3)
        self.crf_label = ttk.Label(parent, text="23")
        self.crf_label.grid(row=row, column=1, sticky=tk.E, padx=5)
        self.crf_scale.bind("<Motion>", lambda e: self.crf_label.config(text=str(self.crf_var.get())))
        
        ttk.Label(parent, text="(0最好-51最差)").grid(row=row, column=2, columnspan=2, sticky=tk.W)
        
        row = 3
        ttk.Label(parent, text="视频码率:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.bitrate_var = tk.StringVar(value="6M")
        self.bitrate_combo = ttk.Combobox(parent, textvariable=self.bitrate_var,
                                          values=BITRATE_OPTIONS, width=15)
        self.bitrate_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="最大码率:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.maxrate_var = tk.StringVar(value="8M")
        self.maxrate_combo = ttk.Combobox(parent, textvariable=self.maxrate_var,
                                          values=BITRATE_OPTIONS, width=12)
        self.maxrate_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 4
        ttk.Label(parent, text="分辨率:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.resolution_var = tk.StringVar(value="original")
        res_combo = ttk.Combobox(parent, textvariable=self.resolution_var,
                                 values=["original", "4K", "1080p", "720p", "480p", "360p"],
                                 state="readonly", width=15)
        res_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="帧率:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.fps_var = tk.StringVar(value="original")
        fps_combo = ttk.Combobox(parent, textvariable=self.fps_var,
                                 values=["original", "60", "50", "30", "25", "24", "15"],
                                 state="readonly", width=12)
        fps_combo.grid(row=row, column=3, padx=5, pady=3)
    
    def _setup_audio_settings(self, parent):
        row = 0
        ttk.Label(parent, text="音频编码:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.audio_codec_var = tk.StringVar(value="aac")
        audio_codec_combo = ttk.Combobox(parent, textvariable=self.audio_codec_var,
                                         values=["aac", "mp3", "opus", "ac3", "flac", "copy"], 
                                         state="readonly", width=15)
        audio_codec_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="音频码率:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.audio_bitrate_var = tk.StringVar(value="128k")
        audio_bitrate_combo = ttk.Combobox(parent, textvariable=self.audio_bitrate_var,
                                           values=AUDIO_BITRATE_OPTIONS,
                                           state="readonly", width=12)
        audio_bitrate_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 1
        ttk.Label(parent, text="采样率:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.audio_samplerate_var = tk.StringVar(value="original")
        samplerate_combo = ttk.Combobox(parent, textvariable=self.audio_samplerate_var,
                                        values=["original", "48000", "44100", "22050"],
                                        state="readonly", width=15)
        samplerate_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="声道:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.audio_channels_var = tk.StringVar(value="original")
        channels_combo = ttk.Combobox(parent, textvariable=self.audio_channels_var,
                                      values=["original", "1", "2", "6"],
                                      state="readonly", width=12)
        channels_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 2
        ttk.Label(parent, text="音量调节:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.audio_volume_var = tk.StringVar(value="1.0")
        volume_combo = ttk.Combobox(parent, textvariable=self.audio_volume_var,
                                    values=["0.5", "0.8", "1.0", "1.2", "1.5", "2.0"],
                                    state="readonly", width=15)
        volume_combo.grid(row=row, column=1, padx=5, pady=3)
        ttk.Label(parent, text="(1.0=原始音量)").grid(row=row, column=2, columnspan=2, sticky=tk.W)
    
    def _setup_filter_settings(self, parent):
        row = 0
        ttk.Label(parent, text="去噪:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.denoise_var = tk.StringVar(value="关闭")
        denoise_combo = ttk.Combobox(parent, textvariable=self.denoise_var,
                                     values=["关闭", "轻度", "中度", "重度"],
                                     state="readonly", width=15)
        denoise_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="锐化:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.sharpen_var = tk.StringVar(value="关闭")
        sharpen_combo = ttk.Combobox(parent, textvariable=self.sharpen_var,
                                     values=["关闭", "轻度", "中度", "重度"],
                                     state="readonly", width=12)
        sharpen_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 1
        ttk.Label(parent, text="裁剪:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.crop_var = tk.StringVar(value="关闭")
        crop_combo = ttk.Combobox(parent, textvariable=self.crop_var,
                                  values=["关闭", "16:9", "4:3", "1:1", "9:16", "自定义"],
                                  state="readonly", width=15)
        crop_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="旋转:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.rotate_var = tk.StringVar(value="关闭")
        rotate_combo = ttk.Combobox(parent, textvariable=self.rotate_var,
                                    values=["关闭", "90度顺时针", "90度逆时针", "180度", "水平翻转", "垂直翻转"],
                                    state="readonly", width=12)
        rotate_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 2
        ttk.Label(parent, text="亮度:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.brightness_var = tk.StringVar(value="0")
        brightness_combo = ttk.Combobox(parent, textvariable=self.brightness_var,
                                        values=["-0.5", "-0.2", "0", "0.2", "0.5"],
                                        state="readonly", width=15)
        brightness_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="对比度:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.contrast_var = tk.StringVar(value="1.0")
        contrast_combo = ttk.Combobox(parent, textvariable=self.contrast_var,
                                      values=["0.5", "0.8", "1.0", "1.2", "1.5"],
                                      state="readonly", width=12)
        contrast_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 3
        ttk.Label(parent, text="饱和度:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.saturation_var = tk.StringVar(value="1.0")
        saturation_combo = ttk.Combobox(parent, textvariable=self.saturation_var,
                                        values=["0", "0.5", "1.0", "1.5", "2.0"],
                                        state="readonly", width=15)
        saturation_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="去隔行:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.deinterlace_var = tk.StringVar(value="关闭")
        deinterlace_combo = ttk.Combobox(parent, textvariable=self.deinterlace_var,
                                         values=["关闭", "yadif", "bwdif"],
                                         state="readonly", width=12)
        deinterlace_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 4
        ttk.Label(parent, text="自定义滤镜:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.custom_filter_var = tk.StringVar(value="")
        custom_filter_entry = ttk.Entry(parent, textvariable=self.custom_filter_var, width=40)
        custom_filter_entry.grid(row=row, column=1, columnspan=3, padx=5, pady=3, sticky=tk.W)
    
    def _setup_advanced_options(self, parent):
        row = 0
        ttk.Label(parent, text="GOP大小:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.gop_size_var = tk.StringVar(value="auto")
        gop_combo = ttk.Combobox(parent, textvariable=self.gop_size_var,
                                 values=["auto", "12", "24", "30", "60", "120", "250"],
                                 state="readonly", width=15)
        gop_combo.grid(row=row, column=1, padx=5, pady=3)
        ttk.Label(parent, text="(关键帧间隔)").grid(row=row, column=2, columnspan=2, sticky=tk.W)
        
        row = 1
        ttk.Label(parent, text="B帧数量:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.b_frames_var = tk.StringVar(value="auto")
        b_frames_combo = ttk.Combobox(parent, textvariable=self.b_frames_var,
                                      values=["auto", "0", "1", "2", "3", "4"],
                                      state="readonly", width=15)
        b_frames_combo.grid(row=row, column=1, padx=5, pady=3)
        
        ttk.Label(parent, text="线程数:").grid(row=row, column=2, sticky=tk.W, padx=5)
        self.threads_var = tk.StringVar(value="auto")
        threads_combo = ttk.Combobox(parent, textvariable=self.threads_var,
                                     values=["auto", "1", "2", "4", "6", "8", "12", "16"],
                                     state="readonly", width=12)
        threads_combo.grid(row=row, column=3, padx=5, pady=3)
        
        row = 2
        ttk.Label(parent, text="硬件预设:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.hw_preset_var = tk.StringVar(value="p4")
        hw_preset_combo = ttk.Combobox(parent, textvariable=self.hw_preset_var,
                                       values=["p1", "p2", "p3", "p4", "p5", "p6", "p7"],
                                       state="readonly", width=15)
        hw_preset_combo.grid(row=row, column=1, padx=5, pady=3)
        ttk.Label(parent, text="(p1最快/p7最慢质量最高)").grid(row=row, column=2, columnspan=2, sticky=tk.W)
        
        row = 3
        ttk.Label(parent, text="编码配置:").grid(row=row, column=0, sticky=tk.W, padx=5)
        self.tune_var = tk.StringVar(value="auto")
        tune_combo = ttk.Combobox(parent, textvariable=self.tune_var,
                                  values=["auto", "film", "animation", "grain", "stillimage", "fastdecode", "zerolatency"],
                                  state="readonly", width=15)
        tune_combo.grid(row=row, column=1, padx=5, pady=3)
        ttk.Label(parent, text="(针对特定内容优化)").grid(row=row, column=2, columnspan=2, sticky=tk.W)
        
        row = 4
        self.faststart_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="启用faststart (网络播放优化)", variable=self.faststart_var).grid(row=row, column=0, columnspan=2, sticky=tk.W, padx=5)
        
        self.copy_metadata_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(parent, text="保留元数据", variable=self.copy_metadata_var).grid(row=row, column=2, columnspan=2, sticky=tk.W, padx=5)
    
    def _update_hw_options(self):
        accelerators = self.compressor.hw_accelerator.get_available_accelerators()
        self.hw_combo['values'] = list(accelerators.values())
        current = accelerators.get(self.compressor.current_accelerator, accelerators["software"])
        self.hw_accel_var.set(current)
    
    def _on_bitrate_mode_change(self, event=None):
        mode = self.bitrate_mode_var.get()
        if mode == "crf":
            self.crf_scale.config(state=tk.NORMAL)
            self.bitrate_combo.config(state="disabled")
        else:
            self.crf_scale.config(state=tk.DISABLED)
            self.bitrate_combo.config(state="normal")
        
        if self.on_params_changed:
            self.on_params_changed()
    
    def get_params(self) -> Dict:
        fps = None if self.fps_var.get() == "original" else int(self.fps_var.get())
        
        bitrate_mode = self.bitrate_mode_var.get()
        if bitrate_mode == "crf":
            bitrate = None
        else:
            bitrate = self.bitrate_var.get()
        
        audio_samplerate = None if self.audio_samplerate_var.get() == "original" else int(self.audio_samplerate_var.get())
        audio_channels = None if self.audio_channels_var.get() == "original" else int(self.audio_channels_var.get())
        
        gop_size = None if self.gop_size_var.get() == "auto" else int(self.gop_size_var.get())
        b_frames = None if self.b_frames_var.get() == "auto" else int(self.b_frames_var.get())
        threads = None if self.threads_var.get() == "auto" else int(self.threads_var.get())
        
        return {
            "accelerator": self._get_accelerator_key(self.hw_accel_var.get()),
            "codec": self.codec_var.get(),
            "crf": self.crf_var.get(),
            "preset": self.preset_var.get(),
            "resolution": self.resolution_var.get(),
            "bitrate": bitrate,
            "bitrate_mode": bitrate_mode,
            "maxrate": self.maxrate_var.get(),
            "fps": fps,
            "audio_codec": self.audio_codec_var.get(),
            "audio_bitrate": self.audio_bitrate_var.get(),
            "audio_samplerate": audio_samplerate,
            "audio_channels": audio_channels,
            "audio_volume": self.audio_volume_var.get(),
            "copy_metadata": self.copy_metadata_var.get(),
            "hw_preset": self.hw_preset_var.get(),
            "gop_size": gop_size,
            "b_frames": b_frames,
            "threads": threads,
            "tune": self.tune_var.get(),
            "faststart": self.faststart_var.get(),
            "denoise": self.denoise_var.get(),
            "sharpen": self.sharpen_var.get(),
            "crop": self.crop_var.get(),
            "rotate": self.rotate_var.get(),
            "brightness": self.brightness_var.get(),
            "contrast": self.contrast_var.get(),
            "saturation": self.saturation_var.get(),
            "deinterlace": self.deinterlace_var.get(),
            "custom_filter": self.custom_filter_var.get()
        }
    
    def _get_accelerator_key(self, display_name: str) -> str:
        accelerators = self.compressor.hw_accelerator.get_available_accelerators()
        for key, value in accelerators.items():
            if value == display_name:
                return key
        return "software"
