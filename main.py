import os
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "HaveAGoodDayBrather" # hide support prompt from pygame
import argparse
import requests

from colorama import Style

from src.sound_player import SoundPlayer
from src.keyboard import KeyboardController
from src.system import is_supported, is_macOS, set_terminal_in_raw_mode, restore_terminal_old_mode
from src.pid import mark_current_tab
from src.utils import AudioSelector, is_audio
from src.elements import MACOS_DEFAULT_TAB_NAME, YOUTUBE_URL
from src.youtube import find_url_from_yt_title, download_audio_from_yt


def parse_args():
    parser = argparse.ArgumentParser(
        description=
    '''How to play:\n\
    [key.space]: pause and resume\n\
    [key.right]: play the next audio\n\
    [key.left]: play the previous audio\n\
    [p]: show current audio position\n\
    [s]: shuffel audio positions\n\
    [r]: remove current audio\n\
    [c]: clear screen\n\
    [key.enter]: quit''',
        formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument('-d', '--dir', dest='dir_path', help="Directory path containing audio files")
    parser.add_argument('-f', '--file', dest='file_path', help="Path to a single audio file")
    parser.add_argument('-y', '--yt_objc', dest='yt_objc', help='Title or URL of YouTube audio')
    parser.add_argument('-s', '--save-audio', dest='saving_audio', action='store_true', help='Saving the YouTube audio (default delete)')
    parser.add_argument('-m', '--max-files', dest='max_audio_files', type=int, default=10, help="Maximum number of audio files to play (default: 10)")
    parser.add_argument('-r', '--repeat-times', dest='repeat_times', type=int, default=0, help="Repeat times of playing (it will auto save the audio file if playing with Youtube ojbect")
    parser.add_argument('-dp', '--duplicate', dest='allow_duplicate', action='store_true', help="Allow duplicating audio file")
    parser.add_argument('-l', '--sleep', dest='allow_sleep', action='store_true', help="Allow the machine to sleep after playing the final file")
    
    args = parser.parse_args()
    check_args(args, parser)
    return args

def check_args(args, parser):
    main_args = [args.dir_path, args.file_path, args.yt_objc]

    if not any(main_args):
        parser.error("Either -d/--dir or -f/--file or -y/--yt_objc must be provided")
    if sum([bool(arg) for arg in main_args]) > 1:
        parser.error("Only one of -d/--dir or -f/--file or -y/--yt_objc can be provided")
    if not args.yt_objc and args.saving_audio:
        parser.error("-s/--save-audio only goes with -y/--yt_objc")
    if args.yt_objc and args.allow_duplicate:
        parser.error("-d/--duplicate cannot go with -y/--yt_objc")

def process_yt_objc(args, sound_player):
    yt_objc = args.yt_objc
    try:
        if yt_objc.startswith(YOUTUBE_URL):
            url = yt_objc
        else:
            url = find_url_from_yt_title(yt_objc)
        print(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: downloading.. {url}', end='', flush=True)
        audio_path = download_audio_from_yt(url)
    except KeyboardInterrupt:
        raise Exception(f'\n[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Stop downloading')
    except requests.exceptions.ConnectionError:
        raise Exception(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: No Internet Connection')

    sound_player.play_file(audio_path)

    if not args.saving_audio and args.repeat_times == 0:
        os.remove(os.path.join(os.getcwd(), audio_path))

def process_single_audio_file(args, sound_player):
    if not is_audio(args.file_path):
        raise Exception(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Only MP3, M4A, WAVE supported')

    sound_player.play_file(args.file_path)

def process_directory(args, sound_player):
    selector = AudioSelector(
        max_audio_files=args.max_audio_files,
        allow_duplicate=args.allow_duplicate,
    )
    audio_files = selector.select(args.dir_path)
    if not audio_files:
        raise Exception(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Audio not found (only MP3, M4A, WAVE supported)')

    sound_player.play_mutiple_files(audio_files)

def process(args):
    if not is_supported():
        raise Exception(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Not support this system yet! Try using macOS or Windows')

    player = SoundPlayer(repeat_times=args.repeat_times, allow_sleep=args.allow_sleep)
    controller = KeyboardController(player)

    if args.yt_objc:
        process_yt_objc(args, player)

    elif args.file_path:
        process_single_audio_file(args, player)

    elif args.dir_path:
        process_directory(args, player)

    set_terminal_in_raw_mode() # avoid key code from special chr(Space, Up, Down, ...) appearing on the console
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

if __name__ == '__main__':
    main()
