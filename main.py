import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import threading
import time
import random
import json
from datetime import datetime

try:
    from pynput.keyboard import Controller, Key
    import pyperclip
except ImportError as e:
    print(f"缺少必要的库：{e}")
    print("请运行：pip install pynput pyperclip")
    exit(1)


class HumanTyper:
    """模拟人类输入行为的核心类"""
    
    def __init__(self):
        self.keyboard = Controller()
        self.is_running = False
        self.is_paused = False
        self.should_stop = False
        self.text_to_type = ""
        self.current_index = 0
        self.speed_factor = 1.0
        self.min_delay = 50
        self.max_delay = 150
        self.pause_probability = 0.05
        self.pause_duration_range = (500, 2000)
        self.start_delay = 3000
        self.callback = None
        self.error_callback = None
        
    def set_speed(self, speed):
        """设置输入速度 (0.1-3.0)"""
        self.speed_factor = max(0.1, min(3.0, speed))
        
    def set_delay_range(self, min_ms, max_ms):
        """设置按键间隔时间范围（毫秒）"""
        self.min_delay = max(10, min_ms)
        self.max_delay = max(min_ms, max_ms)
        
    def set_pause_probability(self, probability):
        """设置停顿概率"""
        self.pause_probability = max(0, min(1, probability))
        
    def get_human_delay(self):
        """计算模拟人类的延迟时间"""
        base_delay = random.uniform(self.min_delay, self.max_delay)
        adjusted_delay = base_delay / self.speed_factor
        noise = random.uniform(-10, 10) / self.speed_factor
        return max(10, adjusted_delay + noise)
    
    def should_pause(self):
        """判断是否应该停顿"""
        return random.random() < self.pause_probability
    
    def type_character(self, char):
        """输入单个字符"""
        try:
            if char == '\n':
                self.keyboard.press(Key.enter)
                self.keyboard.release(Key.enter)
            elif char == '\t':
                self.keyboard.press(Key.tab)
                self.keyboard.release(Key.tab)
            elif char == ' ':
                self.keyboard.press(Key.space)
                self.keyboard.release(Key.space)
            else:
                self.keyboard.type(char)
            return True
        except Exception as e:
            if self.error_callback:
                self.error_callback(f"输入字符失败：{e}")
            return False
    
    def start_typing(self, text, callback=None, error_callback=None, start_delay=3000):
        """开始输入文本"""
        self.text_to_type = text
        self.current_index = 0
        self.is_running = True
        self.is_paused = False
        self.should_stop = False
        self.callback = callback
        self.error_callback = error_callback
        self.start_delay = start_delay
        
        thread = threading.Thread(target=self._typing_thread, daemon=True)
        thread.start()
        
    def pause(self):
        """暂停输入"""
        self.is_paused = True
        if self.callback:
            self.callback("paused", self.current_index, len(self.text_to_type))
    
    def resume(self):
        """继续输入"""
        self.is_paused = False
        if self.callback:
            self.callback("resumed", self.current_index, len(self.text_to_type))
    
    def stop(self):
        """停止输入"""
        self.should_stop = True
        self.is_running = False
        self.is_paused = False
        if self.callback:
            self.callback("stopped", self.current_index, len(self.text_to_type))
    
    def _typing_thread(self):
        """输入线程"""
        try:
            if self.callback:
                self.callback("waiting", 0, len(self.text_to_type))
            
            if self.start_delay > 0:
                time.sleep(self.start_delay / 1000)
                
                if self.should_stop:
                    return
            
            if self.callback:
                self.callback("started", 0, len(self.text_to_type))
            
            while self.current_index < len(self.text_to_type):
                if self.should_stop:
                    break
                    
                if self.is_paused:
                    time.sleep(0.1)
                    continue
                
                char = self.text_to_type[self.current_index]
                
                if self.type_character(char):
                    self.current_index += 1
                    
                    if self.callback:
                        self.callback("progress", self.current_index, len(self.text_to_type))
                
                if self.should_pause():
                    pause_duration = random.uniform(*self.pause_duration_range) / 1000
                    time.sleep(pause_duration / self.speed_factor)
                else:
                    delay = self.get_human_delay() / 1000
                    time.sleep(delay)
            
            if not self.should_stop and self.current_index >= len(self.text_to_type):
                self.is_running = False
                if self.callback:
                    self.callback("completed", self.current_index, len(self.text_to_type))
                    
        except Exception as e:
            self.is_running = False
            if self.error_callback:
                self.error_callback(f"输入过程中出错：{e}")


