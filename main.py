import os

os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = (
    "HaveAGoodDayBrather"  # hide support prompt from pygame
)

import requests
from colorama import Style

from src.parser import parse_args
from src.sound_player import SoundPlayer
from src.keyboard import KeyboardController
from src.audio_selector import AudioSelector
from src.pid import mark_current_tab
from src.utils import is_audio
from src.elements import MACOS_DEFAULT_TAB_NAME, YOUTUBE_URL
from src.youtube import find_url_from_yt_title, download_audio_from_yt
from src.system import (
    is_macOS,
    is_supported,
    set_terminal_in_raw_mode,
    restore_terminal_old_mode,
)


def process_yt_objc(args, sound_player):
    yt_objc = args.yt_objc
    try:
        if yt_objc.startswith(YOUTUBE_URL):
            url = yt_objc
        else:
            url = find_url_from_yt_title(yt_objc)
        print(
            f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: downloading.. {url}",
            end="",
            flush=True,
        )
        audio_path = download_audio_from_yt(url)
    except KeyboardInterrupt:
        raise Exception(
            f"\n[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Stop downloading"
        )
    except requests.exceptions.ConnectionError:
        raise Exception(
            f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: No Internet Connection"
        )

    sound_player.play_file(audio_path)

    if not args.saving_audio and args.repeat_times == 0:
        os.remove(os.path.join(os.getcwd(), audio_path))


def process_single_audio_file(args, sound_player):
    if not is_audio(args.file_path):
        raise Exception(
            f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Only MP3, M4A, WAVE supported"
        )

    sound_player.play_file(args.file_path)


def process_directory(args, sound_player):
    selector = AudioSelector(
        max_audio_files=args.max_audio_files,
        allow_duplicate=args.allow_duplicate,
    )
    audio_files = selector.select(args.dir_path)
    if not audio_files:
        raise Exception(
            f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Audio not found (only MP3, M4A, WAVE supported)"
        )

    sound_player.play_mutiple_files(audio_files)


def process(args):
    if not is_supported():
        raise Exception(
            f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Not support this system yet! Try using macOS or Windows"
        )

    player = SoundPlayer(repeat_times=args.repeat_times, allow_sleep=args.allow_sleep)
    controller = KeyboardController(player)

    if args.yt_objc:
        process_yt_objc(args, player)

    elif args.file_path:
        process_single_audio_file(args, player)

    elif args.dir_path:
        process_directory(args, player)

    # avoid key code from special chr(Space, Up, Down, ...) appearing on the console
    set_terminal_in_raw_mode()
    controller.keep_alive()


def main():
    try:
        args = parse_args()
        process(args)
    except Exception as e:
        print(e)
    finally:
        if is_macOS():
            # on Windows terminal's tab name will auto restore
            mark_current_tab(MACOS_DEFAULT_TAB_NAME)
        restore_terminal_old_mode()


if __name__ == "__main__":
    main()
