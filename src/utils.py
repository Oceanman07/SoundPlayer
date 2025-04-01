import os
import random
import subprocess

from tinytag import TinyTag
from colorama import Style

from .system import is_macOS, is_Windows
from .elements import AudioType

class AudioSelector:
    def __init__(self, max_audio_files, allow_duplicate):
        self.__max_audio_files = max_audio_files
        self.__allow_duplicate = allow_duplicate

    def __select_random_audio_files(self, current_audio_files):
        if self.__allow_duplicate:
            audio_files = random.choices(current_audio_files, k=self.__max_audio_files)
            return audio_files
        else:
            random.shuffle(current_audio_files)
            non_repeated_audio_files = list(set(current_audio_files))
            return non_repeated_audio_files[:self.__max_audio_files]

    def select(self, dir_path):
        if os.path.isfile(dir_path):
            raise Exception(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: {dir_path} is not directory')
        if not os.path.exists(dir_path):
            raise Exception(f'[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: {dir_path} does not exist')

        audio_files = filter(is_audio, os.listdir(dir_path))
        audio_file_paths = list(map(lambda audio_file: os.path.join(dir_path, audio_file), audio_files))
        return self.__select_random_audio_files(audio_file_paths)

class SystemUtils:
    @staticmethod
    def execute_shell_command(command):
        subprocess.call(command, shell=True)
        return None

    @staticmethod
    def execute_shell_command_with_output(command):
        return subprocess.check_output(command, shell=True).decode()

    @staticmethod
    def sleep():
        if is_macOS():
            SystemUtils.execute_shell_command('pmset sleepnow')
        elif is_Windows():
            SystemUtils.execute_shell_command('shutdown.exe -s -t 00')

    @staticmethod
    def clear_screen():
        if is_macOS():
            SystemUtils.execute_shell_command('clear')
        elif is_Windows():
            SystemUtils.execute_shell_command('cls')

def _get_macOS_terminal_columns():
    columns_num = SystemUtils.execute_shell_command_with_output('tput cols').strip()
    return int(columns_num)

def _get_Windows_terminal_columns():
    content = SystemUtils.execute_shell_command_with_output('mode con').split() 
    columns_num_position = content.index('Columns:') + 1 
    columns_num = content[columns_num_position]
    return int(columns_num)

def _get_terminal_columns():
    if is_macOS():
        return _get_macOS_terminal_columns()
    elif is_Windows():
        return _get_Windows_terminal_columns()

def get_fit_terminal_columns():
    terminal_columns = _get_terminal_columns()
    # For example: \r\033[K in printing makes the timing info have more chrs
    # and dont fit the terminal culumns
    _CHRS_COLOR_NUM = 22 # 5 (Fore.BLACK) + 5 (Fore.RESET) + 4 (Style.BRIGHT) + 8 (Style.RESET_ALL)x2
    # to make sure audio name just reach the verge of terminal (dont break line)
    return terminal_columns - _CHRS_COLOR_NUM

def _get_file_extension(file_path):
    return os.path.splitext(os.path.basename(file_path))[-1]

def is_audio(path):
    file_ext = _get_file_extension(path)
    return file_ext in (AudioType.MP3, AudioType.WAVE, AudioType.M4A)

def _get_audio_length(audio_path):
    audio_info = TinyTag.get(audio_path)
    return audio_info.duration

def get_audio_length(audio):
    audio_length = _get_audio_length(audio)

    string_length = str(audio_length).split('.')
    first_demical = int(string_length[1][0])

    if first_demical < 5:
        return round(audio_length) + 1
    return round(audio_length) 

def _format_seconds(seconds):
    return f'00:{str(seconds).zfill(2)}'

def _format_minutes(seconds):
    minute = seconds // 60
    second = seconds % 60
    return f'{str(minute).zfill(2)}:{str(second).zfill(2)}'

def _format_hours(seconds):
    hour = seconds // 3600
    leftover_seconds = seconds % 3600
    minute = leftover_seconds // 60
    second = leftover_seconds % 60
    return f'{str(hour).zfill(2)}:{str(minute).zfill(2)}:{str(second).zfill(2)}'

def convert_seconds(seconds):
    if seconds < 60:
        return _format_seconds(seconds)
    elif seconds < 3600:
        return _format_minutes(seconds)
    else:
        return _format_hours(seconds)
