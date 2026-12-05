# -*- coding: utf-8 -*-
"""随机生成用户名和密码 —— 可配置字符类型与长度。"""

import json
import os
import secrets
import sys
import tkinter as tk
import webbrowser
from tkinter import messagebox, ttk

APP_TITLE = "随机生成用户名和密码"
VERSION = "1.0"
AUTHOR_URL = "https://wangmanager.com/server-security/random-credential-generator/"

GROUPS = [
    ("lower", "英文小写字母 (a-z)", "abcdefghijklmnopqrstuvwxyz", "英文小写字母"),
    ("upper", "英文大写字母 (A-Z)", "ABCDEFGHIJKLMNOPQRSTUVWXYZ", "英文大写字母"),
    ("digit", "数字 (0-9)", "0123456789", "数字"),
    ("symbol", "特殊符号", "!@#$%^&*()-_=+[]{};:,.<>?~", "特殊符号"),
]
AMBIGUOUS = "0O1lI"


def resource_path(relative):
    """兼容源码运行与 PyInstaller 单文件模式。"""
    base = getattr(sys, "_MEIPASS", None) or os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, relative)


def config_path():
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    folder = os.path.join(base, "RandomCredentialGenerator")
    os.makedirs(folder, exist_ok=True)
    return os.path.join(folder, "config.json")


def load_config():
    defaults = {key: True for key, *_ in GROUPS}
    defaults.update({"user_len": 12, "pass_len": 30, "exclude_ambiguous": False})
    try:
        with open(config_path(), "r", encoding="utf-8") as fh:
            data = json.load(fh)
        for key in list(defaults):
            if key in data:
                if isinstance(defaults[key], bool):
                    defaults[key] = bool(data[key])
                else:
                    value = int(data[key])
                    if 1 <= value <= 128:
                        defaults[key] = value
    except (OSError, ValueError, TypeError):
        pass
    return defaults


