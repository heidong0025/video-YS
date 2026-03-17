# 视频压缩工具

基于 FFmpeg 的视频压缩工具，支持硬件加速和批量处理。

## 功能特点

- ✅ 普通模式/高级模式切换
- ✅ 支持 CRF/CBR/VBR 码率模式
- ✅ NVIDIA/AMD/Intel 硬件加速
- ✅ 批量处理视频文件
- ✅ 拖拽文件/文件夹支持
- ✅ 保留文件元数据和创建时间
- ✅ 自动下载 FFmpeg

## 版本历史

### v1.1 (2026-03-14)

**新增功能**
- 添加拖拽文件/文件夹支持
- 码率选项扩展到 2M-30M
- 添加分辨率选择（原始/1080p/720p）

**界面优化**
- 优化普通模式UI布局
- 码率模式切换时自动更新选项
- 硬件加速默认选择 CPU 编码

**Bug修复**
- 修复码率输入框初始状态不正确的问题
- 修复硬件加速下拉框初始值显示错误
- 修复滚轮滚动时整个页面跟着滚动的问题

**代码优化**
- 项目重构为模块化结构
- 删除未使用的代码和文件

---

### v1.0 (初始版本)

**基础功能**
- 基于 FFmpeg 的视频压缩
- 普通模式和高级模式
- CRF/CBR/VBR 码率控制
- 硬件加速支持 (NVIDIA/AMD/Intel)
- 批量处理
- 保留文件时间戳

## 项目结构

```
video-YS/
├── main.py              # 主入口文件
├── requirements.txt     # 依赖文件
├── README.md           # 说明文档
│
├── config/             # 配置模块
│   ├── __init__.py
│   └── presets.py      # 常量配置
│
├── core/               # 核心模块
│   ├── __init__.py
│   ├── ffmpeg_manager.py      # FFmpeg管理
│   ├── hardware_accelerator.py # 硬件加速检测
│   └── compressor.py          # 压缩核心逻辑
│
├── gui/                # GUI模块
│   ├── __init__.py
│   ├── file_selection.py  # 文件选择
│   ├── simple_mode.py     # 普通模式
│   ├── advanced_mode.py   # 高级模式
│   └── progress.py        # 进度显示
│
└── dist/               # 打包输出
    └── 视频压缩工具_v1.1.exe
```

## 使用方法

### GUI模式
直接双击运行 `视频压缩工具_v1.1.exe`

### CLI模式
```bash
python main.py input.mp4 -o output -c h264 --crf 28 -p medium -r 1080p
```

**CLI参数**
| 参数 | 说明 | 默认值 |
|------|------|--------|
| input | 输入文件或目录 | 必填 |
| -o, --output | 输出目录 | output |
| -c, --codec | 编码器 (h264/hevc) | h264 |
| --crf | CRF值 (0-51) | 28 |
| -p, --preset | 预设 (fast/medium/slow) | medium |
| -r, --resolution | 分辨率 (original/1080p/720p) | original |

## 支持的视频格式

```
.mp4, .avi, .mkv, .mov, .wmv, .flv, .webm, .m4v
```

## 码率选项

| 范围 | 选项 | 用途 |
|------|------|------|
| 低码率 | 2M, 3M, 4M | 网络分享 |
| 中等码率 | 5M-10M | 普通视频 |
| 高码率 | 12M-20M | 高清视频 |
| 超高码率 | 25M, 30M | 4K视频 |

## 依赖

```
pillow>=9.0.0
pywin32>=305
imageio-ffmpeg>=0.4.9
tkinterdnd2>=0.3.0
```

## 开发

```bash
# 安装依赖
pip install -r requirements.txt

# 运行
python main.py

# 打包
pyinstaller --onefile --windowed --name "视频压缩工具_v1.1" --hidden-import=tkinterdnd2 main.py
```

## 许可证

MIT License
