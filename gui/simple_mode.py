import tkinter as tk
from tkinter import ttk
from typing import Dict, Callable, Optional

from config import BITRATE_OPTIONS
from core import VideoCompressor


class SimpleModeFrame(ttk.LabelFrame):
    """普通模式设置框架"""
    
    def __init__(self, parent, compressor: VideoCompressor, on_params_changed: Optional[Callable] = None):
        super().__init__(parent, text="普通模式设置", padding="5")
        self.compressor = compressor
        self.on_params_changed = on_params_changed
        
        self._setup_ui()
    
    def _setup_ui(self):
        ttk.Label(self, text="码率模式:").grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.bitrate_mode_var = tk.StringVar(value="CRF动态质量")
        bitrate_mode_frame = ttk.Frame(self)
        bitrate_mode_frame.grid(row=0, column=1, columnspan=3, sticky=tk.W, padx=5)
        
        ttk.Radiobutton(bitrate_mode_frame, text="CRF动态质量", variable=self.bitrate_mode_var, 
                       value="CRF动态质量", command=self._on_bitrate_mode_change).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(bitrate_mode_frame, text="CBR固定码率", variable=self.bitrate_mode_var,
                       value="CBR固定码率", command=self._on_bitrate_mode_change).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(bitrate_mode_frame, text="VBR可变码率", variable=self.bitrate_mode_var,
                       value="VBR可变码率", command=self._on_bitrate_mode_change).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(self, text="质量/码率:").grid(row=1, column=0, sticky=tk.W, padx=5)
        self.quality_var = tk.StringVar(value="28")
        self.quality_combo = ttk.Combobox(self, textvariable=self.quality_var,
                                          values=["18", "20", "23", "26", "28", "30", "32", "35"], 
                                          width=10)
        self.quality_combo.grid(row=1, column=1, padx=5, pady=5, sticky=tk.W)
        self.quality_hint = ttk.Label(self, text="(18最好-35最差)")
        self.quality_hint.grid(row=1, column=2, sticky=tk.W)
        
        ttk.Label(self, text="编码预设:").grid(row=2, column=0, sticky=tk.W, padx=5)
        self.preset_var = tk.StringVar(value="medium")
        preset_frame = ttk.Frame(self)
        preset_frame.grid(row=2, column=1, columnspan=3, sticky=tk.W, padx=5)
        
        ttk.Radiobutton(preset_frame, text="快速", variable=self.preset_var, 
                       value="fast", command=self._on_preset_change).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(preset_frame, text="平衡", variable=self.preset_var,
                       value="medium", command=self._on_preset_change).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(preset_frame, text="慢速", variable=self.preset_var,
                       value="slow", command=self._on_preset_change).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(self, text="分辨率:").grid(row=3, column=0, sticky=tk.W, padx=5)
        self.resolution_var = tk.StringVar(value="original")
        res_frame = ttk.Frame(self)
        res_frame.grid(row=3, column=1, columnspan=3, sticky=tk.W, padx=5)
        
        ttk.Radiobutton(res_frame, text="原始", variable=self.resolution_var, 
                       value="original", command=self._on_resolution_change).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(res_frame, text="1080p", variable=self.resolution_var,
                       value="1080p", command=self._on_resolution_change).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(res_frame, text="720p", variable=self.resolution_var,
                       value="720p", command=self._on_resolution_change).pack(side=tk.LEFT, padx=10)
        
        ttk.Label(self, text="硬件加速:").grid(row=4, column=0, sticky=tk.W, padx=5)
        self.hw_accel_var = tk.StringVar()
        self.hw_combo = ttk.Combobox(self, textvariable=self.hw_accel_var,
                                     state="readonly", width=15)
        self._update_hw_options()
        self.hw_combo.grid(row=4, column=1, padx=5, pady=5)
        
        self.desc_label = ttk.Label(self, text="", foreground="gray")
        self.desc_label.grid(row=5, column=0, columnspan=4, sticky=tk.W, padx=5)
        
        self._update_quality_options()
    
    def _update_hw_options(self):
        accelerators = self.compressor.hw_accelerator.get_available_accelerators()
        self.hw_combo['values'] = list(accelerators.values())
        default_display = accelerators.get("software", "软件编码 (CPU)")
        self.hw_accel_var.set(default_display)
    
    def _on_bitrate_mode_change(self, event=None):
        self._update_quality_options()
        if self.on_params_changed:
            self.on_params_changed()
    
    def _update_quality_options(self):
        """更新质量/码率选项"""
        mode = self.bitrate_mode_var.get()
        if mode == "CRF动态质量":
            self.quality_combo['values'] = ["18", "20", "23", "26", "28", "30", "32", "35"]
            self.quality_var.set("28")
            self.quality_hint.config(text="(18最好-35最差)")
        else:
            self.quality_combo['values'] = BITRATE_OPTIONS
            self.quality_var.set("6M")
            self.quality_hint.config(text="")
    
    def _on_preset_change(self, event=None):
        if self.on_params_changed:
            self.on_params_changed()
    
    def _on_resolution_change(self, event=None):
        if self.on_params_changed:
            self.on_params_changed()
    
    def get_params(self) -> Dict:
        bitrate_mode_str = self.bitrate_mode_var.get()
        
        params = {
            "accelerator": self._get_accelerator_key(self.hw_accel_var.get()),
            "codec": "h264",
            "preset": self.preset_var.get(),
            "resolution": self.resolution_var.get(),
            "copy_metadata": True
        }
        
        if bitrate_mode_str == "CRF动态质量":
            params["crf"] = int(self.quality_var.get())
            params["bitrate_mode"] = "crf"
        elif bitrate_mode_str == "CBR固定码率":
            params["bitrate"] = self.quality_var.get()
            params["bitrate_mode"] = "cbr"
        else:
            params["bitrate"] = self.quality_var.get()
            params["bitrate_mode"] = "vbr"
        
        return params
    
    def _get_accelerator_key(self, display_name: str) -> str:
        accelerators = self.compressor.hw_accelerator.get_available_accelerators()
        for key, value in accelerators.items():
            if value == display_name:
                return key
        return "software"
