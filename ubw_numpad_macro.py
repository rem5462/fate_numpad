import ctypes
import winsound
from ctypes import wintypes


user32 = ctypes.WinDLL("user32", use_last_error=True)
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

WH_KEYBOARD_LL = 13
WM_KEYDOWN = 0x0100
WM_KEYUP = 0x0101
WM_SYSKEYDOWN = 0x0104
WM_SYSKEYUP = 0x0105

VK_ESCAPE = 0x1B

INPUT_KEYBOARD = 1
KEYEVENTF_KEYUP = 0x0002
KEYEVENTF_UNICODE = 0x0004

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
    0x49: "Numpad9",
}

LINE_SCAN_CODES = [0x4F, 0x50, 0x51, 0x4B, 0x4C, 0x4D, 0x47, 0x48, 0x49]
ALL_SCAN_CODE = 0x52

QUOTE_SETS = [
    {
        "name": "Unlimited Blade Works chant",
        "lines": [
            "I am the bone of my sword.",
            "Steel is my body and fire is my blood.",
            "I have created over a thousand blades.",
            "Unknown to death,Nor known to life.",
            "Have withstood pain to create many weapons",
            "Yet, those hands shall never hold anything.",
            "So as I pray, Unlimited Blade Works.",
        ],
    },
    {
        "name": "Fate classic short quotes",
        "lines": [
            "Are you my Master?",
            "People die if they are killed.",
            "Just because you're correct doesn't mean you're right.",
            "The Archer class really is made up of archers!",
            "Excalibur!",
            "Trace on.",
            "I ask of you. Are you my Master?",
        ],
    },
    {
        "name": "Servant and command phrases",
        "lines": [
            "Saber.",
            "Archer.",
            "Lancer.",
            "Rider.",
            "Caster.",
            "Assassin.",
            "Berserker.",
            "By my Command Spell.",
            "The Holy Grail War begins.",
        ],
    },
]

INPUT_MODES = {
    "1": {
        "name": "single lines plus all",
        "description": "Numpad1-9 input one line; Numpad0 inputs all lines.",
        "line_keys": True,
        "all_key": True,
    },
    "2": {
        "name": "single lines only",
        "description": "Numpad1-9 input one line.",
        "line_keys": True,
        "all_key": False,
    },
    "3": {
        "name": "all only",
        "description": "Numpad0 inputs all lines.",
        "line_keys": False,
        "all_key": True,
    },
}

active_macros_by_scan_code = {}
active_quote_set_name = ""
active_input_mode = None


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


INPUT_UNION._anonymous_ = ("ki",)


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
kernel32.GetModuleHandleW.argtypes = [wintypes.LPCWSTR]
kernel32.GetModuleHandleW.restype = wintypes.HMODULE

hook_handle = None
typing_macro = False


def raise_if_zero(result, function_name):
    if not result:
        raise ctypes.WinError(ctypes.get_last_error())
    return result


def send_text(text):
    global typing_macro
    typing_macro = True
    try:
        events = []
        for char in text:
            code = ord(char)
            events.append(
                INPUT(
                    type=INPUT_KEYBOARD,
                    union=INPUT_UNION(
                        ki=KEYBDINPUT(
                            wVk=0,
                            wScan=code,
                            dwFlags=KEYEVENTF_UNICODE,
                            time=0,
                            dwExtraInfo=None,
                        )
                    ),
                )
            )
            events.append(
                INPUT(
                    type=INPUT_KEYBOARD,
                    union=INPUT_UNION(
                        ki=KEYBDINPUT(
                            wVk=0,
                            wScan=code,
                            dwFlags=KEYEVENTF_UNICODE | KEYEVENTF_KEYUP,
                            time=0,
                            dwExtraInfo=None,
                        )
                    ),
                )
            )

        array_type = INPUT * len(events)
        sent = user32.SendInput(len(events), array_type(*events), ctypes.sizeof(INPUT))
        if sent != len(events):
            raise ctypes.WinError(ctypes.get_last_error())
        return True
    finally:
        typing_macro = False


def send_macro_text(text):
    try:
        if send_text(text):
            beep_success()
    except OSError as error:
        print(f"Macro input failed: {error}")


