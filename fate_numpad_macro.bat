@py -3 -x "%~f0" %* & pause & exit /b
import ctypes
import math
import msvcrt
import os
import struct
import sys
import threading
import time
import winsound
from ctypes import wintypes


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
winmm = ctypes.WinDLL("winmm", use_last_error=True)

WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105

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
    0x52: "Numpad0",
    0x4F: "Numpad1",
    0x50: "Numpad2",
    0x51: "Numpad3",
    0x4B: "Numpad4",
    0x4C: "Numpad5",
    0x4D: "Numpad6",
    0x47: "Numpad7",
    0x48: "Numpad8",
}

UBW_LINE_SCAN_CODES = [0x4F, 0x50, 0x51, 0x4B, 0x4C, 0x4D, 0x47]
ALL_SCAN_CODE = 0x52
TOGGLE_LANGUAGE_SCAN_CODE = 0x48
SHORT_FOREIGN_SCAN_CODE = 0x4F
SHORT_CHINESE_SCAN_CODE = 0x50

SHORT_QUOTES = [
    {
        "key": "gilgamesh",
        "name": "金闪闪 / Gilgamesh",
        "ja": "裁きの時だ。世界を裂くは我が乖離剣。受けよ！　『天地乖離す開闢の星（エヌマ・エリシュ）』！！",
        "zh": "审判之时已至。以我这乖离剑撕裂世界。接下吧！『天地乖离开辟之星（Enuma Elish）』！",
        "audio": "gilgamesh_full.wav",
    },
    {
        "key": "mash",
        "name": "玛修 / Mash",
        "ja": "それは全ての疵、全ての怨恨を癒す我らが故郷。顕現せよ！『いまは遥か理想の城』！",
        "zh": "那是治愈所有伤痕、所有怨恨的吾等故乡。显现吧！——《已然遥远的理想之城》！",
        "audio": "mash_full.wav",
    },
    {
        "key": "jeanne",
        "name": "贞德 / Jeanne",
        "ja": "我が旗よ、我が同胞を守りたまえ！『我が神はここにありて』！！",
        "zh": "我的旗帜啊，保护我的同胞吧！“吾主在此”！！",
        "audio": "jeanne_full.wav",
    },
    {
        "key": "artoria",
        "name": "阿尔托莉雅 / Artoria",
        "ja": "星を呑み込む、光の奔流。　受けよ、『約束された勝利の剣（エクスカリバー）』！！",
        "zh": "吞噬星辰吧，光之奔流。　接招吧，『誓约胜利之剑（Excalibur）』",
        "audio": "artoria_full.wav",
    },
    {
        "key": "enkidu",
        "name": "恩奇都 / Enkidu",
        "ja": "今の呼び覚ますは星の息吹。人と共に歩む。故に、――『人よ、神を繋ぎとめよう（エヌマ・エリシュ）』！",
        "zh": "如今所唤醒的乃是星球之吐息。与人类共同前行。因此，――『人啊，系住神明吧（Enuma Elish）』！！",
        "audio": "enkidu_full.wav",
    },
]

UBW_QUOTE = {
    "key": "ubw",
    "name": "Unlimited Blade Works",
    "en_label": "英文",
    "zh_label": "中文",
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

LANGUAGE_LABELS = {
    "ja": "日文",
    "zh": "中文",
    "en": "英文",
}

MENU_ITEMS = SHORT_QUOTES + [UBW_QUOTE]

active_macros_by_scan_code = {}
active_audio_by_scan_code = {}
active_mode = ""
active_language_code = ""
active_subject_name = ""
typing_macro = False
hook_handle = None
beep_wav = None
requested_action = None
audio_lock = threading.Lock()
current_audio_alias = None
audio_generation = 0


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
    _fields_ = [
        ("mi", MOUSEINPUT),
        ("ki", KEYBDINPUT),
        ("hi", HARDWAREINPUT),
    ]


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
kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalLock.restype = ctypes.c_void_p
kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
kernel32.GlobalUnlock.restype = wintypes.BOOL
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE
winmm.mciSendStringW.argtypes = [
    wintypes.LPCWSTR,
    wintypes.LPWSTR,
    wintypes.UINT,
    wintypes.HWND,
]
winmm.mciSendStringW.restype = wintypes.DWORD


def clear_screen():
    os.system("cls")


def resource_path(*parts):
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, *parts)


def read_menu_key(valid_keys):
    valid = set(valid_keys)
    while True:
        key = msvcrt.getwch()
        if key in valid:
            return key


def choose_subject():
    clear_screen()
    print("选择是谁的台词？")
    for index, item in enumerate(MENU_ITEMS, start=1):
        print(f"  {index}. {item['name']}")
    print()
    print("直接按数字选择；按 Esc 退出。")
    key = read_menu_key([str(i) for i in range(1, len(MENU_ITEMS) + 1)] + ["\x1b"])
    if key == "\x1b":
        raise SystemExit
    return MENU_ITEMS[int(key) - 1]


