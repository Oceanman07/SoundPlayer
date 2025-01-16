# import psutil
import subprocess

from utils import is_macOS, is_Windows


if is_macOS():
    import Quartz

elif is_Windows():
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL('user32', use_last_error=True)
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]

def __get_macOS_window_pid():
    macOS_windows_info = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for window in macOS_windows_info:
        if window.get('kCGWindowLayer') == 0:  
            # the active window is listed first (following by order)
            return window.get('kCGWindowOwnerPID', 'NotFoundBro')

def __get_macOS_window_name():
    macOS_windows_info = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for window in macOS_windows_info:
        if window.get('kCGWindowLayer') == 0:
            # the active window is listed first (following by order)
            return window.get('kCGWindowOwnerName', 'NotFoundBro')

def __get_Windows_window_pid():
    hwnd = user32.GetForegroundWindow()  # Get the window handle of the active window
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))  # Get the PID of the window
    return pid.value if pid.value else 'NotFoundBro'

def get_active_window_pid():
    if is_macOS():
        return __get_macOS_window_pid()
    elif is_Windows():
        return __get_Windows_window_pid()

def get_active_window_name():
    if is_macOS():
        return __get_macOS_window_name()
        
def is_playing_window(current_window_pid):
    current_process = get_active_window_pid()
    return current_process == current_window_pid

def mark_current_tab(tab_name):
    if is_macOS():
        subprocess.call(f'printf "\033]0;{tab_name}\007"', shell=True)

def __get_terminal_tab_name(terminal_name):
    if is_macOS():
        return subprocess.check_output(f"""osascript -e 'tell application "{terminal_name}" to get name of front window'""", shell=True).decode().strip()

def is_playing_tab(terminal_name, tab_name):
    if is_macOS():
        current_tab = __get_terminal_tab_name(terminal_name)
        return tab_name == current_tab
