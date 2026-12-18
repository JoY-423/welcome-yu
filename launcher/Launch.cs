using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Threading;

internal static class Launch
{
    private const string AppId = "OpenAI.Codex_2p2nqsd0c76g0!App";
    private const string Family = "OpenAI.Codex_2p2nqsd0c76g0";

    [STAThread]
    private static void Main()
    {
        using (var gate = new Mutex(false, @"Local\ChatGPT.WelcomeYu.Launch"))
        {
            try { if (!gate.WaitOne(0)) return; }
            catch (AbandonedMutexException) { }

            try
            {
                string video = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "Welcome Yu.mp4");
                bool hasVideo = File.Exists(video);
                bool running = IsChatGPTRunning();
                bool playIntro = hasVideo && !running;
                if (!Activate())
                {
                    MessageBox.Show("无法打开 ChatGPT。请从开始菜单检查桌面应用是否能启动。",
                                    "ChatGPT 开场", MessageBoxButton.OK, MessageBoxImage.Information);
                    return;
                }
                if (!playIntro) return;

                var ui = new Application { ShutdownMode = ShutdownMode.OnExplicitShutdown };
                var deadline = Stopwatch.StartNew();
                var finder = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(20) };
                finder.Tick += delegate
                {
                    IntPtr window = Native.GetForegroundWindow();
                    int pid;
                    Native.GetWindowThreadProcessId(window, out pid);
                    Native.Rect bounds;
                    if (Native.InFamily(pid, Family) && IntroWindow.TryBounds(window, out bounds))
                    {
                        finder.Stop();
                        var intro = new IntroWindow(window, bounds, video);
                        intro.Closed += delegate
                        {
                            ui.Shutdown();
                        };
                        intro.Show();
                    }
                    else if (deadline.Elapsed.TotalSeconds > 40)
                    {
                        finder.Stop();
                        ui.Shutdown();
                    }
                };
                finder.Start();
                ui.Run();
            }
            finally { gate.ReleaseMutex(); }
        }
    }

    internal static bool IsChatGPTRunning()
    {
        int session = Process.GetCurrentProcess().SessionId;
        // The packaged desktop executable can be running without a visible window.
        foreach (var process in Process.GetProcessesByName("ChatGPT"))
        {
            using (process)
            {
                try
                {
                    if (process.SessionId == session && Native.InFamily(process.Id, Family))
                        return true;
                }
                catch (InvalidOperationException) { }
                catch (System.ComponentModel.Win32Exception) { }
            }
        }

        return false;
    }

    internal static bool Activate()
    {
        // Use the same Explorer AppsFolder activation as the standard Codex shortcut.
        try
        {
            string explorer = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Windows), "explorer.exe");
            using (Process.Start(new ProcessStartInfo(explorer, "shell:AppsFolder\\" + AppId)
                { UseShellExecute = true })) { }
            return true;
        }
        catch (System.ComponentModel.Win32Exception) { return false; }
    }
}

internal sealed class IntroWindow : Window
{
    private readonly IntPtr target;
    private readonly System.Windows.Controls.Grid canvas;
    private readonly System.Windows.Controls.MediaElement video;
    private readonly DispatcherTimer monitor;
    private readonly Stopwatch timer = new Stopwatch();
    private Native.Rect bounds;
    private IntPtr handle;

    internal IntroWindow(IntPtr target, Native.Rect bounds, string path, Action<string> report = null)
    {
        this.target = target;
        this.bounds = bounds;
        WindowStyle = WindowStyle.None;
        ResizeMode = ResizeMode.NoResize;
        AllowsTransparency = true;
        Background = Brushes.Transparent;
        ShowInTaskbar = false;
        ShowActivated = false;
        IsHitTestVisible = false;
        WindowStartupLocation = WindowStartupLocation.Manual;
        Width = 1;
        Height = 1;

        video = new System.Windows.Controls.MediaElement
        {
            Source = new Uri(path),
            LoadedBehavior = System.Windows.Controls.MediaState.Manual,
            UnloadedBehavior = System.Windows.Controls.MediaState.Close,
            ScrubbingEnabled = false,
            Stretch = Stretch.Uniform,
            IsMuted = true
        };
        canvas = new System.Windows.Controls.Grid
        {
            Background = new SolidColorBrush(Color.FromRgb(20, 20, 25)),
            Children = { video }
        };
        Content = canvas;
        video.MediaOpened += delegate { if (report != null) report("intro-playing"); };
        video.MediaEnded += delegate
        {
            if (report != null) report("intro-completed");
            Close();
        };
        video.MediaFailed += delegate
        {
            if (report != null) report("intro-media-error");
            Close();
        };
        monitor = new DispatcherTimer(DispatcherPriority.Render)
            { Interval = TimeSpan.FromMilliseconds(16) };
        monitor.Tick += Update;

        SourceInitialized += delegate
        {
            handle = new WindowInteropHelper(this).Handle;
            int style = Native.GetWindowLong(handle, -20);
            Native.SetWindowLong(handle, -20, style | 0x08000000 | 0x00000020);
            Move(bounds);
        };
        Loaded += delegate
        {
            Move(bounds);
            video.Play();
            timer.Start();
            monitor.Start();
        };
        Closed += delegate
        {
            monitor.Stop();
            video.Close();
        };
    }