class ClipboardMonitor:
    """剪贴板监控类"""
    
    @staticmethod
    def get_content():
        """获取剪贴板内容"""
        try:
            return pyperclip.paste()
        except Exception as e:
            return None
    
    @staticmethod
    def is_empty():
        """检查剪贴板是否为空"""
        content = ClipboardMonitor.get_content()
        return content is None or len(content.strip()) == 0


class TypingApp:
    """主应用程序类"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("智能模拟键入助手")
        self.root.geometry("700x600")
        self.root.resizable(True, True)
        
        self.typer = HumanTyper()
        self.setup_styles()
        self.create_ui()
        self.update_status("就绪")
        
    def setup_styles(self):
        """设置样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure('TButton', padding=10, font=('Microsoft YaHei UI', 10))
        style.configure('TLabel', font=('Microsoft YaHei UI', 10))
        style.configure('Title.TLabel', font=('Microsoft YaHei UI', 14, 'bold'))
        style.configure('Status.TLabel', font=('Microsoft YaHei UI', 9))
        
    def create_ui(self):
        """创建用户界面"""
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        
        self.create_title_section(main_frame)
        self.create_preview_section(main_frame)
        self.create_control_section(main_frame)
        self.create_settings_section(main_frame)
        self.create_status_section(main_frame)
        self.create_progress_section(main_frame)
        
    def create_title_section(self, parent):
        """创建标题区域"""
        title_frame = ttk.Frame(parent)
        title_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        title_label = ttk.Label(
            title_frame, 
            text="📝 智能模拟键入助手",
            style='Title.TLabel'
        )
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = ttk.Label(
            title_frame,
            text="模拟真实人类键盘输入行为",
            font=('Microsoft YaHei UI', 9)
        )
        subtitle_label.pack(side=tk.LEFT, padx=(10, 0))
        
    def create_preview_section(self, parent):
        """创建文本预览区域"""
        preview_frame = ttk.LabelFrame(parent, text="剪贴板文本预览", padding="10")
        preview_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        parent.columnconfigure(0, weight=1)
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame,
            height=8,
            wrap=tk.WORD,
            font=('Consolas', 10),
            state='disabled'
        )
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        
        btn_frame = ttk.Frame(preview_frame)
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        refresh_btn = ttk.Button(
            btn_frame,
            text="🔄 刷新剪贴板",
            command=self.refresh_clipboard
        )
        refresh_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        clear_btn = ttk.Button(
            btn_frame,
            text="🗑️ 清空预览",
            command=self.clear_preview
        )
        clear_btn.pack(side=tk.LEFT)
        
    def create_control_section(self, parent):
        """创建控制按钮区域"""
        control_frame = ttk.LabelFrame(parent, text="输入控制", padding="10")
        control_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        parent.columnconfigure(0, weight=1)
        
        btn_frame = ttk.Frame(control_frame)
        btn_frame.pack(fill=tk.X)
        
        self.start_btn = ttk.Button(
            btn_frame,
            text="▶️ 开始输入",
            command=self.start_typing,
            style='Accent.TButton'
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.pause_btn = ttk.Button(
            btn_frame,
            text="⏸️ 暂停",
            command=self.pause_typing,
            state='disabled'
        )
        self.pause_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.resume_btn = ttk.Button(
            btn_frame,
            text="▶️ 继续",
            command=self.resume_typing,
            state='disabled'
        )
        self.resume_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        self.stop_btn = ttk.Button(
            btn_frame,
            text="⏹️ 紧急停止",
            command=self.stop_typing,
            state='disabled'
        )
        self.stop_btn.pack(side=tk.LEFT)
        
    def create_settings_section(self, parent):
        """创建设置区域"""
        settings_frame = ttk.LabelFrame(parent, text="输入设置", padding="10")
        settings_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        parent.columnconfigure(0, weight=1)
        
        speed_frame = ttk.Frame(settings_frame)
        speed_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(speed_frame, text="输入速度:", width=15, anchor=tk.W).pack(side=tk.LEFT)
        
        self.speed_var = tk.DoubleVar(value=1.0)
        self.speed_scale = ttk.Scale(
            speed_frame,
            from_=0.1,
            to=3.0,
            variable=self.speed_var,
            orient=tk.HORIZONTAL,
            length=300,
            command=self.on_speed_change
        )
        self.speed_scale.pack(side=tk.LEFT, padx=(5, 10))
        
        self.speed_label = ttk.Label(speed_frame, text="1.0x", width=6)
        self.speed_label.pack(side=tk.LEFT)
        
        delay_frame = ttk.Frame(settings_frame)
        delay_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(delay_frame, text="最小间隔 (ms):", width=15, anchor=tk.W).pack(side=tk.LEFT)
        
        self.min_delay_var = tk.IntVar(value=50)
        self.min_delay_spin = ttk.Spinbox(
            delay_frame,
            from_=10,
            to=500,
            textvariable=self.min_delay_var,
            width=10
        )
        self.min_delay_spin.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Label(delay_frame, text="最大间隔 (ms):", width=15, anchor=tk.W).pack(side=tk.LEFT)
        
        self.max_delay_var = tk.IntVar(value=150)
        self.max_delay_spin = ttk.Spinbox(
            delay_frame,
            from_=50,
            to=1000,
            textvariable=self.max_delay_var,
            width=10
        )
        self.max_delay_spin.pack(side=tk.LEFT, padx=(5, 10))
        
        start_delay_frame = ttk.Frame(settings_frame)
        start_delay_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(start_delay_frame, text="启动延迟 (秒):", width=15, anchor=tk.W).pack(side=tk.LEFT)
        
        self.start_delay_var = tk.IntVar(value=3)
        self.start_delay_spin = ttk.Spinbox(
            start_delay_frame,
            from_=0,
            to=60,
            textvariable=self.start_delay_var,
            width=10
        )
        self.start_delay_spin.pack(side=tk.LEFT, padx=(5, 10))
        
        ttk.Label(start_delay_frame, text="(0 表示立即开始)", font=('Microsoft YaHei UI', 8)).pack(side=tk.LEFT)
        
        pause_frame = ttk.Frame(settings_frame)
        pause_frame.pack(fill=tk.X)
        
        ttk.Label(pause_frame, text="停顿概率 (%):", width=15, anchor=tk.W).pack(side=tk.LEFT)
        
        self.pause_var = tk.DoubleVar(value=5.0)
        self.pause_scale = ttk.Scale(
            pause_frame,
            from_=0,
            to=20,
            variable=self.pause_var,
            orient=tk.HORIZONTAL,
            length=300,
            command=self.on_pause_change
        )
        self.pause_scale.pack(side=tk.LEFT, padx=(5, 10))
        
        self.pause_label = ttk.Label(pause_frame, text="5%", width=6)
        self.pause_label.pack(side=tk.LEFT)
        
    def create_status_section(self, parent):
        """创建状态显示区域"""
        status_frame = ttk.LabelFrame(parent, text="状态信息", padding="10")
        status_frame.grid(row=4, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        parent.columnconfigure(0, weight=1)
        
        self.status_label = ttk.Label(
            status_frame,
            text="就绪",
            style='Status.TLabel',
            anchor=tk.W
        )
        self.status_label.pack(fill=tk.X)
        
    def create_progress_section(self, parent):
        """创建进度显示区域"""
        progress_frame = ttk.Frame(parent)
        progress_frame.grid(row=5, column=0, sticky=(tk.W, tk.E))
        parent.columnconfigure(0, weight=1)
        
        self.progress_var = tk.DoubleVar(value=0)
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            mode='determinate'
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))
        
        self.progress_label = ttk.Label(
            progress_frame,
            text="0 / 0 字符",
            anchor=tk.W
        )
        self.progress_label.pack(fill=tk.X)
        
    def refresh_clipboard(self):
        """刷新剪贴板内容"""
        content = ClipboardMonitor.get_content()
        if content:
            self.preview_text.config(state='normal')
            self.preview_text.delete(1.0, tk.END)
            self.preview_text.insert(1.0, content)
            self.preview_text.config(state='disabled')
            self.update_status("剪贴板内容已刷新")
        else:
            messagebox.showwarning("警告", "剪贴板为空或无法读取")
            self.update_status("剪贴板为空")
            
    def clear_preview(self):
        """清空预览"""
        self.preview_text.config(state='normal')
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.config(state='disabled')
        self.update_status("预览已清空")
        
    def on_speed_change(self, value):
        """速度滑块变化回调"""
        speed = float(value)
        self.speed_label.config(text=f"{speed:.1f}x")
        self.typer.set_speed(speed)
        
    def on_pause_change(self, value):
        """停顿概率变化回调"""
        prob = float(value) / 100
        self.pause_label.config(text=f"{int(value)}%")
        self.typer.set_pause_probability(prob)
        
    def update_status(self, status):
        """更新状态显示"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_label.config(text=f"[{timestamp}] {status}")
        
    def update_progress(self, current, total):
        """更新进度显示"""
        percentage = (current / total * 100) if total > 0 else 0
        self.progress_var.set(percentage)
        self.progress_label.config(text=f"{current} / {total} 字符 ({percentage:.1f}%)")
        
    def on_typing_callback(self, event, current, total):
        """输入回调处理"""
        def update():
            if event == "waiting":
                delay_seconds = self.start_delay_var.get()
                self.update_status(f"等待 {delay_seconds} 秒后开始输入，请移动光标到目标位置...")
                self.start_btn.config(state='disabled')
                self.stop_btn.config(state='normal')
            elif event == "started":
                self.update_status("开始输入...")
                self.start_btn.config(state='disabled')
                self.pause_btn.config(state='normal')
                self.stop_btn.config(state='normal')
            elif event == "paused":
                self.update_status("已暂停")
                self.pause_btn.config(state='disabled')
                self.resume_btn.config(state='normal')
            elif event == "resumed":
                self.update_status("继续输入...")
                self.resume_btn.config(state='disabled')
                self.pause_btn.config(state='normal')
            elif event == "progress":
                self.update_progress(current, total)
            elif event == "completed":
                self.update_status("输入完成！")
                self.start_btn.config(state='normal')
                self.pause_btn.config(state='disabled')
                self.resume_btn.config(state='disabled')
                self.stop_btn.config(state='disabled')
                messagebox.showinfo("完成", "文本输入已完成！")
            elif event == "stopped":
                self.update_status("已停止")
                self.start_btn.config(state='normal')
                self.pause_btn.config(state='disabled')
                self.resume_btn.config(state='disabled')
                self.stop_btn.config(state='disabled')
                
        self.root.after(0, update)
        
    def on_error_callback(self, error_msg):
        """错误回调处理"""
        def update():
            self.update_status(f"错误：{error_msg}")
            messagebox.showerror("错误", error_msg)
            self.start_btn.config(state='normal')
            self.pause_btn.config(state='disabled')
            self.resume_btn.config(state='disabled')
            self.stop_btn.config(state='disabled')
            
        self.root.after(0, update)
        
    def start_typing(self):
        """开始输入"""
        content = ClipboardMonitor.get_content()
        if not content or len(content.strip()) == 0:
            messagebox.showwarning("警告", "剪贴板为空，请先复制要输入的文本！")
            self.update_status("错误：剪贴板为空")
            return
        
        min_delay = self.min_delay_var.get()
        max_delay = self.max_delay_var.get()
        
        if min_delay >= max_delay:
            messagebox.showwarning("警告", "最小间隔必须小于最大间隔！")
            return
        
        self.typer.set_delay_range(min_delay, max_delay)
        
        start_delay = self.start_delay_var.get() * 1000
        
        self.preview_text.config(state='normal')
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, content)
        self.preview_text.config(state='disabled')
        
        self.typer.start_typing(
            content,
            callback=self.on_typing_callback,
            error_callback=self.on_error_callback,
            start_delay=start_delay
        )
        
    def pause_typing(self):
        """暂停输入"""
        self.typer.pause()
        
    def resume_typing(self):
        """继续输入"""
        self.typer.resume()
        
    def stop_typing(self):
        """停止输入"""
        self.typer.stop()


def main():
    root = tk.Tk()
    app = TypingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
