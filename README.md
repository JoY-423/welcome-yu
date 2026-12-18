<h1 align="center">Welcome Yu</h1>

<p align="center">
  Windows 版 ChatGPT 的手写开场动画<br>
  A hand-lettered intro for ChatGPT on Windows
</p>

<p align="center">
  <a href="https://github.com/JoY-423/welcome-yu/releases/download/v1.0.0/WelcomeYu-v1.0.0-win-x64.zip"><strong>下载便携版 · Download ZIP</strong></a>
  &nbsp; · &nbsp; Windows x64 &nbsp; · &nbsp;
  <a href="https://github.com/JoY-423/welcome-yu/releases/tag/v1.0.0">v1.0.0 / SHA-256</a>
</p>

<p align="center">
  <a href="media/Welcome%20Yu.mp4">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/title.png">
      <img src="docs/preview.gif" width="864" alt="彩色笔迹写出 Welcome Yu，随后勾勒出云朵和命令提示符。Colorful strokes spell Welcome Yu and trace a cloud around a terminal prompt.">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://raw.githubusercontent.com/JoY-423/welcome-yu/main/media/Welcome%20Yu.mp4"><strong>原片 · Full video</strong></a>
  &nbsp; · &nbsp; 1440 × 900 &nbsp; · &nbsp; 60 fps &nbsp; · &nbsp; 8.35 s &nbsp; · &nbsp; MP4
</p>

## 从笔尖到窗口 · From pen to window

写完「Yu」的最后一笔，光点折返，勾出一朵云。云里的 `>_` 亮起，轮廓向外展开。用启动器播放时，桌面应用会从云心逐渐显现。

After the last stroke of “Yu,” the tip loops back to draw a cloud. A `>_` prompt lights up inside it. As the outline expands, the Windows launcher reveals the app through the center of the cloud.

| 1.62 s · 落笔 / First strokes | 4.37 s · 题字 / Greeting |
| :---: | :---: |
| ![手写中的 Wel · Writing Wel](docs/strokes.png) | ![完整题字 · Welcome Yu](docs/title.png) |
| **7.10 s · 提示符 / Prompt** | **7.70 s · 推近 / Zoom** |
| ![云中的命令提示符 · Prompt inside the cloud](docs/prompt.png) | ![展开的云形轮廓 · Expanding cloud outlines](docs/zoom.png) |

以上画面均取自[原始 MP4](media/Welcome%20Yu.mp4)。视频是无声的，窗口显现效果由 WPF 在播放时实时绘制。<br>
The preview and stills come from the [original silent MP4](media/Welcome%20Yu.mp4). WPF adds the window reveal during playback.

## 使用启动器 · Run the launcher

只想看动画，直接打开上方原片即可。要在冷启动时播放，请先安装 Windows 版 ChatGPT。启动器面向 64 位 Windows，使用 .NET Framework 4.x 和 WPF。<br>
To watch the animation, open the video above. For playback on a cold start, install the ChatGPT desktop app on 64-bit Windows. The launcher uses .NET Framework 4.x and WPF.

