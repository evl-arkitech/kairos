using System;
using System.Diagnostics;
using System.IO;
using System.Net;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace StayStillGame
{
    public class Program : Form
    {
        private static HttpListener listener;
        private static Thread serverThread;
        private static string rootDir;
        private static int port = 8060;

        [STAThread]
        public static void Main()
        {
            rootDir = AppDomain.CurrentDomain.BaseDirectory;
            StartHttpServer();

            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);

            string url = "http://127.0.0.1:" + port + "/index.html";
            try
            {
                Process.Start(new ProcessStartInfo
                {
                    FileName = url,
                    UseShellExecute = true
                });
            }
            catch (Exception ex)
            {
                MessageBox.Show("Error opening browser: " + ex.Message);
            }

            Application.Run(new GameLauncherForm());
        }

        private static void StartHttpServer()
        {
            try
            {
                listener = new HttpListener();
                listener.Prefixes.Add("http://127.0.0.1:" + port + "/");
                listener.Start();

                serverThread = new Thread(() =>
                {
                    while (listener.IsListening)
                    {
                        try
                        {
                            var ctx = listener.GetContext();
                            ThreadPool.QueueUserWorkItem((state) => ProcessRequest(ctx));
                        }
                        catch { }
                    }
                })
                {
                    IsBackground = true
                };
                serverThread.Start();
            }
            catch (Exception ex)
            {
                Console.WriteLine("Server error: " + ex.Message);
            }
        }

        private static void ProcessRequest(HttpListenerContext ctx)
        {
            try
            {
                string rawPath = ctx.Request.Url.AbsolutePath.TrimStart('/');
                string relPath = Uri.UnescapeDataString(rawPath);
                if (string.IsNullOrEmpty(relPath)) relPath = "index.html";

                string fullPath = Path.Combine(rootDir, relPath.Replace('/', '\\'));
                if (!File.Exists(fullPath))
                {
                    ctx.Response.StatusCode = 404;
                    ctx.Response.Close();
                    return;
                }

                byte[] bytes = File.ReadAllBytes(fullPath);
                ctx.Response.StatusCode = 200;
                ctx.Response.ContentType = GetMimeType(fullPath);
                ctx.Response.ContentLength64 = bytes.Length;
                ctx.Response.AddHeader("Cross-Origin-Opener-Policy", "same-origin");
                ctx.Response.AddHeader("Cross-Origin-Embedder-Policy", "require-corp");
                ctx.Response.AddHeader("Cache-Control", "no-cache");
                ctx.Response.OutputStream.Write(bytes, 0, bytes.Length);
                ctx.Response.Close();
            }
            catch
            {
                try { ctx.Response.Close(); } catch { }
            }
        }

        private static string GetMimeType(string path)
        {
            string ext = Path.GetExtension(path).ToLowerInvariant();
            switch (ext)
            {
                case ".html": return "text/html; charset=utf-8";
                case ".js": return "application/javascript";
                case ".css": return "text/css";
                case ".png": return "image/png";
                case ".jpg":
                case ".jpeg": return "image/jpeg";
                case ".obj": return "text/plain";
                case ".mp4": return "video/mp4";
                case ".mp3": return "audio/mpeg";
                case ".wav": return "audio/wav";
                case ".ogg": return "audio/ogg";
                case ".json": return "application/json";
                default: return "application/octet-stream";
            }
        }
    }

    public class GameLauncherForm : Form
    {
        public GameLauncherForm()
        {
            this.Text = "STAY STILL: The Warehouse Experiment — C# AAA Native Host";
            this.Width = 520;
            this.Height = 320;
            this.StartPosition = FormStartPosition.CenterScreen;
            this.FormBorderStyle = FormBorderStyle.FixedDialog;
            this.MaximizeBox = false;
            this.BackColor = System.Drawing.Color.FromArgb(18, 18, 20);
            this.ForeColor = System.Drawing.Color.White;

            Label title = new Label();
            title.Text = "STAY STILL: THE WAREHOUSE EXPERIMENT";
            title.Font = new System.Drawing.Font("Courier New", 13, System.Drawing.FontStyle.Bold);
            title.ForeColor = System.Drawing.Color.FromArgb(255, 45, 45);
            title.SetBounds(20, 20, 460, 30);
            this.Controls.Add(title);

            Label desc = new Label();
            desc.Text = "C# .NET Server & WebGL PBR Body-Cam Horror Host\nRunning at http://127.0.0.1:8060/\n\nKeep this launcher window open while playing.\nClose to terminate the game server.";
            desc.Font = new System.Drawing.Font("Consolas", 10);
            desc.ForeColor = System.Drawing.Color.FromArgb(200, 200, 200);
            desc.SetBounds(20, 60, 460, 110);
            this.Controls.Add(desc);

            Button btnReopen = new Button();
            btnReopen.Text = "OPEN / RE-LAUNCH GAME FEED";
            btnReopen.BackColor = System.Drawing.Color.FromArgb(255, 34, 34);
            btnReopen.ForeColor = System.Drawing.Color.White;
            btnReopen.Font = new System.Drawing.Font("Arial", 10, System.Drawing.FontStyle.Bold);
            btnReopen.FlatStyle = FlatStyle.Flat;
            btnReopen.SetBounds(20, 180, 460, 45);
            btnReopen.Click += (s, e) =>
            {
                Process.Start(new ProcessStartInfo("http://127.0.0.1:8060/index.html") { UseShellExecute = true });
            };
            this.Controls.Add(btnReopen);
        }
    }
}