def raise_if_zero(result):
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())
    return result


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
        INPUT(
            INPUT_KEYBOARD,
            INPUT_UNION(ki=KEYBDINPUT(VK_V, 0, KEYEVENTF_KEYUP, 0, None)),
        ),
        INPUT(
            INPUT_KEYBOARD,
            INPUT_UNION(ki=KEYBDINPUT(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0, None)),
        ),
    ]
    array_type = INPUT * len(events)
    sent = user32.SendInput(len(events), array_type(*events), ctypes.sizeof(INPUT))
    if sent != len(events):
        raise ctypes.WinError(ctypes.get_last_error())
    return True


def paste_text_via_clipboard(text):
    previous_text = clipboard_get_text()
    clipboard_set_text(text)
    send_key_combo_ctrl_v()
    time.sleep(0.12)
    if previous_text is not None:
        clipboard_set_text(previous_text)
    return True


def send_text_unicode(text):
    global typing_macro
    events = []
    for char in text:
        code = ord(char)
        events.append(
            INPUT(
                type=INPUT_KEYBOARD,
                union=INPUT_UNION(
                    ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE, 0, None)
                ),
            )
        )
        events.append(
            INPUT(
                type=INPUT_KEYBOARD,
                union=INPUT_UNION(
                    ki=KEYBDINPUT(0, code, KEYEVENTF_UNICODE | KEYEVENTF_KEYUP, 0, None)
                ),
            )
        )

    array_type = INPUT * len(events)
    sent = user32.SendInput(len(events), array_type(*events), ctypes.sizeof(INPUT))
    if sent != len(events):
        raise ctypes.WinError(ctypes.get_last_error())
    return True


def send_text(text):
    global typing_macro
    typing_macro = True
    try:
        try:
            return paste_text_via_clipboard(text)
        except OSError:
            return send_text_unicode(text)
    finally:
        typing_macro = False


def make_beep_wav(frequency=1200, duration_ms=90, volume=0.35, sample_rate=44100):
    sample_count = int(sample_rate * duration_ms / 1000)
    frames = bytearray()
    for i in range(sample_count):
        sample = int(32767 * volume * math.sin(2 * math.pi * frequency * i / sample_rate))
        frames.extend(struct.pack("<h", sample))

    data_size = len(frames)
    header = (
        b"RIFF"
        + struct.pack("<I", 36 + data_size)
        + b"WAVEfmt "
        + struct.pack("<IHHIIHH", 16, 1, 1, sample_rate, sample_rate * 2, 2, 16)
        + b"data"
        + struct.pack("<I", data_size)
    )
    return bytes(header + frames)


def beep_success():
    global beep_wav
    if beep_wav is None:
        beep_wav = make_beep_wav()
    try:
        winsound.PlaySound(beep_wav, winsound.SND_MEMORY)
    except (AttributeError, RuntimeError, OSError):
        try:
            winsound.Beep(1200, 90)
        except (RuntimeError, OSError):
            print("\a", end="", flush=True)


def stop_current_audio():
    try:
        winsound.PlaySound(None, 0)
    except (RuntimeError, OSError):
        pass


def play_audio_async(audio_file):
    stop_current_audio()
    if not audio_file:
        beep_success()
        return
    path = resource_path("audio", audio_file)
    try:
        winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
    except (RuntimeError, OSError) as error:
        print(f"Audio playback failed: {error}")
        beep_success()


def send_macro_text(text, audio_file=None):
    try:
        if send_text(text):
            play_audio_async(audio_file)
    except OSError as error:
        print(f"Macro input failed: {error}")


def toggle_ubw_language():
    global active_language_code
    if active_mode != "ubw":
        return
    active_language_code = "zh" if active_language_code == "en" else "en"
    configure_ubw(active_language_code)
    winsound.Beep(900, 60)
    print(f"UBW 已切换为：{LANGUAGE_LABELS[active_language_code]}")


def uninstall_hook():
    global hook_handle
    if hook_handle:
        user32.UnhookWindowsHookEx(hook_handle)
        hook_handle = None


