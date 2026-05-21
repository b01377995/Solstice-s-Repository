import tkinter as tk
from tkinter import filedialog, messagebox
from moviepy import VideoFileClip
import os
import subprocess
import re
from datetime import datetime


def format_time(seconds):
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:05.2f}"


def parse_time(time_str):
    parts = time_str.strip().split(':')
    if len(parts) == 3:
        return int(parts[0]) * 3600 + int(parts[1]) * 60 + float(parts[2])
    elif len(parts) == 2:
        return int(parts[0]) * 60 + float(parts[1])
    else:
        return float(parts[0])


def get_video_bitrate(video_path):
    """Probe video bitrate in bps using ffmpeg."""
    try:
        import imageio_ffmpeg
        exe = imageio_ffmpeg.get_ffmpeg_exe()
        result = subprocess.run(
            [exe, '-i', video_path],
            capture_output=True, text=True, stderr=subprocess.PIPE,
            timeout=30
        )
        stderr = result.stderr
        # Prefer video stream bitrate
        for line in stderr.split('\n'):
            if 'Video:' in line:
                m = re.search(r'(\d+)\s*kb/s', line)
                if m:
                    return int(m.group(1)) * 1000
        # Fallback to overall container bitrate
        m = re.search(r'bitrate:\s*(\d+)\s*kb/s', stderr)
        if m:
            return int(m.group(1)) * 1000
    except Exception:
        pass
    return None


class VideoCutter:
    def __init__(self, root):
        self.root = root
        self.root.title("视频剪辑工具")
        self.root.geometry("520x440")
        self.root.resizable(False, False)

        self.video_path = tk.StringVar()
        self.start_time = tk.StringVar()
        self.end_time = tk.StringVar()
        self.status = tk.StringVar(value="就绪")
        self.duration = tk.DoubleVar(value=0)

        self._create_widgets()

    def _create_widgets(self):
        # File selection
        tk.Label(self.root, text="选择视频文件:", anchor="w").pack(fill="x", padx=12, pady=(12, 0))
        frame = tk.Frame(self.root)
        frame.pack(fill="x", padx=12, pady=4)
        tk.Entry(frame, textvariable=self.video_path, state="readonly", width=50).pack(side="left", fill="x", expand=True)
        tk.Button(frame, text="浏览", command=self.select_video, width=8).pack(side="right", padx=(6, 0))

        # Info
        self.info_text = tk.StringVar(value="未选择视频")
        tk.Label(self.root, textvariable=self.info_text, fg="gray", anchor="w", justify="left").pack(fill="x", padx=12, pady=(0, 10))

        # Time inputs
        tk.Label(self.root, text="开始时间 (格式: HH:MM:SS 或输入秒数):", anchor="w").pack(fill="x", padx=12)
        tk.Entry(self.root, textvariable=self.start_time).pack(fill="x", padx=12, pady=4)

        tk.Label(self.root, text="结束时间 (格式: HH:MM:SS 或输入秒数):", anchor="w").pack(fill="x", padx=12)
        tk.Entry(self.root, textvariable=self.end_time).pack(fill="x", padx=12, pady=4)

        # Cut button
        tk.Button(
            self.root, text="开始剪辑", command=self.cut_video,
            bg="#4CAF50", fg="white", font=("", 11, "bold"), height=1
        ).pack(fill="x", padx=12, pady=(18, 0))

        # Status bar
        tk.Label(self.root, textvariable=self.status, anchor="w", relief="sunken").pack(side="bottom", fill="x", padx=0, pady=0)

    def select_video(self):
        path = filedialog.askopenfilename(
            title="选择视频文件",
            filetypes=[("视频文件", "*.mp4 *.avi *.mov *.mkv *.webm *.flv"), ("所有文件", "*.*")]
        )
        if not path:
            return

        self.video_path.set(path)
        self.root.update()

        try:
            clip = VideoFileClip(path)
            self.duration.set(clip.duration)
            dur_str = format_time(clip.duration)
            basename = os.path.basename(path)

            # Gather original parameters
            w, h = clip.size
            fps = clip.fps
            bitrate = get_video_bitrate(path)

            info_lines = [f"文件名: {basename}", f"时长: {dur_str}"]
            info_lines.append(f"分辨率: {w} x {h}")
            info_lines.append(f"帧率: {fps:.2f} fps")
            if bitrate:
                info_lines.append(f"码率: {bitrate // 1000} kb/s")
            self.info_text.set("\n".join(info_lines))

            self.start_time.set("00:00:00")
            self.end_time.set(format_time(clip.duration))
            clip.close()
        except Exception as e:
            messagebox.showerror("错误", f"无法读取视频:\n{e}")

    def cut_video(self):
        video = self.video_path.get()
        start_str = self.start_time.get().strip()
        end_str = self.end_time.get().strip()

        if not video:
            messagebox.showwarning("提示", "请先选择视频文件")
            return
        if not start_str or not end_str:
            messagebox.showwarning("提示", "请输入开始时间和结束时间")
            return

        try:
            start = parse_time(start_str)
            end = parse_time(end_str)
        except (ValueError, IndexError):
            messagebox.showerror("错误", "时间格式无效\n支持格式: HH:MM:SS 或直接输入秒数 (如 12.5)")
            return

        duration = self.duration.get()
        if start < 0 or end > duration or start >= end:
            messagebox.showerror("错误", f"时间范围无效\n视频总时长: {format_time(duration)}\n需满足 0 ≤ 开始 < 结束 ≤ {format_time(duration)}")
            return

        self.status.set("正在剪辑中...")
        self.root.update()

        try:
            clip = VideoFileClip(video)
            cut = clip.subclipped(start, end)

            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            ext = os.path.splitext(video)[1]
            output = os.path.join(os.path.dirname(video), f"{timestamp}_cut{ext}")

            # Preserve original parameters during export
            write_kwargs = {
                "codec": "libx264",
                "audio_codec": "aac",
                "logger": None,
                "fps": clip.fps,
            }

            bitrate = get_video_bitrate(video)
            if bitrate:
                write_kwargs["bitrate"] = f"{bitrate // 1000}k"

            cut.write_videofile(output, **write_kwargs)

            clip.close()
            cut.close()

            self.status.set(f"完成! 已保存: {output}")
            messagebox.showinfo("剪辑完成", f"已保存至:\n{output}")

        except Exception as e:
            self.status.set("剪辑失败")
            messagebox.showerror("剪辑失败", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = VideoCutter(root)
    root.mainloop()
