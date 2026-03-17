import tkinter as tk
from tkinter import ttk, filedialog
import os
from pathlib import Path
from typing import List, Optional

from config import VIDEO_EXTENSIONS


class FileSelectionFrame(ttk.LabelFrame):
    """文件选择框架"""
    
    def __init__(self, parent):
        super().__init__(parent, text="文件选择", padding="5")
        self.input_files: List[str] = []
        self.base_folder: Optional[str] = None
        self.output_dir: str = ""
        
        self._setup_ui()
    
    def _setup_ui(self):
        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="选择文件", command=self._select_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="选择文件夹", command=self._select_folder).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="选择输出目录", command=self._select_output_dir).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="删除选中", command=self._remove_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="清空列表", command=self._clear_files).pack(side=tk.LEFT, padx=5)
        
        list_frame = ttk.Frame(self)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        list_scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        list_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.file_listbox = tk.Listbox(list_frame, height=4, selectmode=tk.EXTENDED,
                                        yscrollcommand=list_scrollbar.set)
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        list_scrollbar.config(command=self.file_listbox.yview)
        
        self.file_listbox.bind("<MouseWheel>", self._on_scroll)
        
        self.info_label = ttk.Label(self, text="已选择 0 个文件")
        self.info_label.pack(anchor=tk.W)
        
        self.output_label = ttk.Label(self, text="输出目录: 未选择")
        self.output_label.pack(anchor=tk.W)
    
    def _on_scroll(self, event):
        self.file_listbox.yview_scroll(int(-1*(event.delta/120)), "units")
        return "break"
    
    def _select_files(self):
        files = filedialog.askopenfilenames(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.avi *.mkv *.mov *.wmv *.flv *.webm *.m4v"),
                      ("所有文件", "*.*")]
        )
        if files:
            self.input_files.extend(files)
            self._update_list()
    
    def _select_folder(self):
        folder = filedialog.askdirectory(title="选择包含视频的文件夹")
        if folder:
            self.input_files = []
            self.base_folder = folder
            for root, _, files in os.walk(folder):
                for f in files:
                    if Path(f).suffix.lower() in VIDEO_EXTENSIONS:
                        self.input_files.append(os.path.join(root, f))
            self._update_list()
    
    def _select_output_dir(self):
        folder = filedialog.askdirectory(title="选择输出目录")
        if folder:
            self.output_dir = folder
            self.output_label.config(text=f"输出目录: {folder}")
    
    def _remove_selected(self):
        indices = sorted(self.file_listbox.curselection(), reverse=True)
        for idx in indices:
            if idx < len(self.input_files):
                self.input_files.pop(idx)
        self._update_list()
    
    def _clear_files(self):
        self.input_files = []
        self.base_folder = None
        self._update_list()
    
    def _update_list(self):
        self.file_listbox.delete(0, tk.END)
        total_size = 0
        
        for f in self.input_files:
            self.file_listbox.insert(tk.END, os.path.basename(f))
            try:
                total_size += os.path.getsize(f)
            except OSError:
                pass
        
        size_mb = total_size / (1024 * 1024)
        self.info_label.config(text=f"已选择 {len(self.input_files)} 个文件, 总大小: {size_mb:.1f}MB")
    
    def get_files(self) -> List[str]:
        return self.input_files
    
    def get_base_folder(self) -> Optional[str]:
        return self.base_folder
    
    def get_output_dir(self) -> str:
        return self.output_dir
