# 视频剪辑工具 (Video Cutter)

一个简单易用的桌面端单机视频剪辑工具，基于 Python 和 `moviepy` 开发。

## 功能

- 选择视频文件（支持 mp4、avi、mov、mkv、webm、flv 等常见格式）
- 自动读取视频信息（时长、分辨率、帧率、码率）
- 按时间区间剪辑（支持 `HH:MM:SS` 或直接输入秒数）
- 导出时保留原始视频参数（帧率、码率）

## 使用方法

### 方式一：直接运行 exe

从 [Releases](https://github.com/your-username/your-repo/releases) 下载最新版 `video_cutter.exe`，双击运行即可（无需安装 Python）。

### 方式二：从源码运行

```bash
# 1. 克隆仓库
git clone https://github.com/your-username/your-repo.git

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行程序
python video_cutter.py
```

## 打包为 exe

如需自行打包：

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icon.ico video_cutter.py
```

## 依赖

- Python >= 3.8
- moviepy
- imageio-ffmpeg（自动管理 ffmpeg 二进制）
- tkinter（Python 内置）
