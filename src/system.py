import sys
import tty
import termios
import platform

MACOS = 'Darwin'
WINDOWS = 'Windows'
CURRENT_SYSTEM = platform.system()

def is_macOS():
    return CURRENT_SYSTEM == MACOS

def is_Windows():
    return CURRENT_SYSTEM == WINDOWS

def get_current_terminal_setting():
    return termios.tcgetattr(sys.stdin)

def set_terminal_in_raw_mode():
    tty.setraw(sys.stdin.fileno())

def modify_terminal_settings(settings):
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, settings)