def save_config(cfg):
    try:
        with open(config_path(), "w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False, indent=2)
    except OSError:
        pass


def build_pools(cfg, exclude_ambiguous=None):
    pools = []
    for key, _, chars, _ in GROUPS:
        if not cfg.get(key, False):
            continue
        pool = chars
        if exclude_ambiguous if exclude_ambiguous is not None else cfg.get("exclude_ambiguous", False):
            pool = "".join(c for c in pool if c not in AMBIGUOUS)
        if pool:
            pools.append(pool)
    return pools


def random_string(length, pools):
    """每个已选字符类型至少出现一次，其余位置从全集均匀抽取。"""
    if not pools:
        raise ValueError("请至少勾选一种字符类型")
    if length < len(pools):
        raise ValueError("长度不能小于已勾选的字符类型数量")
    rng = secrets.SystemRandom()
    chars = [secrets.choice(pool) for pool in pools]
    full = "".join(pools)
    chars.extend(secrets.choice(full) for _ in range(length - len(pools)))
    rng.shuffle(chars)
    return "".join(chars)


def high_dpi():
    if sys.platform == "win32":
        try:
            from ctypes import windll
            windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass


class App:
    def __init__(self, root):
        self.root = root
        self.cfg = load_config()
        self.vars = {key: tk.BooleanVar(value=self.cfg[key]) for key, *_ in GROUPS}
        self.user_len = tk.IntVar(value=self.cfg["user_len"])
        self.pass_len = tk.IntVar(value=self.cfg["pass_len"])
        self.exclude_ambiguous = tk.BooleanVar(value=self.cfg["exclude_ambiguous"])
        self.user_var = tk.StringVar()
        self.pass_var = tk.StringVar()
        self.status = tk.StringVar()

        root.title(APP_TITLE)
        root.geometry("780x530+260+140")
        root.minsize(720, 510)
        self.style = ttk.Style()
        if "clam" in self.style.theme_names():
            self.style.theme_use("clam")
        self.style.configure("Warning.TLabel", foreground="#d40000", font=("Microsoft YaHei UI", 12, "bold"))
        self.style.configure("Caption.TLabel", font=("Microsoft YaHei UI", 10))
        self.style.configure("Go.TButton", font=("Microsoft YaHei UI", 15, "bold"),
                             foreground="#ffffff", background="#52c41a",
                             borderwidth=1, padding=(16, 10))
        self.style.map("Go.TButton", background=[("active", "#49ae17"), ("disabled", "#9bcf85")])

        self.build_ui()
        for var in list(self.vars.values()) + [self.user_len, self.pass_len, self.exclude_ambiguous]:
            var.trace_add("write", self.on_setting_change)
        self.generate_all()

    def build_ui(self):
        main = ttk.Frame(self.root, padding=(16, 12, 16, 16))
        main.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main, text="切记：生成的密码，请尽快复制后保存！",
                  style="Warning.TLabel").pack(pady=(0, 10))

        rules = ttk.LabelFrame(main, text=" 生成规则 ", padding=10)
        rules.pack(fill=tk.X)
        row1 = ttk.Frame(rules)
        row1.pack(fill=tk.X, pady=(0, 8))
        for key, label, _, _ in GROUPS:
            self.checkbutton(row1, label, self.vars[key]).pack(side=tk.LEFT, padx=(0, 18))
        row2 = ttk.Frame(rules)
        row2.pack(fill=tk.X)
        ttk.Label(row2, text="用户名长度：").pack(side=tk.LEFT)
        ttk.Spinbox(row2, from_=1, to=128, width=6, textvariable=self.user_len).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Label(row2, text="密码长度：").pack(side=tk.LEFT)
        ttk.Spinbox(row2, from_=1, to=128, width=6, textvariable=self.pass_len).pack(side=tk.LEFT, padx=(0, 20))
        self.checkbutton(row2, "排除易混淆字符 (0/O/1/l/I)",
                         self.exclude_ambiguous).pack(side=tk.LEFT)

        self.user_box, self.user_field = self.make_row(main, "用户名", self.user_var, self.generate_user)
        self.pass_box, self.pass_field = self.make_row(main, "密码", self.pass_var, self.generate_password)

        ttk.Button(main, text="一键生成", style="Go.TButton", command=self.generate_all).pack(pady=(16, 8))
        ttk.Label(main, textvariable=self.status, foreground="#237804").pack()
        footer = tk.Label(main, text="作者地址：" + AUTHOR_URL, fg="#0563C1",
                          cursor="hand2", bg="#dcdad5",
                          font=("Microsoft YaHei UI", 9, "underline"))
        footer.pack(pady=(8, 0))
        footer.bind("<Button-1>", lambda _: self.open_author_site())

    @staticmethod
    def checkbutton(parent, text, variable):
        """原生复选按钮：勾选时显示对号（clam 主题的 ttk.Checkbutton 显示叉号）。"""
        return tk.Checkbutton(
            parent, text=text, variable=variable,
            bg="#dcdad5", activebackground="#dcdad5",
            selectcolor="#ffffff", highlightthickness=0, bd=0,
        )

    def make_row(self, parent, caption, var, refresh_cmd):
        box = ttk.LabelFrame(parent, text=" " + caption + " ", padding=8)
        box.pack(fill=tk.X, pady=(10, 0))
        row = ttk.Frame(box)
        row.pack(fill=tk.X)
        entry = tk.Entry(row, textvariable=var, font=("Consolas", 11),
                         relief="solid", bd=1, readonlybackground="#ffffff", state="readonly")
        entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8), ipady=4)
        ttk.Button(row, text="复制", width=7,
                   command=lambda: self.copy(var.get())).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(row, text="刷新", width=7, command=refresh_cmd).pack(side=tk.LEFT)
        return box, entry

    def settings(self):
        try:
            u_len = int(self.user_len.get())
            p_len = int(self.pass_len.get())
        except (ValueError, tk.TclError):
            raise ValueError("长度必须是数字")
        if not 1 <= u_len <= 128 or not 1 <= p_len <= 128:
            raise ValueError("长度需在 1 ~ 128 之间")
        cfg = {key: self.vars[key].get() for key, *_ in GROUPS}
        cfg["exclude_ambiguous"] = self.exclude_ambiguous.get()
        return cfg, u_len, p_len

    def on_setting_change(self, *_):
        cfg = self.cfg
        for key, *_ in GROUPS:
            cfg[key] = self.vars[key].get()
        try:
            cfg["user_len"] = int(self.user_len.get())
            cfg["pass_len"] = int(self.pass_len.get())
        except (ValueError, tk.TclError):
            pass
        cfg["exclude_ambiguous"] = self.exclude_ambiguous.get()
        save_config(cfg)

    def selected_text(self):
        selected = [cn for key, _, _, cn in GROUPS if self.vars[key].get()]
        return "+".join(selected) if selected else "（未选择字符类型）"

    def update_captions(self, u_len, p_len):
        for box, name, length in ((self.user_box, "用户名", u_len),
                                  (self.pass_box, "密码", p_len)):
            box.configure(text=" %s （%d位 %s） " % (name, length, self.selected_text()))

    def do_generate(self):
        cfg, u_len, p_len = self.settings()
        pools = build_pools(cfg)
        if not pools:
            raise ValueError("请至少勾选一种字符类型")
        if min(u_len, p_len) < len(pools):
            raise ValueError("长度不能小于已勾选的字符类型数量")
        return random_string(u_len, pools), random_string(p_len, pools), u_len, p_len

    def generate_all(self):
        try:
            user, password, u_len, p_len = self.do_generate()
        except ValueError as exc:
            messagebox.showwarning(APP_TITLE, str(exc))
            return
        self.user_var.set(user)
        self.pass_var.set(password)
        self.update_captions(u_len, p_len)
        self.status.set("已生成，请及时复制保存")

    def generate_user(self):
        try:
            cfg, u_len, _ = self.settings()
            pools = build_pools(cfg)
            value = random_string(u_len, pools)
            self.user_var.set(value)
            self.update_captions(u_len, int(self.pass_len.get()))
            self.status.set("用户名已刷新")
        except (ValueError, tk.TclError) as exc:
            messagebox.showwarning(APP_TITLE, str(exc))

    def generate_password(self):
        try:
            cfg, _, p_len = self.settings()
            pools = build_pools(cfg)
            self.pass_var.set(random_string(p_len, pools))
            self.update_captions(int(self.user_len.get()), p_len)
            self.status.set("密码已刷新")
        except (ValueError, tk.TclError) as exc:
            messagebox.showwarning(APP_TITLE, str(exc))

    @staticmethod
    def open_author_site():
        webbrowser.open(AUTHOR_URL)

    def copy(self, value):
        if not value:
            return
        self.root.clipboard_clear()
        self.root.clipboard_append(value)
        self.root.update_idletasks()
        self.status.set("已复制到剪贴板")


def main():
    high_dpi()
    root = tk.Tk()
    icon = resource_path("app.ico")
    if os.path.exists(icon):
        try:
            root.iconbitmap(icon)
        except tk.TclError:
            pass
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
