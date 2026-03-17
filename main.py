#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
视频压缩工具 - 基于FFmpeg
模块化版本
"""

import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys
import threading
import subprocess
import platform

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

from core import FFMPEG_MANAGER, VideoCompressor
from gui.file_selection import FileSelectionFrame
from gui.simple_mode import SimpleModeFrame
from gui.advanced_mode import AdvancedModeFrame
from gui.progress import ProgressFrame


class VideoCompressorGUI:
    """视频压缩工具主界面"""
    
    def __init__(self):
        if HAS_DND:
            self.root = TkinterDnD.Tk()
        else:
            self.root = tk.Tk()
        
        self.root.title("视频压缩工具 - FFmpeg")
        self.root.geometry("900x850")
        self.root.minsize(850, 750)
        
        self.compressor = VideoCompressor()
        self.is_compressing = False
        
        self._setup_ui()
        self._setup_menu()
        self._setup_dnd()
    
    def _setup_ui(self):
        self.main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=self.main_canvas.yview)
        scrollable_frame = ttk.Frame(self.main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
        )
        
        self.main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        self.main_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        self.root.bind_all("<MouseWheel>", self._on_mousewheel, add="+")
        
        main_frame = ttk.Frame(scrollable_frame, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.file_frame = FileSelectionFrame(main_frame)
        self.file_frame.pack(fill=tk.X, pady=5)
        
        self._setup_mode_selection(main_frame)
        
        self.simple_frame = SimpleModeFrame(main_frame, self.compressor)
        self.simple_frame.pack(fill=tk.X, pady=5)
        
        self.advanced_frame = AdvancedModeFrame(main_frame, self.compressor)
        
        self._setup_common_options(main_frame)
        
        self.progress_frame = ProgressFrame(main_frame)
        self.progress_frame.pack(fill=tk.X, pady=5)
        
        self._setup_buttons(main_frame)
        
        self._update_mode_ui()
    
    def _setup_mode_selection(self, parent):
        frame = ttk.LabelFrame(parent, text="模式选择", padding="5")
        frame.pack(fill=tk.X, pady=5)
        
        self.mode_var = tk.StringVar(value="simple")
        ttk.Radiobutton(frame, text="普通模式 (推荐新手使用)", variable=self.mode_var, 
                       value="simple", command=self._update_mode_ui).pack(anchor=tk.W)
        ttk.Radiobutton(frame, text="高级模式 (自定义参数)", variable=self.mode_var,
                       value="advanced", command=self._update_mode_ui).pack(anchor=tk.W)
    
    def _setup_common_options(self, parent):
        frame = ttk.LabelFrame(parent, text="通用选项", padding="5")
        frame.pack(fill=tk.X, pady=5)
        
        self.preserve_time_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frame, text="保留文件创建时间", variable=self.preserve_time_var).pack(anchor=tk.W)
    
    def _setup_buttons(self, parent):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=10)
        
        self.compress_btn = ttk.Button(frame, text="开始压缩", command=self._start_compress)
        self.compress_btn.pack(side=tk.LEFT, padx=5)
        
        self.cancel_btn = ttk.Button(frame, text="取消", command=self._cancel_compress, state=tk.DISABLED)
        self.cancel_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(frame, text="查看FFmpeg信息", command=self._show_ffmpeg_info).pack(side=tk.RIGHT, padx=5)
    
    def _setup_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="添加文件", command=self.file_frame._select_files)
        file_menu.add_command(label="添加文件夹", command=self.file_frame._select_folder)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="关于", command=self._show_about)
        help_menu.add_command(label="FFmpeg信息", command=self._show_ffmpeg_info)
    
    def _setup_dnd(self):
        """设置拖拽支持"""
        if not HAS_DND:
            return
        
        self.file_frame.file_listbox.drop_target_register(DND_FILES)
        self.file_frame.file_listbox.dnd_bind('<<Drop>>', self._on_drop)
    
    def _on_drop(self, event):
        """处理拖拽文件"""
        from pathlib import Path
        from config import VIDEO_EXTENSIONS
        
        files = event.data
        if isinstance(files, str):
            files = [f.strip('{}') for f in files.split()]
        
        added = 0
        for f in files:
            path = Path(f)
            if path.is_file() and path.suffix.lower() in VIDEO_EXTENSIONS:
                self.file_frame.input_files.append(str(path))
                added += 1
            elif path.is_dir():
                for root, _, filenames in os.walk(path):
                    for filename in filenames:
                        if Path(filename).suffix.lower() in VIDEO_EXTENSIONS:
                            self.file_frame.input_files.append(os.path.join(root, filename))
                            added += 1
        
        if added > 0:
            self.file_frame._update_list()
    
    def _update_mode_ui(self):
        if self.mode_var.get() == "simple":
            self.advanced_frame.pack_forget()
            self.simple_frame.pack(fill=tk.X, pady=5, before=self.progress_frame)
        else:
            self.simple_frame.pack_forget()
            self.advanced_frame.pack(fill=tk.X, pady=5, before=self.progress_frame)
    
    def _on_mousewheel(self, event):
        x = event.x_root
        y = event.y_root
        target = self.root.winfo_containing(x, y)
        
        if target:
            parent = target
            while parent:
                if isinstance(parent, (tk.Listbox, tk.Text)):
                    return
                try:
                    parent = parent.master
                except:
                    break
        
        self.main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        return "break"
    
    def _start_compress(self):
        if not self.file_frame.get_files():
            messagebox.showwarning("警告", "请先选择要压缩的视频文件")
            return
        
        if not self.file_frame.get_output_dir():
            messagebox.showwarning("警告", "请先选择输出目录")
            return
        
        if self.is_compressing:
            return
        
        self.is_compressing = True
        self.compress_btn.config(state=tk.DISABLED)
        self.cancel_btn.config(state=tk.NORMAL)
        self.progress_frame.reset()
        
        thread = threading.Thread(target=self._compress_thread, daemon=True)
        thread.start()
    
    def _cancel_compress(self):
        self.is_compressing = False
        self.progress_frame.set_status("已取消")
        self.progress_frame.log("用户取消了压缩操作")
    
    def _compress_thread(self):
        params = self._get_current_params()
        params["preserve_time"] = self.preserve_time_var.get()
        
        input_files = self.file_frame.get_files()
        base_folder = self.file_frame.get_base_folder()
        output_dir = self.file_frame.get_output_dir()
        total_files = len(input_files)
        
        stats = {"success": 0, "fail": 0, "original": 0.0, "compressed": 0.0}
        
        for idx, input_file in enumerate(input_files):
            if not self.is_compressing:
                self._log("压缩已取消")
                break
            
            filename = os.path.basename(input_file)
            self._set_status(f"正在处理 ({idx+1}/{total_files}): {filename}")
            self._log(f"开始压缩: {filename}")
            
            output_path = self._get_output_path(input_file, base_folder, output_dir)
            
            success, message = self.compressor.compress(
                input_file, output_path, params, self._progress_callback
            )
            
            if not self.is_compressing:
                break
            
            if success:
                self._handle_success(filename, input_file, output_path, stats)
            else:
                stats["fail"] += 1
                self._log(f"失败: {filename} - {message}")
        
        self._finish_compress(stats, self.is_compressing)
    
    def _get_current_params(self):
        if self.mode_var.get() == "simple":
            return self.simple_frame.get_params()
        return self.advanced_frame.get_params()
    
    def _get_output_path(self, input_file, base_folder, output_dir):
        filename = os.path.basename(input_file)
        if base_folder:
            relative_path = os.path.relpath(input_file, base_folder)
            relative_dir = os.path.dirname(relative_path)
            output_subdir = os.path.join(output_dir, relative_dir)
            os.makedirs(output_subdir, exist_ok=True)
            return os.path.join(output_subdir, f"compressed_{filename}")
        return os.path.join(output_dir, f"compressed_{filename}")
    
    def _progress_callback(self, progress):
        self.root.after(0, self.progress_frame.set_progress, progress)
    
    def _handle_success(self, filename, input_file, output_path, stats):
        original_size = os.path.getsize(input_file) / (1024 * 1024)
        compressed_size = os.path.getsize(output_path) / (1024 * 1024)
        ratio = (1 - compressed_size / original_size) * 100
        
        stats["success"] += 1
        stats["original"] += original_size
        stats["compressed"] += compressed_size
        
        self._log(f"完成: {filename}")
        self._log(f"  原始大小: {original_size:.2f}MB")
        self._log(f"  压缩后: {compressed_size:.2f}MB")
        self._log(f"  压缩率: {ratio:.1f}%")
    
    def _finish_compress(self, stats, completed):
        self.root.after(0, self.compress_btn.config, {"state": tk.NORMAL})
        self.root.after(0, self.cancel_btn.config, {"state": tk.DISABLED})
        
        if completed:
            self._set_status("压缩完成")
            self._log("=" * 50)
            self._log(f"处理完成: 成功 {stats['success']} 个, 失败 {stats['fail']} 个")
            if stats["original"] > 0:
                total_ratio = (1 - stats["compressed"] / stats["original"]) * 100
                self._log(f"总原始大小: {stats['original']:.1f}MB")
                self._log(f"总压缩后: {stats['compressed']:.1f}MB")
                self._log(f"总压缩率: {total_ratio:.1f}%")
                self._log(f"节省空间: {stats['original'] - stats['compressed']:.1f}MB")
            self._log("=" * 50)
        
        self.is_compressing = False
    
    def _log(self, message):
        self.root.after(0, self.progress_frame.log, message)
    
    def _set_status(self, text):
        self.root.after(0, self.progress_frame.set_status, text)
    
    def _show_ffmpeg_info(self):
        try:
            ffmpeg_path = FFMPEG_MANAGER.get_ffmpeg()
            result = subprocess.run(
                [ffmpeg_path, "-version"],
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if platform.system() == "Windows" else 0
            )
            version_info = result.stdout.split('\n')[0]
            
            accelerators = self.compressor.hw_accelerator.get_available_accelerators()
            acc_text = "\n".join([f"  - {v}" for v in accelerators.values()])
            
            messagebox.showinfo("FFmpeg信息", 
                              f"FFmpeg版本:\n{version_info}\n\n"
                              f"FFmpeg路径: {ffmpeg_path}\n\n"
                              f"可用硬件加速:\n{acc_text}")
        except FileNotFoundError:
            messagebox.showerror("错误", "未找到FFmpeg，程序将自动下载")
        except Exception as e:
            messagebox.showerror("错误", f"获取FFmpeg信息失败: {e}")
    
    def _show_about(self):
        messagebox.showinfo("关于", 
                          "视频压缩工具 v2.0\n\n"
                          "基于FFmpeg的视频压缩工具\n"
                          "支持硬件加速、批量处理\n\n"
                          "功能特点:\n"
                          "- 普通模式: 简单易用\n"
                          "- 高级模式: 完全自定义\n"
                          "- 支持NVIDIA/AMD/Intel硬件加速\n"
                          "- 保留元数据和文件时间")
    
    def run(self):
        self.root.mainloop()


def main():
    if len(sys.argv) > 1:
        _cli_mode()
    else:
        app = VideoCompressorGUI()
        app.run()


def _cli_mode():
    import argparse
    from pathlib import Path
    from config import VIDEO_EXTENSIONS
    
    parser = argparse.ArgumentParser(description="视频压缩工具")
    parser.add_argument("input", help="输入视频文件或目录")
    parser.add_argument("-o", "--output", help="输出目录", default="output")
    parser.add_argument("-c", "--codec", choices=["h264", "hevc"], default="h264", help="编码器")
    parser.add_argument("--crf", type=int, default=28, help="CRF值 (0-51)")
    parser.add_argument("-p", "--preset", choices=["fast", "medium", "slow"], default="medium", help="编码预设")
    parser.add_argument("-r", "--resolution", choices=["original", "1080p", "720p"], default="original", help="分辨率")
    
    args = parser.parse_args()
    
    compressor = VideoCompressor()
    
    params = {
        "accelerator": "software",
        "codec": args.codec,
        "crf": args.crf,
        "preset": args.preset,
        "resolution": args.resolution,
        "copy_metadata": True
    }
    
    os.makedirs(args.output, exist_ok=True)
    
    if os.path.isfile(args.input):
        files = [args.input]
    else:
        files = [os.path.join(args.input, f) for f in os.listdir(args.input)
                if Path(f).suffix.lower() in VIDEO_EXTENSIONS]
    
    for input_file in files:
        print(f"压缩: {input_file}")
        output_file = os.path.join(args.output, f"compressed_{os.path.basename(input_file)}")
        success, message = compressor.compress(input_file, output_file, params)
        print(f"结果: {message}")


if __name__ == "__main__":
    main()
