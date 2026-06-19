import ctypes
import math
import os
import struct
import sys
import threading
import time
import tkinter as tk
from ctypes import wintypes
from tkinter import font
import winsound


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
shell32 = ctypes.WinDLL("shell32", use_last_error=True)

WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105
WM_QUIT = 0x0012

VK_ESCAPE = 0x1B
VK_CONTROL = 0x11
VK_DECIMAL = 0x6E
VK_OEM_PERIOD = 0xBE
VK_V = 0x56

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x0002
LLKHF_EXTENDED = 0x01

NUMPAD_SCAN_TO_LABEL = {
    0x52: "Numpad 0",
    0x4F: "Numpad 1",
    0x50: "Numpad 2",
    0x51: "Numpad 3",
    0x4B: "Numpad 4",
    0x4C: "Numpad 5",
    0x4D: "Numpad 6",
    0x47: "Numpad 7",
    0x48: "Numpad 8",
}

UBW_LINE_SCAN_CODES = [0x4F, 0x50, 0x51, 0x4B, 0x4C, 0x4D, 0x47]
ALL_SCAN_CODE = 0x52
TOGGLE_LANGUAGE_SCAN_CODE = 0x48
SHORT_FOREIGN_SCAN_CODE = 0x4F
SHORT_CHINESE_SCAN_CODE = 0x50

SHORT_QUOTES = [
    {
        "key": "gilgamesh",
        "name": "金闪闪",
        "subtitle": "Gilgamesh / Enuma Elish",
        "image": "gilgamesh.png",
        "ja": "裁きの時だ。世界を裂くは我が乖離剣。受けよ！　『天地乖離す開闢の星（エヌマ・エリシュ）』！！",
        "zh": "审判之时已至。以我这乖离剑撕裂世界。接下吧！『天地乖离开辟之星（Enuma Elish）』！",
        "audio": "gilgamesh_full.wav",
    },
    {
        "key": "mash",
        "name": "玛修",
        "subtitle": "Mash / Lord Camelot",
        "image": "mash.png",
        "ja": "それは全ての疵、全ての怨恨を癒す我らが故郷。顕現せよ！『いまは遥か理想の城』！",
        "zh": "那是治愈所有伤痕、所有怨恨的吾等故乡。显现吧！——《已然遥远的理想之城》！",
        "audio": "mash_full.wav",
    },
    {
        "key": "jeanne",
        "name": "贞德",
        "subtitle": "Jeanne / Luminosite Eternelle",
        "image": "jeanne.png",
        "ja": "我が旗よ、我が同胞を守りたまえ！『我が神はここにありて』！！",
        "zh": "我的旗帜啊，保护我的同胞吧！“吾主在此”！！",
        "audio": "jeanne_full.wav",
    },
    {
        "key": "artoria",
        "name": "阿尔托莉雅",
        "subtitle": "Artoria / Excalibur",
        "image": "artoria.png",
        "ja": "星を呑み込む、光の奔流。　受けよ、『約束された勝利の剣（エクスカリバー）』！！",
        "zh": "吞噬星辰吧，光之奔流。　接招吧，『誓约胜利之剑（Excalibur）』",
        "audio": "artoria_full.wav",
    },
    {
        "key": "enkidu",
        "name": "恩奇都",
        "subtitle": "Enkidu / Enuma Elish",
        "image": "enkidu.png",
        "ja": "今の呼び覚ますは星の息吹。人と共に歩む。故に、――『人よ、神を繋ぎとめよう（エヌマ・エリシュ）』！",
        "zh": "如今所唤醒的乃是星球之吐息。与人类共同前行。因此，――『人啊，系住神明吧（Enuma Elish）』！！",
        "audio": "enkidu_full.wav",
    },
]