def hook_callback(n_code, w_param, l_param):
    global requested_action
    if n_code < 0 or typing_macro:
        return user32.CallNextHookEx(hook_handle, n_code, w_param, l_param)

    event = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
    is_down = w_param in (WM_KEYDOWN, WM_SYSKEYDOWN)
    is_up = w_param in (WM_KEYUP, WM_SYSKEYUP)
    is_plain_numpad = not (event.flags & LLKHF_EXTENDED)

    if event.vkCode == VK_ESCAPE and is_down:
        print("Esc pressed. Exiting...")
        requested_action = "exit"
        stop_current_audio()
        uninstall_hook()
        user32.PostQuitMessage(0)
        return 1

    if event.vkCode in (VK_DECIMAL, VK_OEM_PERIOD) and (is_down or is_up):
        if is_down:
            print("Returning to main menu...")
            requested_action = "menu"
            stop_current_audio()
            uninstall_hook()
            user32.PostQuitMessage(0)
        return 1

    if (
        active_mode == "ubw"
        and event.scanCode == TOGGLE_LANGUAGE_SCAN_CODE
        and is_plain_numpad
        and (is_down or is_up)
    ):
        if is_down:
            toggle_ubw_language()
        return 1

    is_macro_key = event.scanCode in active_macros_by_scan_code and is_plain_numpad
    if is_macro_key and (is_down or is_up):
        if is_down:
            send_macro_text(
                active_macros_by_scan_code[event.scanCode],
                active_audio_by_scan_code.get(event.scanCode),
            )
        return 1

    return user32.CallNextHookEx(hook_handle, n_code, w_param, l_param)


def configure_short_quote(item):
    global active_macros_by_scan_code, active_audio_by_scan_code
    global active_mode, active_language_code, active_subject_name
    active_mode = "short"
    active_language_code = ""
    active_subject_name = item["name"]
    active_macros_by_scan_code = {
        SHORT_FOREIGN_SCAN_CODE: item["ja"],
        SHORT_CHINESE_SCAN_CODE: item["zh"],
    }
    active_audio_by_scan_code = {
        SHORT_FOREIGN_SCAN_CODE: item.get("audio"),
        SHORT_CHINESE_SCAN_CODE: item.get("audio"),
    }


def configure_ubw(language_code):
    global active_macros_by_scan_code, active_audio_by_scan_code
    global active_mode, active_language_code, active_subject_name
    active_mode = "ubw"
    active_language_code = language_code
    active_subject_name = UBW_QUOTE["name"]
    lines = UBW_QUOTE[language_code]
    active_macros_by_scan_code = {
        scan_code: line for scan_code, line in zip(UBW_LINE_SCAN_CODES, lines)
    }
    active_macros_by_scan_code[ALL_SCAN_CODE] = "\n".join(lines)
    active_audio_by_scan_code = {ALL_SCAN_CODE: "ubw_full.wav"}


def configure_selection(item):
    if item["key"] == "ubw":
        configure_ubw("en")
    else:
        configure_short_quote(item)


def print_bindings():
    clear_screen()
    print(f"当前台词：{active_subject_name}")
    if active_mode == "ubw":
        print(f"当前语言：{LANGUAGE_LABELS[active_language_code]}")
    print()
    if active_mode == "ubw":
        print("绑定：")
        for scan_code in UBW_LINE_SCAN_CODES:
            print(f"  {NUMPAD_SCAN_TO_LABEL[scan_code]}: {active_macros_by_scan_code[scan_code]}")
        print(f"  Numpad0: 一键输出全部")
        print(f"  Numpad0 音频: 播放完整 UBW 咏唱")
        print(f"  Numpad8: 切换英文/中文版本")
    else:
        print("绑定：")
        print(f"  Numpad1（日文）: {active_macros_by_scan_code[SHORT_FOREIGN_SCAN_CODE]}")
        print(f"  Numpad2（中文）: {active_macros_by_scan_code[SHORT_CHINESE_SCAN_CODE]}")
        print("  音频：Numpad1/2 都播放对应日文宝具语音")
    print()
    print("只响应小键盘数字；主键盘数字不会触发。")
    print("输出方式：剪贴板粘贴优先，失败后回退到 Unicode 输入。")
    print("如果目标窗口是管理员权限启动的，请右键本 bat 以管理员身份运行。")
    print("短台词输入成功后播放宝具音频；无音频时播放短滴声。")
    print("按 . 返回主菜单。")
    print("按 Esc 退出。")


def run_macro_until_action():
    global hook_handle
    callback_ref = LowLevelKeyboardProc(hook_callback)
    module_handle = kernel32.GetModuleHandleW(None)
    hook_handle = user32.SetWindowsHookExW(
        WH_KEYBOARD_LL, callback_ref, module_handle, 0
    )
    raise_if_zero(hook_handle)

    print_bindings()

    message = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(message), None, 0, 0) != 0:
        user32.TranslateMessage(ctypes.byref(message))
        user32.DispatchMessageW(ctypes.byref(message))

    uninstall_hook()


def main():
    global requested_action
    if ctypes.sizeof(INPUT) < ctypes.sizeof(MOUSEINPUT) + ctypes.sizeof(wintypes.DWORD):
        raise RuntimeError(f"Unexpected INPUT size: {ctypes.sizeof(INPUT)}")

    while True:
        requested_action = None
        stop_current_audio()
        item = choose_subject()
        configure_selection(item)
        run_macro_until_action()
        if requested_action != "menu":
            stop_current_audio()
            break


if __name__ == "__main__":
    main()
