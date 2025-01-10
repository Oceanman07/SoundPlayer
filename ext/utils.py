import os
import random
import subprocess

from mutagen.mp3 import MP3

LINE_FLUST = '\r\033[K'
UP_FRONT_LINE = '\033[F'


def get_terminal_columns():
    columns = subprocess.check_output('tput cols', shell=True).decode().strip()
    return int(columns)

TERMINAL_COLUMNS = get_terminal_columns()
CHRS_COLOR_NUM = 22 # For example: \r\033[K in printing makes the timing info have more chrs and dont fit the terminal culumns
FITTED_TERMINAL_COLUMNS = TERMINAL_COLUMNS - CHRS_COLOR_NUM

class AudioSelector:
    def __init__(self, max_audio_files, allow_repeats):
        self.max_audio_files = max_audio_files
        self.allow_repeats = allow_repeats

    def __select_random_audio_files(self, current_audio_files):
        if self.allow_repeats:
            audio_files = random.choices(current_audio_files, k=self.max_audio_files)
            return audio_files
        else:
            random.shuffle(current_audio_files)

            non_repeated_audio_files = []
            for audio in current_audio_files:
                if audio not in non_repeated_audio_files:
                    non_repeated_audio_files.append(audio)
                    
            return non_repeated_audio_files[:self.max_audio_files]

    def select(self, dir_path):
        current_audio_files = []
        for path in os.listdir(dir_path):
            if is_mp3(path):
                audio_path = os.path.join(dir_path, path)
                current_audio_files.append(audio_path)

        audio_files = self.__select_random_audio_files(current_audio_files)
        return audio_files

def get_file_ext(file):
    return os.path.splitext(os.path.basename(file))[-1]

def is_mp3(path):
    ext_file = get_file_ext(path)
    if ext_file == '.mp3':
        return True
    
def get_audio_length(audio):
    audio_info = MP3(audio).info
    audio_length = audio_info.length

    string_length = str(audio_length).split('.')
    first_demical = int(string_length[1][0])

    if first_demical < 5:
        return round(audio_length) + 1
    return round(audio_length) 

def sleep():
    subprocess.call(['pmset', 'sleepnow'])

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