UBW_QUOTE = {
    "key": "ubw",
    "name": "Unlimited Blade Works",
    "subtitle": "Archer chant",
    "image": "ubw.png",
    "en": [
        "I am the bone of my sword.",
        "Steel is my body and fire is my blood.",
        "I have created over a thousand blades.",
        "Unknown to death,Nor known to life.",
        "Have withstood pain to create many weapons",
        "Yet, those hands shall never hold anything.",
        "So as I pray, Unlimited Blade Works.",
    ],
    "zh": [
        "此身为剑所成。",
        "血潮为铁，心为琉璃。",
        "跨越无数战场而不败。",
        "未曾一次败退，也未曾一次被理解。",
        "此人常孑然一身，醉于剑丘之上。",
        "因此，其生涯毫无意义。",
        "其身，注定由剑所成。",
    ],
}

MENU_ITEMS = SHORT_QUOTES + [UBW_QUOTE]
LANGUAGE_LABELS = {"ja": "日文", "zh": "中文", "en": "英文"}

BG = "#11100e"
PANEL = "#191714"
PANEL_2 = "#22201b"
TEXT = "#f0eadc"
MUTED = "#a99f8d"
ACCENT = "#d2a850"
ACCENT_DARK = "#806734"
RED = "#9b3b35"
GREEN = "#6f9a64"


class KBDLLHOOKSTRUCT(ctypes.Structure):
    _fields_ = [
        ("vkCode", wintypes.DWORD),
        ("scanCode", wintypes.DWORD),
        ("flags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_void_p),
    ]


class KEYBDINPUT(ctypes.Structure):
    _fields_ = [
        ("wVk", wintypes.WORD),
        ("wScan", wintypes.WORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_void_p),
    ]


class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", wintypes.LONG),
        ("dy", wintypes.LONG),
        ("mouseData", wintypes.DWORD),
        ("dwFlags", wintypes.DWORD),
        ("time", wintypes.DWORD),
        ("dwExtraInfo", ctypes.c_void_p),
    ]


class HARDWAREINPUT(ctypes.Structure):
    _fields_ = [
        ("uMsg", wintypes.DWORD),
        ("wParamL", wintypes.WORD),
        ("wParamH", wintypes.WORD),
    ]


class INPUT_UNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT), ("ki", KEYBDINPUT), ("hi", HARDWAREINPUT)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("union", INPUT_UNION)]


LowLevelKeyboardProc = ctypes.WINFUNCTYPE(
    wintypes.LPARAM, ctypes.c_int, wintypes.WPARAM, wintypes.LPARAM
)

user32.SetWindowsHookExW.argtypes = [
    ctypes.c_int,
    LowLevelKeyboardProc,
    wintypes.HINSTANCE,
    wintypes.DWORD,
]
user32.SetWindowsHookExW.restype = wintypes.HHOOK
user32.CallNextHookEx.argtypes = [
    wintypes.HHOOK,
    ctypes.c_int,
    wintypes.WPARAM,
    wintypes.LPARAM,
]
user32.CallNextHookEx.restype = wintypes.LPARAM
user32.UnhookWindowsHookEx.argtypes = [wintypes.HHOOK]
user32.UnhookWindowsHookEx.restype = wintypes.BOOL
user32.PostQuitMessage.argtypes = [ctypes.c_int]
user32.PostThreadMessageW.argtypes = [
    wintypes.DWORD,
    wintypes.UINT,
    wintypes.WPARAM,
    wintypes.LPARAM,
]
user32.SendInput.argtypes = [wintypes.UINT, ctypes.POINTER(INPUT), ctypes.c_int]
user32.SendInput.restype = wintypes.UINT
user32.OpenClipboard.argtypes = [wintypes.HWND]
user32.OpenClipboard.restype = wintypes.BOOL
user32.CloseClipboard.argtypes = []
user32.CloseClipboard.restype = wintypes.BOOL
user32.EmptyClipboard.argtypes = []
user32.EmptyClipboard.restype = wintypes.BOOL
user32.GetClipboardData.argtypes = [wintypes.UINT]
user32.GetClipboardData.restype = wintypes.HANDLE
user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
user32.SetClipboardData.restype = wintypes.HANDLE
kernel32.GetCurrentThreadId.restype = wintypes.DWORD
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE

