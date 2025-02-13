import subprocess

from .system import is_macOS, is_Windows


if is_macOS():
    import Quartz

elif is_Windows():
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.windll.user32
    user32.GetForegroundWindow.restype = wintypes.HWND
    user32.GetWindowThreadProcessId.restype = wintypes.DWORD
    user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]


def _get_macOS_window_pid():
    macOS_windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for window in macOS_windows:
        if window.get('kCGWindowLayer') == 0:  
            # the active window is listed first (following by order)
            return window.get('kCGWindowOwnerPID', 'NotFoundBro')

def _get_macOS_window_name():
    macOS_windows = Quartz.CGWindowListCopyWindowInfo(
        Quartz.kCGWindowListOptionOnScreenOnly, Quartz.kCGNullWindowID
    )
    for window in macOS_windows:
        if window.get('kCGWindowLayer') == 0:
            # the active window is listed first (following by order)
            return window.get('kCGWindowOwnerName', 'NotFoundBro')

def _get_Windows_window_pid():
    hwnd = user32.GetForegroundWindow()  # Get the window handle of the active window
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))  # Get the PID of the window
    return pid.value if pid.value else 'NotFoundBro'

def get_active_window_pid():
    if is_macOS():
        return _get_macOS_window_pid()
    elif is_Windows():
        return _get_Windows_window_pid()
        
def is_playing_window(current_window_pid):
    current_process = get_active_window_pid()
    return current_process == current_window_pid

def mark_current_tab(tab_name):
    if is_macOS():
        subprocess.call(f'printf "\033]0;{tab_name}\007"', shell=True)
    elif is_Windows():
        ctypes.windll.kernel32.SetConsoleTitleW(tab_name)

def _get_terminal_tab_name():
    if is_macOS():
        terminal_name = _get_macOS_window_name()
        tab_name = subprocess.check_output(f"""osascript -e 'tell application "{terminal_name}" to get name of front window'""", shell=True).decode()
    elif is_Windows():
        buffer = ctypes.create_unicode_buffer(1024)
        ctypes.windll.kernel32.GetConsoleTitleW(buffer, len(buffer))
        tab_name = buffer.value
        del buffer
    return tab_name.strip()

def is_playing_tab(tab_name):
    current_tab = _get_terminal_tab_name()
    return tab_name in current_tab