    internal static bool TryBounds(IntPtr window, out Native.Rect result)
    {
        result = default(Native.Rect);
        if (window == IntPtr.Zero || !Native.IsWindowVisible(window) ||
            Native.IsIconic(window) || Native.IsSystemDialog(window))
            return false;
        if (Native.DwmGetWindowAttribute(window, 9, out result, Marshal.SizeOf(typeof(Native.Rect))) != 0 &&
            !Native.GetWindowRect(window, out result))
            return false;
        return result.Width >= 320 && result.Height >= 200;
    }

    private void Move(Native.Rect next)
    {
        bounds = next;
        Native.SetWindowPos(handle, new IntPtr(-1), next.Left, next.Top, next.Width, next.Height, 0x0010);
    }

    private void Update(object sender, EventArgs e)
    {
        Native.Rect next;
        if (Native.GetForegroundWindow() != target || !TryBounds(target, out next) ||
            timer.Elapsed.TotalSeconds > 12)
        {
            Close();
            return;
        }
        if (!bounds.Equals(next)) Move(next);

        double w = canvas.ActualWidth;
        double h = canvas.ActualHeight;
        if (w < 2 || h < 2) return;
        var border = new RectangleGeometry(new Rect(0, 0, w, h),
            Native.IsZoomed(target) ? 0 : 7, Native.IsZoomed(target) ? 0 : 7);
        double position = video.Position.TotalSeconds;
        if (position < 7.08)
        {
            canvas.Clip = border;
            return;
        }
        double p = Math.Min(1, (position - 7.08) / 1.22);
        double scale = Math.Min(w / 1440, h / 900);
        double x = w / 2 + (1008 - 720) * scale;
        double y = h / 2 + (449 - 450) * scale;
        double dx = Math.Max(x, w - x);
        double dy = Math.Max(y, h - y);
        double size = Math.Sqrt(dx * dx + dy * dy) + 1;
        double radius = size * (Math.Exp(3.6 * p) - 1) / (Math.Exp(3.6) - 1);
        canvas.Clip = new CombinedGeometry(GeometryCombineMode.Exclude, border,
            new EllipseGeometry(new Point(x, y), radius, radius));
    }
}

internal static class Native
{
    [DllImport("user32.dll")] internal static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] internal static extern uint GetWindowThreadProcessId(IntPtr h, out int pid);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    private static extern int GetClassName(IntPtr h, StringBuilder name, int capacity);
    [DllImport("user32.dll")] internal static extern bool IsIconic(IntPtr h);
    [DllImport("user32.dll")] internal static extern bool IsZoomed(IntPtr h);
    [DllImport("user32.dll")] internal static extern bool IsWindowVisible(IntPtr h);
    [DllImport("user32.dll")] internal static extern bool GetWindowRect(IntPtr h, out Rect r);
    [DllImport("dwmapi.dll")] internal static extern int DwmGetWindowAttribute(
        IntPtr h, int attribute, out Rect r, int size);
    [DllImport("user32.dll")] internal static extern bool SetWindowPos(
        IntPtr h, IntPtr after, int x, int y, int w, int height, uint flags);
    [DllImport("user32.dll", EntryPoint = "GetWindowLongW")] internal static extern int GetWindowLong(IntPtr h, int index);
    [DllImport("user32.dll", EntryPoint = "SetWindowLongW")] internal static extern int SetWindowLong(IntPtr h, int index, int value);
    [DllImport("kernel32.dll")] private static extern IntPtr OpenProcess(uint access, bool inherit, int pid);
    [DllImport("kernel32.dll")] private static extern bool CloseHandle(IntPtr h);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] private static extern int GetPackageFamilyName(
        IntPtr process, ref int length, StringBuilder family);

    [StructLayout(LayoutKind.Sequential)]
    internal struct Rect
    {
        internal int Left, Top, Right, Bottom;
        internal int Width { get { return Right - Left; } }
        internal int Height { get { return Bottom - Top; } }
    }

    internal static bool InFamily(int pid, string expected)
    {
        if (pid <= 0) return false;
        IntPtr process = OpenProcess(0x1000, false, pid);
        if (process == IntPtr.Zero) return false;
        try
        {
            int capacity = 128;
            var family = new StringBuilder(capacity);
            return GetPackageFamilyName(process, ref capacity, family) == 0 &&
                   string.Equals(family.ToString(), expected, StringComparison.OrdinalIgnoreCase);
        }
        finally { CloseHandle(process); }
    }

    internal static bool IsSystemDialog(IntPtr window)
    {
        var name = new StringBuilder(32);
        return GetClassName(window, name, name.Capacity) > 0 && name.ToString() == "#32770";
    }
}
