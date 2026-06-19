# Fate Numpad Macro

Windows keyboard macro for typing Fate noble phantasm lines with the numeric keypad only.

## Run

Double-click `fate_numpad_macro.bat`.

The file is a single `.bat` that contains the Python code inside it. Keep the console window open while using it. Press `Esc` to stop the macro.

## Menu

Choose whose quote it is by pressing the number key directly. There is no second menu.

## Bindings

- Short noble phantasm quotes: `Numpad1` inputs the foreign-language line; `Numpad2` inputs the Chinese line.
- Unlimited Blade Works: `Numpad1-7` input each line; `Numpad0` inputs all lines and plays the full UBW chant; `Numpad8` toggles English/Chinese.

Main keyboard number keys are not handled.
Short noble phantasm macros play the downloaded voice clip after successful text input. Macros without an audio clip play a generated short beep.
Press `.` while a macro is active to return to the main menu. Press `Esc` to exit.

Text output uses clipboard paste first for better compatibility with chat boxes such as Steam. If the target app is running as administrator, run this `.bat` as administrator too.

Voice clips from `audio/` play after text input succeeds. Triggering another audio macro stops the previous audio; returning to the menu also stops playback.
