from colorama import Fore

from .system import is_macOS


class AudioType:
    MP3 = ".mp3"
    WAVE = ".wav"
    M4A = ".m4a"


class KeyPress:
    RIGHT = "Key.right"
    LEFT = "Key.left"
    SPACE = "Key.space"
    ENTER = "Key.enter"
    S = "'s'"
    C = "'c'"
    R = "'r'"
    P = "'p'"


MACOS_DEFAULT_TAB_NAME = "-zsh"
RANGE_SPACE_TO_AUDIO_NAME = (
    12  # mainly playing audio so "'00:01/03:03 'AudioName.mp3" is fine
)

FORE_BLACK = Fore.BLACK if is_macOS() else Fore.LIGHTBLACK_EX
LINE_FLUST = "\r\033[K"
UP_FRONT_LINE = "\033[F"

YOUTUBE_URL = "https://www.youtube.com/"
