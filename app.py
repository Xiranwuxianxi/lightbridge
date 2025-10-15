# app.py - 资料共享盒（GUI 提示 + 自动端口 + 一键复制）
import tkinter as tk
from tkinter import messagebox
import threading
import webbrowser
import socket
import os,sys
import datetime
from flask import Flask, request, render_template_string, send_from_directory, redirect, url_for


# 寻找资源
def resource_path(relative_path):
    """ 获取资源文件的正确路径，支持 PyInstaller 打包 """
    if hasattr(sys, '_MEIPASS'):
        # 打包后：使用 .exe 所在目录
        base_path = os.path.dirname(sys.executable)
    else:
        # 开发时：使用脚本所在目录
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

app = Flask(__name__)
UPLOAD_FOLDER = 'content'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# 获取本机局域网 IP
def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"

# 检查端口是否空闲
def is_port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) != 0




# 自动查找从 9090 开始的空闲端口
def find_free_port(start=9090):
    port = start
    while port < 65535:
        if is_port_free(port):
            return port
        port += 1
    raise OSError("No free port found between 9090-65534")

# 全局变量存储服务信息（GUI 需要使用）
LOCAL_IP = get_local_ip()
PORT = find_free_port(9090)  # 动态分配
BASE_URL = f"http://{LOCAL_IP}:{PORT}"
LOCAL_URL = f"http://127.0.0.1:{PORT}"

# 记录当天每种类型的上传次数
daily_counters = {}

def get_next_filename(basename, ext):
    today = datetime.date.today().strftime("%Y-%m-%d")
    key = f"{today}_{basename}"
    if key not in daily_counters:
        daily_counters[key] = 1
    else:
        daily_counters[key] += 1
    count = daily_counters[key]
    return f"{today}_{basename}_{count}.{ext}"

