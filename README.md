# dsh-launcher · DeepSeek Harness 一键启动器

> **One-click launcher for DeepSeek Harness (DSH) web GUI** — start the service and open your browser in one step.

![Version](https://img.shields.io/badge/version-1.0.0-blue) ![Platform](https://img.shields.io/badge/platform-Windows-lightgrey) ![Python](https://img.shields.io/badge/python-3.7%2B-green)

启动 DSH 服务 + 自动打开浏览器，一条龙搞定：

1. 自动在新的 cmd 窗口中执行 `dsh web` 启动 DeepSeek Harness
2. 轮询等待 `localhost:3080` 就绪
3. 检测本机浏览器让你选择（或直接用系统默认），自动打开页面

如果 DSH 已经在运行，脚本会自动跳过启动步骤，只负责打开浏览器。

## ✨ 特性

- 🚀 **一键启动** —— 双击即用（打包成 exe 后），不用记命令
- ⏳ **就绪等待** —— 自动探测服务端口，就绪后才打开浏览器，不会打开空白页
- 🌐 **浏览器选择** —— 自动检测 Edge / Chrome / Firefox，可交互选择，也支持手动指定路径
- 🔄 **幂等** —— 服务已在运行时自动跳过启动，安全重复执行
- 🌍 **远程访问支持** —— 通过 `DSH_TRUSTED_HOSTS` 环境变量配置信任主机（配合 SSH 反向隧道）

## 📦 使用

### 方式一：直接运行源码

```powershell
python open_dsh.py
```

要求 Python 3.7+，**无任何第三方依赖**（纯标准库）。

### 方式二：打包成 exe（推荐给非技术用户）

```powershell
pip install pyinstaller
pyinstaller --onefile --name open_dsh open_dsh.py
```

生成的 `dist\open_dsh.exe` 双击即可运行，无需安装 Python。

## ⚙️ 配置

| 环境变量 | 说明 | 示例 |
|---|---|---|
| `DSH_TRUSTED_HOSTS` | 远程访问信任主机（逗号分隔），配合 SSH 反向隧道使用 | `121.40.141.241:31808` |
| `DSH_URL`（代码内常量） | 服务地址，默认 `http://localhost:3080` | — |

设置示例（PowerShell）：

```powershell
setx DSH_TRUSTED_HOSTS "121.40.141.241:31808"
```

## 🧩 工作原理

```
双击运行
   │
   ├─ 服务是否就绪？ ──是──▶ 跳过启动
   │       否
   ▼
  新 cmd 窗口执行 `dsh web`（+ --trusted-host 参数）
   │
   ▼
  轮询 localhost:3080 直到就绪（最多 120 秒）
   │
   ▼
  检测浏览器 → 交互选择 → 打开 http://localhost:3080
```

## ❓ 常见问题

**Q：提示"未在 PATH 中找到 dsh 命令"？**
A：确认已安装 DeepSeek Harness 且 `dsh` 在 PATH 中。脚本仍会尝试打开浏览器。

**Q：服务已启动但页面打不开？**
A：检查端口是否被占用（`netstat -ano | findstr 3080`），或等脚本轮询完成后再手动刷新。

**Q：远程访问怎么配？**
A：服务器上建立 SSH 反向隧道（如 `ssh -R 31808:localhost:3080`），然后把 `服务器IP:31808` 写入 `DSH_TRUSTED_HOSTS`。

## 📜 许可证

[MIT](LICENSE) © JasonWei04
