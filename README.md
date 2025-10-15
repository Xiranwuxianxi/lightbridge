这是一个分享应用
但是由于时间问题暂时没有做上线
于是做了一个 windows 自己电脑端当作服务器的 exe

###### 启动命令

在当前文件夹的根目录下

```
venv\Scripts\activate

pip install -r requirement.txt

然后点击start.bat文件就可以了
```

打包命令：

```python
pyinstaller --onefile --windowed --clean app.py
```

后续准备扩展：
二维码生成功能（扫码访问）或者 开机自启配置
文件重命名

Lightbridge 是一个专注于构建高效、灵活的跨平台通信框架的开源项目，旨在简化不同系统间的交互与数据传输。

所需依赖下载：

```python
pip install -r requirement.txt
```

目前样例：

![1760505579877](image/README/1760505579877.png)

![img.png](img.png)

原本想用 ngrok 做个内网穿透的，但是没做好，后面就没搞了，于是有个历史遗留代码

虚拟环境创建：

```cmd
# 创建虚拟环境（会生成 venv 文件夹）
python -m venv venv

# 激活虚拟环境
# Windows:

venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

# 安装依赖
pip install flask

# 保存依赖（可选）
pip freeze > requirements.txt
```