下载 [Windows x64 便携包](https://github.com/JoY-423/welcome-yu/releases/download/v1.0.0/WelcomeYu-v1.0.0-win-x64.zip)，完整解压后双击 `WelcomeYu.exe`。请将 `Welcome Yu.mp4` 放在同一文件夹内。这个版本无需编译，也无需安装 Python。<br>
Download the [Windows x64 ZIP](https://github.com/JoY-423/welcome-yu/releases/download/v1.0.0/WelcomeYu-v1.0.0-win-x64.zip), extract the entire archive, then double-click `WelcomeYu.exe`. Keep `Welcome Yu.mp4` beside it. No compilation or Python installation is required.

启动器未签名，可在[发布页](https://github.com/JoY-423/welcome-yu/releases/tag/v1.0.0)核对 ZIP 的 SHA-256。原有快捷方式保持不变，日常使用可为 `WelcomeYu.exe` 创建桌面快捷方式。<br>
The launcher is unsigned. Check the ZIP's SHA-256 on the [release page](https://github.com/JoY-423/welcome-yu/releases/tag/v1.0.0). Existing shortcuts remain unchanged. You can create a desktop shortcut to `WelcomeYu.exe` for everyday use.

- **冷启动 · Cold start**<br>
  应用已完全退出时，启动器会打开应用，等窗口进入前台后播放一次。<br>
  If the app has fully quit, the launcher opens it and plays the intro once the window comes to the foreground.
- **后台唤醒 · Resume**<br>
  应用仍在后台运行时，启动器直接唤醒窗口。<br>
  If the app is running in the background, the launcher brings it forward without replaying the intro.
- **切换窗口 · Switch away**<br>
  播放中切换到其他窗口，动画随即关闭。<br>
  Switching to another window closes the overlay.

如果只看到了主窗口，请先确认应用已完全退出，再从 `WelcomeYu.exe` 启动。可用 `Get-StartApps` 核对本机应用 ID 与 [Launch.cs](launcher/Launch.cs) 中的 `AppId`。<br>
If the intro is skipped, fully quit the app and launch it through `WelcomeYu.exe`. Use `Get-StartApps` to compare your installed app ID with `AppId` in [Launch.cs](launcher/Launch.cs).

<details>
<summary>从源码编译启动器（可选） · Build the launcher from source (optional)</summary>

在 PowerShell 中运行以下命令。构建脚本会在 `build` 目录生成启动器并复制原片。<br>
Run these commands in PowerShell. The build script places the launcher and a copy of the original video in `build`.

```powershell
git clone https://github.com/JoY-423/welcome-yu.git
cd welcome-yu
powershell.exe -NoProfile -File .\launcher\build.ps1
```

</details>

## 重新渲染 · Render the animation

从仓库根目录运行以下命令。示例使用 Python 3.13，依赖中包含 FFmpeg。启动器可以直接使用仓库内的成片，无需安装 Python。<br>
Run these commands from the repository root. This example uses Python 3.13 and installs FFmpeg with the dependencies. The launcher can play the bundled video without Python.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe animation/render.py
```

默认生成 `build/rendered.mp4`，共 501 帧。再次渲染可用 `--output build/take-2.mp4` 指定新文件。默认编码器为 `libx264`，支持 Media Foundation 的 Windows 环境也可使用原片的 `--encoder h264_mf`。<br>
The default output is `build/rendered.mp4` with 501 frames. For another take, pass `--output build/take-2.mp4`. The default encoder is `libx264`. On Windows with Media Foundation support, use `--encoder h264_mf` to match the original encoder.

## 修改动画 · Customize the animation

- [**字形与笔压 · Lettering**](animation/render.py)<br>
  每个字母都由曲线绘制。在 `hand_lettering()` 里修改字形，在 `brush_widths()` 里调整笔压。<br>
  Each letter is drawn with curves. Edit the shapes in `hand_lettering()` and the stroke weight in `brush_widths()`.
- [**路径与节奏 · Timing**](animation/geometry.py)<br>
  `Stroke` 对三次贝塞尔曲线等距采样，`pen_timeline()` 分配书写和抬笔的时间。<br>
  `Stroke` samples cubic Bézier curves at even distances. `pen_timeline()` times each stroke and pen lift.
- [**窗口过渡 · Window reveal**](launcher/Launch.cs)<br>
  `IntroWindow` 跟随应用窗口，从第 7.08 秒开始展开圆形遮罩。<br>
  `IntroWindow` tracks the app window and opens a circular aperture at 7.08 seconds.

---

个人项目，与 OpenAI 无隶属关系。云形轮廓参考了 Codex 应用图标。<br>
An independent personal project, unaffiliated with OpenAI. The cloud outline is based on the Codex app icon.
