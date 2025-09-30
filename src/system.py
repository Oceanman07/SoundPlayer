import sys
import platform


_MACOS = "Darwin"
_WINDOWS = "Windows"
_CURRENT_SYSTEM = platform.system()


def is_macOS():
    return _CURRENT_SYSTEM == _MACOS


def is_Windows():
    return _CURRENT_SYSTEM == _WINDOWS


def is_supported():
    return is_macOS() or is_Windows()


if is_macOS():
    import tty
    import termios

    MACOS_TERMINAL_CURRENT_MODE = termios.tcgetattr(sys.stdin)

elif is_Windows():
    import ctypes

    kernel32 = ctypes.windll.kernel32

    STD_INPUT_HANDLE = -10
    hStdin = kernel32.GetStdHandle(STD_INPUT_HANDLE)

    WINDOWS_TERMINAL_CURRENT_MODE = ctypes.c_uint()
    kernel32.GetConsoleMode(hStdin, ctypes.byref(WINDOWS_TERMINAL_CURRENT_MODE))


def _set_macOS_terminal_in_raw_mode():
    tty.setraw(sys.stdin.fileno())


def _set_Windows_terminal_in_row_mode():
    ENABLE_LINE_INPUT = 0x0002  # Disable to read input immediately
    ENABLE_ECHO_INPUT = (
        0x0004  # Disable to prevent characters from showing up automatically
    )
    ENABLE_PROCESSED_INPUT = 0x0001  # Disable to prevent processing special keys
    raw_mode = WINDOWS_TERMINAL_CURRENT_MODE.value & ~(
        ENABLE_LINE_INPUT | ENABLE_ECHO_INPUT | ENABLE_PROCESSED_INPUT
    )
    kernel32.SetConsoleMode(hStdin, raw_mode)


def set_terminal_in_raw_mode():
    if is_macOS():
        _set_macOS_terminal_in_raw_mode()
    elif is_Windows():
        _set_Windows_terminal_in_row_mode()


def _restore_macOS_terminal_old_mode():
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, MACOS_TERMINAL_CURRENT_MODE)


def _restore_Windows_terminal_old_mode():
    kernel32.SetConsoleMode(hStdin, WINDOWS_TERMINAL_CURRENT_MODE.value)


def restore_terminal_old_mode():
    if is_macOS():
        _restore_macOS_terminal_old_mode()
    elif is_Windows():
        _restore_Windows_terminal_old_mode()