# HTML 模板（完全保留你的设计）
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
    <title>📦 资料共享盒</title>
    <style>
        :root {
            --bg: #f8f9fa;
            --card-bg: #ffffff;
            --text: #212529;
            --accent: #007bff;
            --border: #dee2e6;
            --shadow: 0 2px 10px rgba(0, 0, 0, 0.08);
        }
        @media (prefers-color-scheme: dark) {
            :root {
                --bg: #121212;
                --card-bg: #1e1e1e;
                --text: #e0e0e0;
                --accent: #0066ff;
                --border: #333333;
                --shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
            }
        }
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Oxygen, Ubuntu, Cantarell, "Open Sans", "Helvetica Neue", sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.6;
            padding: 16px;
            transition: background 0.3s, color 0.3s;
        }
        @media (min-width: 768px) {
            body {
                padding: 40px;
            }
        }
        .container {
            max-width: 900px;
            margin: 0 auto;
        }
        header {
            text-align: center;
            margin-bottom: 32px;
        }
        header h1 {
            font-size: 1.8rem;
            margin-bottom: 8px;
            color: var(--accent);
        }
        header p {
            font-size: 1rem;
            opacity: 0.8;
        }

        .upload-card {
            background: var(--card-bg);
            border-radius: 12px;
            padding: 24px;
            box-shadow: var(--shadow);
            border: 1px solid var(--border);
            margin-bottom: 40px;
            transition: box-shadow 0.3s;
        }
        .upload-card h2 {
            font-size: 1.4rem;
            margin-bottom: 16px;
            color: var(--text);
        }
        input[type="text"], input[type="url"], textarea {
            width: 100%;
            padding: 12px;
            border: 1px solid var(--border);
            border-radius: 8px;
            background: var(--card-bg);
            color: var(--text);
            font-size: 1rem;
            margin: 6px 0;
        }
        .input-group {
            margin: 16px 0;
        }
        .input-group label {
            display: block;
            margin-bottom: 6px;
            font-weight: 500;
        }
        input[type="file"] {
            border: 1px dashed var(--border);
            padding: 12px;
            border-radius: 8px;
            background: var(--bg);
            width: 100%;
        }
        button {
            margin-top: 16px;
            padding: 12px 24px;
            background: var(--accent);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 1rem;
            cursor: pointer;
            font-weight: 600;
            transition: background 0.2s;
        }
        button:hover { background: #0056b3; }

        .files {
            margin-top: 20px;
        }
        .files h2 {
            font-size: 1.3rem;
            margin-bottom: 16px;
            color: var(--text);
        }
        .file-list {
            list-style: none;
        }
        .file-item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 14px 16px;
            background: var(--card-bg);
            border: 1px solid var(--border);
            border-radius: 8px;
            margin-bottom: 12px;
            transition: transform 0.1s, box-shadow 0.2s;
        }
        .file-item:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow);
        }
        .file-info {
            flex: 1;
            min-width: 0;
        }
        .file-name {
            font-weight: 500;
            color: var(--accent);
            word-break: break-all;
            text-decoration: none;
        }
        .file-meta {
            font-size: 0.85rem;
            opacity: 0.7;
            margin-top: 4px;
        }
        .file-actions {
            display: flex;
            gap: 10px;
        }
        .file-actions button, .file-actions a {
            font-size: 0.95rem;
            padding: 6px 10px;
            border-radius: 6px;
        }
        .btn-copy {
            background: #6c757d;
            color: white;
            border: none;
            cursor: pointer;
        }
        .btn-copy:hover { background: #5a6268; }
        .btn-copy.copied {
            background: #28a745;
            opacity: 0.8;
        }
        .icon {
            color: var(--text);
            opacity: 0.7;
        }
        .type-icon {
            margin-right: 6px;
        }
        @media (max-width: 480px) {
            .file-item {
                flex-direction: column;
                align-items: flex-start;
                gap: 10px;
            }
            .file-actions {
                align-self: flex-end;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>📦 资料共享盒</h1>
            <p>上传文件、文本或链接，支持自定义命名与一键复制分享链接</p>
        </header>

        <div class="upload-card">
            <h2>📤 上传内容</h2>
            <form method="POST" enctype="multipart/form-data">

                <div class="input-group">
                    <label>📷 上传文件（可选命名）</label>
                    <input type="file" name="file" accept="image/*,text/plain">
                    <input type="text" name="custom_filename" placeholder="自定义文件名（如：会议记录.jpg），留空则自动命名">
                </div>

                <div class="input-group">
                    <label>📄 输入文本内容（可选命名）</label>
                    <textarea name="text_content" placeholder="输入文字..."></textarea>
                    <input type="text" name="text_filename" placeholder="保存为（如：笔记.txt），默认：text_时间.txt">
                </div>

                <div class="input-group">
                    <label>🔗 添加网页链接（可选命名）</label>
                    <input type="text" name="link_title" placeholder="链接标题">
                    <input type="url" name="link_url" placeholder="https://example.com">
                    <input type="text" name="link_filename" placeholder="保存为（如：我的博客.url），默认自动生成">
                </div>

                <button type="submit">✅ 立即上传</button>
            </form>
        </div>

        <div class="files">
            <h2>📂 已保存内容</h2>
            {% if files %}
            <ul class="file-list">
                {% for f in files %}
                <li class="file-item">
                    <div class="file-info">
                        <a href="/content/{{ f }}" target="_blank" class="file-name">
                            {% if f.endswith('.url') %}
                            🔗 {{ titles[f] }}
                            {% elif f.startswith('text_') and f.endswith('.txt') %}
                            📄 {{ f }}
                            {% else %}
                            🖼️ {{ f }}
                            {% endif %}
                            {{ f }}
                        </a>
                        <div class="file-meta">{{ sizes[f] }} • {{ dates[f] }}</div>
                    </div>
                    <div class="file-actions">
                        {% if f.endswith('.url') %}
                        <a href="/content/{{ f }}" class="icon" title="打开">↗️</a>
                        {% else %}
                        <a href="/content/{{ f }}" download class="icon" title="下载">⬇️</a>
                        {% endif %}
                        <button class="btn-copy" data-url="{{ share_urls[f] }}" title="复制分享链接">📋 复制</button>
                    </div>
                </li>
                {% endfor %}
            </ul>
            {% else %}
            <p style="color: var(--text); opacity: 0.6; text-align: center; padding: 20px; background: var(--card-bg); border-radius: 8px;">📂 还没有上传任何内容</p>
            {% endif %}
        </div>
    </div>

<script>
document.querySelectorAll('.btn-copy').forEach(btn => {
    btn.addEventListener('click', () => {
        const url = btn.getAttribute('data-url');

        if (navigator.clipboard && typeof navigator.clipboard.writeText !== 'undefined') {
            navigator.clipboard.writeText(url).then(() => {
                btn.textContent = '✅ 已复制';
                btn.classList.add('copied');
                setTimeout(() => {
                    btn.textContent = '📋 复制';
                    btn.classList.remove('copied');
                }, 2000);
            }).catch(err => {
                console.warn('Clipboard API 失败:', err);
                fallbackCopy(url, btn);
            });
        } else {
            fallbackCopy(url, btn);
        }
    });
});

function fallbackCopy(text, button) {
    const textarea = document.createElement("textarea");  // ✅ 改为双引号
    textarea.value = text;
    textarea.style.position = "fixed";                   // ✅ 全部用双引号
    textarea.style.opacity = "0";
    document.body.appendChild(textarea);
    textarea.focus();
    textarea.select();
    try {
        document.execCommand("copy");                    // ✅
        button.textContent = "✅ 已复制";
        button.classList.add("copied");
        setTimeout(() => {
            button.textContent = "📋 复制";
            button.classList.remove("copied");
        }, 2000);
    } catch (err) {
        alert("复制失败，请手动复制:\\n" + text);        
    } finally {
        document.body.removeChild(textarea);
    }
}
</script>
</body>
</html>
'''

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        base_date = datetime.date.today().strftime("%Y-%m-%d")

        # 1. 处理文件上传
        if 'file' in request.files and request.files['file'].filename:
            file = request.files['file']
            ext = file.filename.rsplit('.', 1)[-1].lower()
            custom_name = request.form.get('custom_filename', '').strip()

            if custom_name:
                filename = custom_name if custom_name.endswith(f'.{ext}') else f"{custom_name}.{ext}"
            else:
                basename = "img" if file.content_type.startswith("image/") else "file"
                filename = get_next_filename(basename, ext)

            file.save(os.path.join(UPLOAD_FOLDER, filename))

        # 2. 处理文本输入
        text = request.form.get('text_content', '').strip()
        if text:
            custom_name = request.form.get('text_filename', '').strip()
            if custom_name:
                filename = custom_name if custom_name.endswith('.txt') else f"{custom_name}.txt"
            else:
                filename = get_next_filename("text", "txt")
            with open(os.path.join(UPLOAD_FOLDER, filename), 'w', encoding='utf-8') as f:
                f.write(text + '\n')

        # 3. 处理链接收藏
        link_title = request.form.get('link_title', '').strip()
        link_url = request.form.get('link_url', '').strip()
        if link_title and link_url:
            custom_name = request.form.get('link_filename', '').strip()
            if custom_name:
                filename = custom_name if custom_name.endswith('.url') else f"{custom_name}.url"
                html_name = f"goto_{custom_name}.html"
            else:
                filename = get_next_filename("link", "url")
                html_name = f"goto_{filename}.html"

            with open(os.path.join(UPLOAD_FOLDER, filename), 'w', encoding='utf-8') as f:
                f.write(f"[InternetShortcut]\nURL={link_url}\n")

            with open(os.path.join(UPLOAD_FOLDER, html_name), 'w', encoding='utf-8') as f:
                f.write(f'''
                <meta http-equiv="refresh" content="0;url={link_url}">
                <script>setTimeout(() => window.location.href = "{link_url}", 0);</script>
                <p>正在跳转到: <a href="{link_url}">{link_title}</a></p>
                ''')

        return redirect(url_for('index'))

    # 读取文件列表
    try:
        files = [f for f in os.listdir(UPLOAD_FOLDER) if os.path.isfile(os.path.join(UPLOAD_FOLDER, f))]
        files.sort(key=lambda x: os.path.getmtime(os.path.join(UPLOAD_FOLDER, x)), reverse=True)
    except:
        files = []

    def sizeof_fmt(num):
        for unit in ['B','KB','MB']:
            if num < 1024.0:
                return f"{num:.1f}{unit}"
            num /= 1024.0
        return f"{num:.1f}GB"

    sizes = {f: sizeof_fmt(os.path.getsize(os.path.join(UPLOAD_FOLDER, f))) for f in files}
    dates = {
        f: datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(UPLOAD_FOLDER, f))).strftime("%m-%d %H:%M")
        for f in files
    } if files else {}
    titles = {}
    for f in files:
        if f.endswith('.url'):
            try:
                with open(os.path.join(UPLOAD_FOLDER, f), 'r', encoding='utf-8') as ff:
                    for line in ff:
                        if line.lower().startswith('url='):
                            titles[f] = line[4:].strip()
                            break
            except:
                titles[f] = "🔗 无效链接"

    # ✅ 分享链接使用动态生成的 BASE_URL
    share_urls = {
        f: f"{BASE_URL}/content/{f}"
        for f in files
    }

    return render_template_string(
        HTML_TEMPLATE,
        files=files,
        sizes=sizes,
        dates=dates,
        titles=titles,
        share_urls=share_urls
    )

@app.route('/content/<filename>')
def download_file(filename):
    file_path = os.path.join(UPLOAD_FOLDER, filename)
    print(f"📥 请求: /content/{filename}")
    print(f"📁 目录: {os.path.abspath(UPLOAD_FOLDER)}")
    print(f"📄 路径: {os.path.abspath(file_path)}")
    print(f"🔍 存在: {os.path.exists(file_path)}")

    if not os.path.exists(file_path):
        return "文件不存在", 404
    return send_from_directory(UPLOAD_FOLDER, filename)

# ==================== GUI 弹窗部分 ====================
def create_gui():
    root = tk.Tk()
    root.title("资料共享盒 · 已启动")
    root.geometry("480x260")
    root.resizable(False, False)
    root.configure(bg="#f0f0f0")

    tk.Label(
        root, text="🎉 资料共享盒已启动！",
        font=("微软雅黑", 14, "bold"),
        bg="#f0f0f0", fg="#1a73e8"
    ).pack(pady=15)

    tk.Label(
        root, text="请在浏览器中访问以下地址：",
        font=("微软雅黑", 10),
        bg="#f0f0f0"
    ).pack(pady=5)

    # 本地地址
    tk.Label(root, text="本地访问：", font=("微软雅黑", 9, "bold"), bg="#f0f0f0", anchor="w").pack(pady=(10, 0), padx=40, anchor="w")
    local_var = tk.StringVar(value=LOCAL_URL)
    tk.Entry(root, textvariable=local_var, width=50, state="readonly", bd=2, relief="sunken", font=("Consolas", 9)).pack(padx=40, pady=2, ipady=2)

    # 局域网地址
    tk.Label(root, text="局域网访问：", font=("微软雅黑", 9, "bold"), bg="#f0f0f0", anchor="w").pack(pady=(10, 0), padx=40, anchor="w")
    network_var = tk.StringVar(value=BASE_URL)
    entry_url = tk.Entry(root, textvariable=network_var, width=50, state="readonly", bd=2, relief="sunken", font=("Consolas", 9))
    entry_url.pack(padx=40, pady=2, ipady=2)

    # 按钮区域
    button_frame = tk.Frame(root, bg="#f0f0f0")
    button_frame.pack(pady=20)

    def copy_url():
        root.clipboard_clear()
        root.clipboard_append(BASE_URL)
        root.update()
        messagebox.showinfo("✅ 成功", "局域网访问地址已复制到剪贴板！")

    def open_browser():
        threading.Thread(target=webbrowser.open, args=(LOCAL_URL,), daemon=True).start()

    tk.Button(button_frame, text="📋 复制局域网地址", command=copy_url, font=("微软雅黑", 9), width=15, height=2).grid(row=0, column=0, padx=10)
    tk.Button(button_frame, text="🌐 打开本地页面", command=open_browser, font=("微软雅黑", 9), width=15, height=2).grid(row=0, column=1, padx=10)

    def on_closing():
        root.destroy()
        os._exit(0)  # 强制退出所有线程

    root.protocol("WM_DELETE_WINDOW", on_closing)
    root.mainloop()

# ==================== 主程序入口 ====================
if __name__ == '__main__':
    # ✅ 关键：切换到 .exe 所在目录
    if hasattr(sys, '_MEIPASS'):
        os.chdir(os.path.dirname(sys.executable))
    print(f"\n{'='*60}")
    print("🚀 资料共享盒 启动中...")
    print(f"   将在 {PORT} 端口启动服务")
    print(f"   本地访问: {LOCAL_URL}")
    print(f"   局域网访问: {BASE_URL}")
    print(f"   文件保存在: {os.path.abspath(UPLOAD_FOLDER)}")
    print(f"   关闭窗口即可停止服务")
    print("="*60)

    # 在子线程运行 Flask
    flask_thread = threading.Thread(
        target=lambda: app.run(host='0.0.0.0', port=PORT, debug=False, use_reloader=False),
        daemon=True
    )
    flask_thread.start()

    # 启动 GUI（阻塞主线程）
    create_gui()