def beep_success():
    winsound.Beep(1200, 80)


def uninstall_hook():
    global hook_handle
    if hook_handle:
        user32.UnhookWindowsHookEx(hook_handle)
        hook_handle = None


def hook_callback(n_code, w_param, l_param):
    if n_code < 0 or typing_macro:
        return user32.CallNextHookEx(hook_handle, n_code, w_param, l_param)

    event = ctypes.cast(l_param, ctypes.POINTER(KBDLLHOOKSTRUCT)).contents
    is_down = w_param in (WM_KEYDOWN, WM_SYSKEYDOWN)
    is_up = w_param in (WM_KEYUP, WM_SYSKEYUP)

    if event.vkCode == VK_ESCAPE and is_down:
        print("Esc pressed. Exiting...")
        uninstall_hook()
        user32.PostQuitMessage(0)
        return 1

    is_numpad_macro = event.scanCode in active_macros_by_scan_code and not (
        event.flags & LLKHF_EXTENDED
    )
    if is_numpad_macro and (is_down or is_up):
        if is_down:
            send_macro_text(active_macros_by_scan_code[event.scanCode])
        return 1

    return user32.CallNextHookEx(hook_handle, n_code, w_param, l_param)


def prompt_number(prompt, valid_keys):
    valid = set(valid_keys)
    while True:
        choice = input(prompt).strip()
        if choice in valid:
            return choice
        print(f"Please enter one of: {', '.join(valid_keys)}")


def choose_quote_set():
    print("Choose quote set:")
    for index, quote_set in enumerate(QUOTE_SETS, start=1):
        print(f"  {index}. {quote_set['name']}")
    choice = prompt_number("> ", [str(i) for i in range(1, len(QUOTE_SETS) + 1)])
    return QUOTE_SETS[int(choice) - 1]


def choose_input_mode():
    print()
    print("Choose input mode:")
    for key, mode in INPUT_MODES.items():
        print(f"  {key}. {mode['description']}")
    choice = prompt_number("> ", list(INPUT_MODES.keys()))
    return INPUT_MODES[choice]


def configure_macros(quote_set, input_mode):
    global active_macros_by_scan_code, active_quote_set_name, active_input_mode
    active_quote_set_name = quote_set["name"]
    active_input_mode = input_mode
    active_macros_by_scan_code = {}

    if input_mode["line_keys"]:
        for scan_code, line in zip(LINE_SCAN_CODES, quote_set["lines"]):
            active_macros_by_scan_code[scan_code] = line

    if input_mode["all_key"]:
        active_macros_by_scan_code[ALL_SCAN_CODE] = "\n".join(quote_set["lines"])


def print_active_bindings():
    print()
    print(f"Quote set: {active_quote_set_name}")
    print(f"Input mode: {active_input_mode['description']}")
    print("Active bindings:")
    for scan_code, text in active_macros_by_scan_code.items():
        preview = text.replace("\n", " / ")
        print(f"  {NUMPAD_SCAN_TO_LABEL[scan_code]}: {preview}")
    print()
    print("Main keyboard number keys are ignored.")
    print("Press Esc in any focused window to stop this macro.")


def main():
    global hook_handle
    if ctypes.sizeof(INPUT) < ctypes.sizeof(MOUSEINPUT) + ctypes.sizeof(wintypes.DWORD):
        raise RuntimeError(f"Unexpected INPUT size: {ctypes.sizeof(INPUT)}")

    quote_set = choose_quote_set()
    input_mode = choose_input_mode()
    configure_macros(quote_set, input_mode)

    callback_ref = LowLevelKeyboardProc(hook_callback)
    module_handle = kernel32.GetModuleHandleW(None)
    hook_handle = user32.SetWindowsHookExW(
        WH_KEYBOARD_LL, callback_ref, module_handle, 0
    )
    raise_if_zero(hook_handle, "SetWindowsHookExW")

    print_active_bindings()

    message = wintypes.MSG()
    while user32.GetMessageW(ctypes.byref(message), None, 0, 0) != 0:
        user32.TranslateMessage(ctypes.byref(message))
        user32.DispatchMessageW(ctypes.byref(message))

    uninstall_hook()


if __name__ == "__main__":
    main()
