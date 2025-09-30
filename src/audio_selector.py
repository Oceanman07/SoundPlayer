import os
import random

from colorama import Style

from .utils import is_audio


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
            return non_repeated_audio_files[: self.__max_audio_files]

    def select(self, dir_path):
        if os.path.isfile(dir_path):
            raise Exception(
                f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: {dir_path} is not directory"
            )
        if not os.path.exists(dir_path):
            raise Exception(
                f"[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: {dir_path} does not exist"
            )

        audio_files = filter(is_audio, os.listdir(dir_path))
        audio_file_paths = list(
            map(lambda audio_file: os.path.join(dir_path, audio_file), audio_files)
        )
        return self.__select_random_audio_files(audio_file_paths)