APP = None
HOOK_HANDLE = None
HOOK_THREAD_ID = None
CALLBACK_REF = None


def resource_path(*parts):
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, *parts)


def raise_if_zero(result):
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())
    return result


def stop_current_audio():
    try:
        winsound.PlaySound(None, 0)
    except (RuntimeError, OSError):
        pass


def make_beep_wav(frequency=1200, duration_ms=90, volume=0.35, sample_rate=44100):
    sample_count = int(sample_rate * duration_ms / 1000)
    frames = bytearray()
    for i in range(sample_count):
        sample = int(32767 * volume * math.sin(2 * math.pi * frequency * i / sample_rate))
        frames.extend(struct.pack("<h", sample))
    data_size = len(frames)
    return (
        b"RIFF"
        + struct.pack("<I", 36 + data_size)
        + b"WAVEfmt "
        + struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16)
        + b"data"
        + struct.pack("<I", data_size)
        + bytes(frames)
    )


def beep_success():
    try:
        winsound.PlaySound(make_beep_wav(), winsound.SND_MEMORY)
    except (AttributeError, RuntimeError, OSError):
        try:
            winsound.Beep(1200, 90)
        except (RuntimeError, OSError):
            pass


def play_audio(audio_file):
    stop_current_audio()
    if not audio_file:
        beep_success()
        return
    path = resource_path("audio", audio_file)
    try:
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (RuntimeError, OSError):
        beep_success()


def clipboard_get_text():
    if not user32.OpenClipboard(None):
        return None
    try:
        handle = user32.GetClipboardData(CF_UNICODETEXT)
        if not handle:
            return None
        pointer = kernel32.GlobalLock(handle)
        if not pointer:
            return None
        try:
            return ctypes.wstring_at(pointer)
        finally:
            kernel32.GlobalUnlock(handle)
    finally:
        user32.CloseClipboard()


def clipboard_set_text(text):
    data = (text + "\0").encode("utf-16-le")
    handle = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(data))
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    pointer = kernel32.GlobalLock(handle)
    if not pointer:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        ctypes.memmove(pointer, data, len(data))
    finally:
        kernel32.GlobalUnlock(handle)
    if not user32.OpenClipboard(None):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        raise_if_zero(user32.EmptyClipboard())
        raise_if_zero(user32.SetClipboardData(CF_UNICODETEXT, handle))
    finally:
        user32.CloseClipboard()


def send_key_combo_ctrl_v():
    events = [
        INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(VK_CONTROL, 0, 0, 0, None))),
        INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(VK_V, 0, 0, 0, None))),
        INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(VK_V, 0, KEYEVENTF_KEYUP, 0, None))),
        INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0, None))),
    ]
    array_type = INPUT * len(events)
    sent = user32.SendInput(len(events), array_type(*events), ctypes.sizeof(INPUT))
    if sent != len(events):
        raise ctypes.WinError(ctypes.get_last_error())
    return True


def send_text_unicode(text):
    events = []
    for char in text:
        code = ord(char)
        events.append(
            INPUT(INPUT_KEYBOARD, INPUT_UNION(ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE, 0, None)))
        )
        events.append(
            INPUT(
                INPUT_KEYBOARD,
                INPUT_UNION(ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, None)),
            )
        )
    array_type = INPUT * len(events)
    sent = user32.SendInput(len(events), array_type(*events), ctypes.sizeof(INPUT))
    if sent != len(events):
        raise ctypes.WinError(ctypes.get_last_error())
    return True


