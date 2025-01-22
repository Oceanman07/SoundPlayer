import os
import random
import subprocess

from tinytag import TinyTag

from .system import is_macOS, is_Windows

DEFAULT_TAB_NAME = '-zsh'
RANGE_SPACE_TO_AUDIO_NAME = 12 # mainly playing audio so '00:01/03:03 Audio_name.mp3' is fine

LINE_FLUST = '\r\033[K'
UP_FRONT_LINE = '\033[F'


def __get_terminal_columns():
    if is_macOS():
        columns = subprocess.check_output('tput cols', shell=True).decode().strip()
    return int(columns)

TERMINAL_COLUMNS = __get_terminal_columns()
# For example: \r\033[K in printing makes the timing info have more chrs 
# and dont fit the terminal culumns
CHRS_COLOR_NUM = 18 # 5 (Fore.BLACK) + 5 (Fore.RESET) + 4 (Style.BRIGHT) + 4 (Style.RESET_ALL)
# to make sure audio name just reach the verge of terminal (dont break line)
FIT_TERMINAL_COLUMNS = TERMINAL_COLUMNS - CHRS_COLOR_NUM

class AudioSelector:
    def __init__(self, max_audio_files, allow_repeats):
        self.__max_audio_files = max_audio_files
        self.__allow_repeats = allow_repeats

    def __select_random_audio_files(self, current_audio_files):
        if self.__allow_repeats:
            audio_files = random.choices(current_audio_files, k=self.__max_audio_files)
            return audio_files
        else:
            random.shuffle(current_audio_files)
            non_repeated_audio_files = list(set(current_audio_files))
                    
            return non_repeated_audio_files[:self.__max_audio_files]

    def select(self, dir_path):
        current_audio_files = []
        for path in os.listdir(dir_path):
            if is_audio(path):
                audio_path = os.path.join(dir_path, path)
                current_audio_files.append(audio_path)

        audio_files = self.__select_random_audio_files(current_audio_files)
        return audio_files
    
class AudioType:
    MP3 = '.mp3'
    WAVE = '.wav'
    M4A = '.m4a'

def __get_file_ext(file_path):
    return os.path.splitext(os.path.basename(file_path))[-1]
 
def is_audio(path):
    file_ext = __get_file_ext(path)
    if file_ext in (AudioType.MP3, AudioType.WAVE, AudioType.M4A):
        return True

def __get_audio_length(audio_path):
    audio_info = TinyTag.get(audio_path)
    return audio_info.duration

def get_audio_length(audio):
    audio_length = __get_audio_length(audio)

    string_length = str(audio_length).split('.')
    first_demical = int(string_length[1][0])

    if first_demical < 5:
        return round(audio_length) + 1
    return round(audio_length) 

def sleep():
    if is_macOS():
        subprocess.call(['pmset', 'sleepnow'])

def clear_screen():
    if is_macOS():
        os.system('clear')
    elif is_Windows():
        os.system('cls')

def __format_seconds(seconds):
    return f'00:{str(seconds).zfill(2)}'

def __format_minutes(seconds):
    minute = seconds // 60
    second = seconds % 60
    return f'{str(minute).zfill(2)}:{str(second).zfill(2)}'

def __format_hours(seconds):
    hour = seconds // 3600
    leftover_seconds = seconds % 3600
    minute = leftover_seconds // 60
    second = leftover_seconds % 60
    return f'{str(hour).zfill(2)}:{str(minute).zfill(2)}:{str(second).zfill(2)}'
    
def convert_seconds(seconds):
    if seconds < 60:
        return __format_seconds(seconds)
    elif seconds < 3600:
        return __format_minutes(seconds)
    else:
        return __format_hours(seconds)
