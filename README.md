# 随机生成用户名和密码

一个带图形界面的随机账号 / 密码生成工具，基于 Python + tkinter，无需联网、无需安装依赖即可运行。

![界面预览](preview.png)

## 功能特性

- 字符类型可自由勾选：**英文小写字母、英文大写字母、数字、特殊符号**，默认全部开启
- 用户名与密码长度独立可调（1 ~ 128 位），默认分别为 12 位和 30 位
- 可选「排除易混淆字符」，自动剔除 `0 / O / 1 / l / I`
- 每个已勾选的字符类型至少出现一次，避免勾选了却没生成
- 支持「一键生成」「单栏刷新」「复制」；复制后状态栏会提示
- 生成规则自动保存，下次启动沿用上次的设置
- 使用 `secrets` 加密学安全随机数，非 `random` 伪随机

## 使用方法

1. 下载 `dist/随机生成用户名和密码.exe`（单文件，无需安装 Python）
2. 双击运行，界面默认已生成一组用户名和密码
3. 在「生成规则」区勾选需要的字符类型、设置长度
4. 点击「一键生成」重新生成；也可以点击某一栏的「刷新」只更新该栏
5. 点击「复制」把结果复制到剪贴板，尽快粘贴保存到安全位置

> 特殊符号集合为 `!@#$%^&*()-_=+[]{};:,.<>?~`，不含引号、反斜杠和空格，避免粘贴到网页表单时出错。

配置保存在 `%APPDATA%\RandomCredentialGenerator\config.json`，删除该文件即可恢复默认设置。

## 从源码运行

需要带 tkinter 的 Python 3（Windows 官方安装包默认自带）：

```bash
python main.py
```

## 自行打包 exe

```bash
python -m PyInstaller --noconfirm --clean --onefile --windowed \
  --name "随机生成用户名和密码" \
  --icon app.ico --add-data "app.ico;." \
  main.py
```

产物位于 `dist/随机生成用户名和密码.exe`。

> 如果资源管理器仍显示旧的通用图标，按 **F5** 刷新，或执行 `ie4uinit.exe -show` 重建图标缓存即可。

## 文件说明

| 文件 | 说明 |
| --- | --- |
| `main.py` | 程序源码 |
| `app.ico` | 软件图标（含 16 ~ 256 多种尺寸） |
| `preview.png` | 界面预览图 |
| `dist/随机生成用户名和密码.exe` | 已打包的可执行文件 |

## 作者地址

[wangmanager.com/server-security/random-credential-generator](https://wangmanager.com/server-security/random-credential-generator/)