def send_text(text):
    try:
        previous_text = clipboard_get_text()
        clipboard_set_text(text)
        send_key_combo_ctrl_v()
        time.sleep(0.12)
        if previous_text is not None:
            clipboard_set_text(previous_text)
        return True
    except OSError:
        return send_text_unicode(text)


def hook_callback(n_code, w_param, l_param):
    if n_code < 0 or APP is None or APP.sending_text:
        return user32.CallNextHookEx(HOOK_HANDLE, n_code, w_param, l_param)
    event = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
    is_down = w_param in (WM_KEYDOWN, WM_SYSKEYDOWN)
    is_up = w_param in (WM_KEYUP, WM_SYSKEYUP)
    is_plain_numpad = not (event.flags & LLKHF_EXTENDED)

    if event.vkCode == VK_ESCAPE and is_down:
        APP.async_exit()
        return 1

    if APP.has_active_macro() and event.vkCode in (VK_DECIMAL, VK_OEM_PERIOD) and (is_down or is_up):
        if is_down:
            APP.async_back_to_menu()
        return 1

    if (
        APP.active_mode == "ubw"
        and event.scanCode == TOGGLE_LANGUAGE_SCAN_CODE
        and is_plain_numpad
        and (is_down or is_up)
    ):
        if is_down:
            APP.async_toggle_ubw()
        return 1

    if is_plain_numpad and event.scanCode in APP.get_active_scan_codes() and (is_down or is_up):
        if is_down:
            APP.handle_macro_key(event.scanCode)
        return 1

    return user32.CallNextHookEx(HOOK_HANDLE, n_code, w_param, l_param)


def hook_thread_main():
    global HOOK_HANDLE, HOOK_THREAD_ID, CALLBACK_REF
    HOOK_THREAD_ID = kernel32.GetCurrentThreadId()
    CALLBACK_REF = LowLevelKeyboardProc(hook_callback)
    module_handle = kernel32.GetModuleHandleW(None)
    HOOK_HANDLE = user32.SetWindowsHookExW(WH_KEYBOARD_LL, CALLBACK_REF, module_handle, 0)
    raise_if_zero(HOOK_HANDLE)
    message = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(message), None, 0, 0) != 0:
        user32.TranslateMessage(ctypes.byref(message))
        user32.DispatchMessageW(ctypes.byref(message))
    if HOOK_HANDLE:
        user32.UnhookWindowsHookEx(HOOK_HANDLE)
        HOOK_HANDLE = None


