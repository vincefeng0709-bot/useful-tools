import sys
import os
import json
import tkinter as tk
from tkinter import messagebox, simpledialog

# 存储数据的本地 JSON 文件
DATA_FILE = "notebook_data.json"


class HoverNotepadTk:
    def __init__(self, root):
        self.root = root
        self.root.title("随时记 - 悬浮笔记本 (Tkinter版)")
        self.root.geometry("600x400")

        # 1. 核心黑科技：开启窗口置顶
        self.root.attributes("-topmost", True)

        self.notes = self.load_data()
        self.current_note_title = None

        self.init_ui()

    def init_ui(self):
        # 顶栏布局：透明度调节
        top_frame = tk.Frame(self.root, padx=5, pady=5)
        top_frame.pack(fill=tk.X)

        tk.Label(top_frame, text="不透明度:").pack(side=tk.LEFT)

        # 透明度滑动条 (30% 到 100%)
        self.slider = tk.Scale(top_frame, from_=30, to=100, orient=tk.HORIZONTAL,
                               command=self.change_opacity, showvalue=False, length=150)
        self.slider.set(95)
        self.slider.pack(side=tk.LEFT, padx=5)

        lbl_tips = tk.Label(top_frame, text="📌 已置顶悬浮",
                            fg="#0078d4", font=("Arial", 10, "bold"))
        lbl_tips.pack(side=tk.RIGHT)

        # 中间主区域
        main_frame = tk.Frame(self.root, padx=5, pady=5)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 左侧列表区
        left_frame = tk.Frame(main_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 5))

        self.listbox = tk.Listbox(
            left_frame, width=20, font=("Microsoft YaHei", 10))
        self.listbox.pack(fill=tk.BOTH, expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.on_select_note)

        # 左侧按钮区
        btn_frame = tk.Frame(left_frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))

        tk.Button(btn_frame, text="新建", command=self.add_note, bg="#e1e1e1").pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 2))
        tk.Button(btn_frame, text="删除", command=self.delete_note, bg="#e1e1e1").pack(
            side=tk.RIGHT, fill=tk.X, expand=True, padx=(2, 0))

        # 右侧文本编辑区
        self.text_edit = tk.Text(main_frame, font=("Consolas", 11) if os.name == 'nt' else ("Courier", 11),
                                 undo=True, wrap=tk.WORD)
        self.text_edit.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        self.text_edit.bind("<KeyRelease>", self.auto_save_content)

        # 初始化列表数据
        for title in self.notes.keys():
            self.listbox.insert(tk.END, title)

        # 默认选中第一个
        if self.notes:
            self.listbox.selection_set(0)
            self.switch_note(list(self.notes.keys())[0])

    # --- 核心业务逻辑 ---

    def load_data(self):
        """从本地加载数据"""
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return {"使用 Claude 的一些小技巧": "1. 善用 System Prompt。\n2. 让它一步步思考。"}

    def save_data(self):
        """保存数据到本地"""
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.notes, f, ensure_ascii=False, indent=4)

    def on_select_note(self, event):
        """当点击列表切换笔记时触发"""
        widget = event.widget
        selection = widget.curselection()
        if selection:
            title = widget.get(selection[0])
            self.switch_note(title)

    def switch_note(self, title):
        """切换笔记内容"""
        self.current_note_title = title
        content = self.notes.get(title, "")

        # 刷新文本框内容
        self.text_edit.delete("1.0", tk.END)
        self.text_edit.insert("1.0", content)

    def auto_save_content(self, event=None):
        """实时自动保存（键盘按键松开时触发）"""
        if self.current_note_title:
            content = self.text_edit.get("1.0", tk.END).strip("\n")
            self.notes[self.current_note_title] = content
            self.save_data()

    def add_note(self):
        """新建笔记"""
        title = simpledialog.askstring("新建笔记", "请输入笔记本名称:", parent=self.root)
        if title:
            title = title.strip()
            if not title:
                return
            if title in self.notes:
                messagebox.showwarning("提示", "已存在同名笔记本！")
                return

            self.notes[title] = ""
            self.save_data()
            self.listbox.insert(tk.END, title)
            # 自动选中新创建的
            idx = self.listbox.size() - 1
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(idx)
            self.switch_note(title)

    def delete_note(self):
        """删除笔记"""
        selection = self.listbox.curselection()
        if not selection:
            return

        title = self.listbox.get(selection[0])
        reply = messagebox.askyesno("确认删除", f"确定要删除 '{title}' 吗？数据将无法恢复。")
        if reply:
            self.notes.pop(title, None)
            self.save_data()
            self.listbox.delete(selection[0])
            self.text_edit.delete("1.0", tk.END)
            self.current_note_title = None

            # 默认选中第一个
            if self.notes:
                self.listbox.selection_set(0)
                self.switch_note(list(self.notes.keys())[0])

    def change_opacity(self, value):
        """调节窗口透明度"""
        alpha = float(value) / 100.0
        self.root.attributes("-alpha", alpha)


if __name__ == "__main__":
    root = tk.Tk()
    # 针对 Windows 系统优化 UI 渲染
    try:
        from ctypes import windll
        windll.shcore.SetProcessDpiAwareness(1)
    except:
        pass
    app = HoverNotepadTk(root)
    root.mainloop()
