import tkinter as tk
from tkinter import ttk


class ProgressFrame(ttk.LabelFrame):
    """进度显示框架"""
    
    def __init__(self, parent):
        super().__init__(parent, text="进度", padding="5")
        self._setup_ui()
    
    def _setup_ui(self):
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        self.status_label = ttk.Label(self, text="就绪")
        self.status_label.pack(anchor=tk.W)
        
        log_frame = ttk.Frame(self)
        log_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        log_scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.log_text = tk.Text(log_frame, height=8, state=tk.DISABLED, 
                                yscrollcommand=log_scrollbar.set, wrap=tk.WORD)
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.config(command=self.log_text.yview)
        
        self.log_text.bind("<MouseWheel>", self._on_scroll)
    
    def _on_scroll(self, event):
        self.log_text.yview_scroll(int(-1*(event.delta/120)), "units")
        return "break"
    
    def set_progress(self, value):
        self.progress_var.set(min(100, max(0, value)))
    
    def set_status(self, text):
        self.status_label.config(text=text)
    
    def log(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
    
    def reset(self):
        self.progress_var.set(0)
        self.status_label.config(text="就绪")
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
