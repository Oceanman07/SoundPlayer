import os

import psutil

from .utils import SystemUtils
from .system import is_macOS, is_Windows

if is_macOS():
    import Quartz

elif is_Windows():
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetWindowThreadProcessId.argtypes = [
        wintypes.HWND,
        ctypes.POINTER(wintypes.DWORD),
    ]


def _get_macOS_window_pid():
    macOS_windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for window in macOS_windows:
        if window.get("kCGWindowLayer") == 0:
            # the active window is listed first (following by order)
            return window.get("kCGWindowOwnerPID", "NotFoundBro")


def _get_macOS_window_name():
    macOS_windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for window in macOS_windows:
        if window.get("kCGWindowLayer") == 0:
            # the active window is listed first (following by order)
            return window.get("kCGWindowOwnerName", "NotFoundBro")


def _get_Windows_window_pid():
    hwnd = user32.GetForegroundWindow()  # Get the window handle of the active window
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(
        hwnd, ctypes.byref(pid)
    )  # Get the PID of the window
    return pid.value if pid.value else "NotFoundBro"


def get_current_window_pid():
    if is_macOS():
        return _get_macOS_window_pid()
    elif is_Windows():
        return _get_Windows_window_pid()


def is_playing_window(pid):
    current_pid = get_current_window_pid()
    return current_pid == pid


def _mark_macOS_tab(tab_name):
    SystemUtils.execute_shell_command(f'printf "\033]0;{tab_name}\007"')


def _mark_Windows_tab(tab_name):
    ctypes.windll.kernel32.SetConsoleTitleW(tab_name)


def mark_current_tab(tab_name):
    if is_macOS():
        _mark_macOS_tab(tab_name)
    elif is_Windows():
        _mark_Windows_tab(tab_name)


def _get_macOS_terminal_tab_name():
    terminal_name = _get_macOS_window_name()
    tab_name = SystemUtils.execute_shell_command_with_output(
        f"""osascript -e 'tell application "{terminal_name}" to get name of front window'"""
    )
    return tab_name.strip()


def _get_Windows_terminal_tab_name():
    hwnd = user32.GetForegroundWindow()
    length = user32.GetWindowTextLengthW(hwnd) + 1
    buffer = ctypes.create_unicode_buffer(length)
    user32.GetWindowTextW(hwnd, buffer, length)
    return buffer.value


def _get_terminal_tab_name():
    if is_macOS():
        return _get_macOS_terminal_tab_name()
    elif is_Windows():
        return _get_Windows_terminal_tab_name()


def is_playing_tab(tab_name):
    current_tab = _get_terminal_tab_name()
    return tab_name in current_tab


def get_current_tab_pid():
    script_pid = os.getpid()
    tab_pid = psutil.Process(script_pid).parent().pid
    return str(tab_pid)