class FateMacroApp:
    def __init__(self, root):
        self.root = root
        self.active_macros = {}
        self.active_audio = {}
        self.active_mode = ""
        self.active_language_code = ""
        self.active_subject_name = ""
        self.sending_text = False
        self.lock = threading.Lock()
        self.role_buttons = []
        self.role_images = {}
        self.admin_status = "管理员权限" if bool(shell32.IsUserAnAdmin()) else "普通权限"
        self.configure_window()
        self.build_ui()
        self.show_idle()

    def configure_window(self):
        self.root.title("Fate Numpad Macro")
        self.root.geometry("980x640")
        self.root.minsize(880, 560)
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)

    def build_ui(self):
        self.font_title = font.Font(family="Segoe UI", size=28, weight="bold")
        self.font_h2 = font.Font(family="Segoe UI", size=16, weight="bold")
        self.font_body = font.Font(family="Segoe UI", size=11)
        self.font_small = font.Font(family="Segoe UI", size=9)
        self.font_mono = font.Font(family="Consolas", size=10)

        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        self.sidebar = tk.Frame(self.root, bg=PANEL, width=350)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        self.main = tk.Frame(self.root, bg=BG)
        self.main.grid(row=0, column=1, sticky="nsew", padx=28, pady=26)
        self.main.grid_columnconfigure(0, weight=1)
        self.main.grid_rowconfigure(3, weight=1)

        self.build_sidebar()
        self.build_main()

    def build_sidebar(self):
        tk.Label(
            self.sidebar,
            text="Fate\nNumpad Macro",
            bg=PANEL,
            fg=TEXT,
            justify="left",
            font=self.font_title,
        ).pack(anchor="w", padx=24, pady=(28, 6))
        tk.Label(
            self.sidebar,
            text="选择角色后，小键盘全局触发。",
            bg=PANEL,
            fg=MUTED,
            font=self.font_body,
        ).pack(anchor="w", padx=24, pady=(0, 18))

        self.role_scroll_shell = tk.Frame(self.sidebar, bg=PANEL)
        self.role_scroll_shell.pack(fill="both", expand=True, padx=0, pady=(0, 8))
        self.role_scroll_shell.grid_columnconfigure(0, weight=1)
        self.role_scroll_shell.grid_rowconfigure(0, weight=1)

        self.role_canvas = tk.Canvas(
            self.role_scroll_shell,
            bg=PANEL,
            highlightthickness=0,
            bd=0,
        )
        self.role_canvas.grid(row=0, column=0, sticky="nsew")
        self.role_scrollbar = tk.Scrollbar(
            self.role_scroll_shell,
            orient="vertical",
            command=self.role_canvas.yview,
            bg=PANEL_2,
            troughcolor=PANEL,
            activebackground=ACCENT_DARK,
            relief="flat",
            bd=0,
        )
        self.role_scrollbar.grid(row=0, column=1, sticky="ns")
        self.role_canvas.configure(yscrollcommand=self.role_scrollbar.set)
        self.role_list_frame = tk.Frame(self.role_canvas, bg=PANEL)
        self.role_window = self.role_canvas.create_window(
            (0, 0), window=self.role_list_frame, anchor="nw"
        )
        self.role_list_frame.bind("<Configure>", self.on_role_list_configure)
        self.role_canvas.bind("<Configure>", self.on_role_canvas_configure)
        self.role_canvas.bind("<Enter>", lambda _event: self.bind_mousewheel(self.role_canvas))
        self.role_canvas.bind("<Leave>", self.unbind_mousewheel)

        for index, item in enumerate(MENU_ITEMS, start=1):
            image = self.load_role_image(item)
            btn = tk.Button(
                self.role_list_frame,
                text=f"{index}. {item['name']}\n{item['subtitle']}",
                command=lambda selected=item: self.select_item(selected),
                image=image,
                compound="left" if image else None,
                anchor="w",
                justify="left",
                padx=12,
                pady=9,
                bg=PANEL_2,
                fg=TEXT,
                activebackground="#2b281f",
                activeforeground=ACCENT,
                relief="flat",
                bd=0,
                font=self.font_body,
            )
            btn.pack(fill="x", padx=18, pady=5)
            self.role_buttons.append((item, btn))

        self.admin_label = tk.Label(
            self.sidebar,
            text=f"启动状态：{self.admin_status}",
            bg=PANEL,
            fg=ACCENT if "管理员" in self.admin_status else RED,
            font=self.font_small,
        )
        self.admin_label.pack(anchor="w", padx=24, pady=(0, 4))
        tk.Label(
            self.sidebar,
            text="Esc 退出    . 返回选择",
            bg=PANEL,
            fg=MUTED,
            font=self.font_small,
        ).pack(anchor="w", padx=24, pady=(0, 22))

    def build_main(self):
        self.status_line = tk.Label(
            self.main,
            text="等待选择",
            bg=BG,
            fg=ACCENT,
            font=self.font_small,
        )
        self.status_line.grid(row=0, column=0, sticky="w")

        self.title_label = tk.Label(
            self.main,
            text="选择一个台词组",
            bg=BG,
            fg=TEXT,
            font=self.font_title,
        )
        self.title_label.grid(row=1, column=0, sticky="w", pady=(4, 0))

        self.subtitle_label = tk.Label(
            self.main,
            text="选择后不用保持窗口焦点，小键盘会全局监听。",
            bg=BG,
            fg=MUTED,
            font=self.font_body,
        )
        self.subtitle_label.grid(row=2, column=0, sticky="w", pady=(4, 20))

        self.scroll_shell = tk.Frame(self.main, bg=BG)
        self.scroll_shell.grid(row=3, column=0, sticky="nsew")
        self.scroll_shell.grid_columnconfigure(0, weight=1)
        self.scroll_shell.grid_rowconfigure(0, weight=1)

        self.bindings_canvas = tk.Canvas(
            self.scroll_shell,
            bg=BG,
            highlightthickness=0,
            bd=0,
        )
        self.bindings_canvas.grid(row=0, column=0, sticky="nsew")
        self.bindings_scrollbar = tk.Scrollbar(
            self.scroll_shell,
            orient="vertical",
            command=self.bindings_canvas.yview,
            bg=PANEL_2,
            troughcolor=BG,
            activebackground=ACCENT_DARK,
            relief="flat",
            bd=0,
        )
        self.bindings_scrollbar.grid(row=0, column=1, sticky="ns")
        self.bindings_canvas.configure(yscrollcommand=self.bindings_scrollbar.set)

        self.bindings_frame = tk.Frame(self.bindings_canvas, bg=BG)
        self.bindings_window = self.bindings_canvas.create_window(
            (0, 0), window=self.bindings_frame, anchor="nw"
        )
        self.bindings_frame.bind("<Configure>", self.on_bindings_configure)
        self.bindings_canvas.bind("<Configure>", self.on_canvas_configure)
        self.bindings_canvas.bind("<Enter>", lambda _event: self.bind_mousewheel(self.bindings_canvas))
        self.bindings_canvas.bind("<Leave>", self.unbind_mousewheel)

        self.footer = tk.Frame(self.main, bg=BG)
        self.footer.grid(row=4, column=0, sticky="ew", pady=(18, 0))
        self.back_button = tk.Button(
            self.footer,
            text="返回选择",
            command=self.back_to_menu,
            bg=PANEL_2,
            fg=TEXT,
            activebackground="#2b281f",
            activeforeground=ACCENT,
            relief="flat",
            bd=0,
            padx=18,
            pady=9,
            font=self.font_body,
        )
        self.back_button.pack(side="left")
        self.stop_button = tk.Button(
            self.footer,
            text="停止音频",
            command=stop_current_audio,
            bg="#2a1b18",
            fg=TEXT,
            activebackground="#3a211d",
            activeforeground=ACCENT,
            relief="flat",
            bd=0,
            padx=18,
            pady=9,
            font=self.font_body,
        )
        self.stop_button.pack(side="left", padx=(10, 0))

    def set_selected_button(self, selected_key):
        for item, btn in self.role_buttons:
            if item["key"] == selected_key:
                btn.configure(bg=ACCENT_DARK, fg="#fff6d7")
            else:
                btn.configure(bg=PANEL_2, fg=TEXT)

    def load_role_image(self, item):
        image_name = item.get("image")
        if not image_name:
            return None
        cached = self.role_images.get(image_name)
        if cached:
            return cached
        try:
            image = tk.PhotoImage(file=resource_path("images", image_name)).subsample(2, 2)
        except tk.TclError:
            return None
        self.role_images[image_name] = image
        return image

    def on_bindings_configure(self, _event=None):
        self.bindings_canvas.configure(scrollregion=self.bindings_canvas.bbox("all"))

    def on_canvas_configure(self, event):
        self.bindings_canvas.itemconfigure(self.bindings_window, width=event.width)

    def on_role_list_configure(self, _event=None):
        self.role_canvas.configure(scrollregion=self.role_canvas.bbox("all"))

    def on_role_canvas_configure(self, event):
        self.role_canvas.itemconfigure(self.role_window, width=event.width)

    def bind_mousewheel(self, canvas):
        self.active_scroll_canvas = canvas
        self.root.bind_all("<MouseWheel>", self.on_mousewheel)

    def unbind_mousewheel(self, _event=None):
        self.root.unbind_all("<MouseWheel>")

    def on_mousewheel(self, event):
        canvas = getattr(self, "active_scroll_canvas", self.bindings_canvas)
        canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def clear_bindings_frame(self):
        for child in self.bindings_frame.winfo_children():
            child.destroy()
        self.bindings_canvas.yview_moveto(0)

    def show_idle(self):
        self.set_selected_button(None)
        self.title_label.configure(text="选择一个台词组")
        self.subtitle_label.configure(text="左侧选择角色；触发时只响应小键盘，不覆盖主键盘数字。")
        self.status_line.configure(text="未启用宏", fg=MUTED)
        self.clear_bindings_frame()
        self.render_hint(
            "运行方式",
            "选择角色后窗口可以放到后台。小键盘触发会先粘贴文字，再播放对应音频。新的音频会打断旧音频。",
        )

    def render_hint(self, heading, body):
        panel = tk.Frame(self.bindings_frame, bg=PANEL, padx=22, pady=20)
        panel.pack(fill="x", pady=(0, 12))
        tk.Label(panel, text=heading, bg=PANEL, fg=TEXT, font=self.font_h2).pack(anchor="w")
        tk.Label(
            panel,
            text=body,
            bg=PANEL,
            fg=MUTED,
            wraplength=560,
            justify="left",
            font=self.font_body,
        ).pack(anchor="w", pady=(8, 0))

    def render_binding(self, key_label, language, text, audio_label=""):
        row = tk.Frame(self.bindings_frame, bg=PANEL, padx=18, pady=14)
        row.pack(fill="x", pady=5)
        row.grid_columnconfigure(1, weight=1)
        tk.Label(row, text=key_label, width=10, bg=PANEL, fg=ACCENT, font=self.font_h2).grid(
            row=0, column=0, sticky="nw"
        )
        tk.Label(row, text=language, bg=PANEL, fg=TEXT, font=self.font_body).grid(
            row=0, column=1, sticky="w"
        )
        tk.Label(
            row,
            text=text,
            bg=PANEL,
            fg=MUTED,
            wraplength=560,
            justify="left",
            font=self.font_body,
        ).grid(row=1, column=1, sticky="w", pady=(4, 0))
        if audio_label:
            tk.Label(row, text=audio_label, bg=PANEL, fg=GREEN, font=self.font_small).grid(
                row=2, column=1, sticky="w", pady=(6, 0)
            )

    def select_item(self, item):
        self.set_selected_button(item["key"])
        if item["key"] == "ubw":
            self.configure_ubw("en")
        else:
            self.configure_short_quote(item)
        self.render_active()

    def configure_short_quote(self, item):
        with self.lock:
            self.active_mode = "short"
            self.active_language_code = ""
            self.active_subject_name = item["name"]
            self.active_macros = {
                SHORT_FOREIGN_SCAN_CODE: item["ja"],
                SHORT_CHINESE_SCAN_CODE: item["zh"],
            }
            self.active_audio = {
                SHORT_FOREIGN_SCAN_CODE: item["audio"],
                SHORT_CHINESE_SCAN_CODE: item["audio"],
            }

    def configure_ubw(self, language_code):
        with self.lock:
            self.active_mode = "ubw"
            self.active_language_code = language_code
            self.active_subject_name = UBW_QUOTE["name"]
            lines = UBW_QUOTE[language_code]
            self.active_macros = {
                scan_code: line for scan_code, line in zip(UBW_LINE_SCAN_CODES, lines)
            }
            self.active_macros[ALL_SCAN_CODE] = "\n".join(lines)
            self.active_audio = {ALL_SCAN_CODE: "ubw_full.wav"}

    def render_active(self):
        self.clear_bindings_frame()
        if self.active_mode == "ubw":
            label = LANGUAGE_LABELS[self.active_language_code]
            self.title_label.configure(text="Unlimited Blade Works")
            self.subtitle_label.configure(text=f"当前版本：{label}。Numpad 8 切换中英文。")
            self.status_line.configure(text="UBW 宏已启用", fg=ACCENT)
            for scan_code in UBW_LINE_SCAN_CODES:
                self.render_binding(
                    NUMPAD_SCAN_TO_LABEL[scan_code],
                    f"{label}逐句",
                    self.active_macros[scan_code],
                )
            self.render_binding(
                "Numpad 0",
                "一键全部",
                self.active_macros[ALL_SCAN_CODE],
                "播放完整 UBW 咏唱",
            )
            self.render_binding("Numpad 8", "切换版本", "英文 / 中文", "")
        elif self.active_mode == "short":
            self.title_label.configure(text=self.active_subject_name)
            self.subtitle_label.configure(text="Numpad 1 输出日文；Numpad 2 输出中文。两者都会播放同一条宝具音频。")
            self.status_line.configure(text="宝具台词宏已启用", fg=ACCENT)
            self.render_binding(
                "Numpad 1",
                "日文",
                self.active_macros[SHORT_FOREIGN_SCAN_CODE],
                "播放宝具语音",
            )
            self.render_binding(
                "Numpad 2",
                "中文",
                self.active_macros[SHORT_CHINESE_SCAN_CODE],
                "播放宝具语音",
            )

    def get_active_scan_codes(self):
        with self.lock:
            return set(self.active_macros.keys())

    def has_active_macro(self):
        with self.lock:
            return bool(self.active_macros)

    def handle_macro_key(self, scan_code):
        with self.lock:
            text = self.active_macros.get(scan_code)
            audio = self.active_audio.get(scan_code)
        if not text:
            return
        try:
            self.sending_text = True
            if send_text(text):
                play_audio(audio)
                self.safe_status(f"已触发 {NUMPAD_SCAN_TO_LABEL.get(scan_code, scan_code)}", ACCENT)
        except OSError as error:
            self.safe_status(f"输入失败：{error}", RED)
        finally:
            self.sending_text = False

    def async_toggle_ubw(self):
        self.root.after(0, self.toggle_ubw_language)

    def toggle_ubw_language(self):
        if self.active_mode != "ubw":
            return
        next_language = "zh" if self.active_language_code == "en" else "en"
        self.configure_ubw(next_language)
        self.render_active()
        self.status_line.configure(text=f"UBW 已切换为 {LANGUAGE_LABELS[next_language]}", fg=ACCENT)
        beep_success()

    def async_back_to_menu(self):
        self.root.after(0, self.back_to_menu)

    def back_to_menu(self):
        stop_current_audio()
        with self.lock:
            self.active_macros = {}
            self.active_audio = {}
            self.active_mode = ""
            self.active_language_code = ""
            self.active_subject_name = ""
        self.show_idle()

    def async_exit(self):
        self.root.after(0, self.shutdown)

    def safe_status(self, text, color):
        self.root.after(0, lambda: self.status_line.configure(text=text, fg=color))

    def shutdown(self):
        stop_current_audio()
        if HOOK_THREAD_ID:
            user32.PostThreadMessageW(HOOK_THREAD_ID, WM_QUIT, 0, 0)
        self.root.destroy()


def main():
    global APP
    if ctypes.sizeof(INPUT) < ctypes.sizeof(MOUSEINPUT) + ctypes.sizeof(wintypes.DWORD):
        raise RuntimeError(f"Unexpected INPUT size: {ctypes.sizeof(INPUT)}")
    root = tk.Tk()
    APP = FateMacroApp(root)
    threading.Thread(target=hook_thread_main, daemon=True).start()
    root.mainloop()


if __name__ == "__main__":
    main()
