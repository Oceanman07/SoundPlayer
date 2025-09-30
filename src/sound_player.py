import os
import io
import random
import threading

import pygame
from colorama import Fore, Style

from .system import is_Windows
from .elements import RANGE_SPACE_TO_AUDIO_NAME, LINE_FLUST, FORE_BLACK
from .utils import (
    SystemUtils,
    get_fit_terminal_columns,
    convert_seconds,
    get_audio_length,
)


class SoundManager:
    def __init__(self):
        pygame.mixer.init()
        self.__is_paused = False

    @staticmethod
    def _load_audio_into_memory(audio):
        with open(audio, "rb") as f:
            audio_data = f.read()
        return io.BytesIO(audio_data)

    def play_sound(self, audio):
        # in Windows, the audio file will be locked when mixer loads it
        # load the audio file into memory so when playing Youtube audio mode, it can be deleted without effecting
        audio = audio if not is_Windows() else self._load_audio_into_memory(audio)
        pygame.mixer.music.load(audio)
        pygame.mixer.music.play()

    def is_paused(self):
        return self.__is_paused

    def reset_pausing(self):
        self.__is_paused = False

    def pause(self):
        self.__is_paused = True
        pygame.mixer.music.pause()

    def unpause(self):
        self.__is_paused = False
        pygame.mixer.music.unpause()

    def quit_mixer(self):
        pygame.mixer.quit()


class SoundPlayer(SoundManager):
    def __init__(self, repeat_times, allow_sleep):
        super().__init__()
        self.__repeat_times = repeat_times
        self.__allow_sleep = allow_sleep
        self.__audio_files = []
        self.__is_playing = True
        self.__play_next_audio_timer = None
        self.__load_timing_timer = None
        self.__repeat_timer = None
        self.__quit_timer = None
        self.__is_waiting_for_repeating = False
        self.__is_final_song = False
        self.__current_audio_path = (
            ""  # only playing a single audio file or yt audio file using this var
        )
        self.__current_audio_name = ""
        self.__current_audio_position = 0
        self.__current_audio_length = 0
        self.__current_playing_time = 0
        self.__the_rest_of_current_audio_length = 0
        self.__fit_terminal_columns = get_fit_terminal_columns()

    @property
    def audio_files_num(self):
        return len(self.__audio_files)

    @property
    def current_audio_position(self):
        return self.__current_audio_position

    @property
    def current_audio_name(self):
        return self.__current_audio_name

    def is_playing(self):
        return self.__is_playing

    def __update_play_time(self):
        self.__the_rest_of_current_audio_length = (
            self.__the_rest_of_current_audio_length - 1
        )
        self.__current_playing_time = self.__current_playing_time + 1

    def __print_timing_info(self, is_pausing=False):
        if not is_pausing:
            logger = f"{LINE_FLUST}{FORE_BLACK}{(convert_seconds(self.__current_playing_time))}/{convert_seconds(self.__current_audio_length)}{Style.BRIGHT}{Fore.RESET} {self.__current_audio_name}{Style.RESET_ALL}"
        else:
            blank_space_from_pausing_to_audio_name = (
                RANGE_SPACE_TO_AUDIO_NAME - len("pause")
            ) * " "
            logger = f"{LINE_FLUST}{Style.BRIGHT}{Fore.RESET}Pause{Style.RESET_ALL}{FORE_BLACK}{blank_space_from_pausing_to_audio_name}{self.__current_audio_name}"

        print(logger, end="", flush=True)

    def __load_timing(self):
        if self.is_paused():
            self.__print_timing_info(is_pausing=True)
        else:
            self.__update_play_time()
            self.__print_timing_info()

        self.__load_timing_timer = threading.Timer(
            interval=1, function=self.__load_timing
        )
        self.__load_timing_timer.start()

    def __set_current_audio_name(self, audio_path):
        audio_name = os.path.basename(audio_path)
        if len(audio_name) >= self.__fit_terminal_columns:
            self.__current_audio_name = (
                audio_name[: self.__fit_terminal_columns] + "..."
            )
        else:
            self.__current_audio_name = audio_name

    def __init_new_info_audio_track(self, audio_path):
        self.__current_audio_path = audio_path
        self.__current_audio_length = self.__the_rest_of_current_audio_length = (
            get_audio_length(audio_path)
        )
        self.__set_current_audio_name(audio_path)

    def __trigger_play_next_audio_timer(self, interval):
        self.__play_next_audio_timer = threading.Timer(
            interval=interval, function=self.play_next_audio
        )
        self.__play_next_audio_timer.start()

    def __trigger_quit_timer(self, interval):
        self.__quit_timer = threading.Timer(interval=interval, function=self.quit)
        self.__quit_timer.start()

    def __repeat(self):
        self.__reset_current_track()
        self.__repeat_times -= 1

        if self.__audio_files:
            self.__current_audio_position = 0
            auto_play_next_audio = False if self.audio_files_num == 1 else True
            self.play_file(
                self.__audio_files[self.__current_audio_position], auto_play_next_audio
            )
        else:
            self.play_file(self.__current_audio_path)

    def __trigger_repeat_timer(self, interval):
        self.__repeat_timer = threading.Timer(interval=interval, function=self.__repeat)
        self.__repeat_timer.start()

    def play_file(self, audio_path, auto_play_next_audio=False):
        self.__init_new_info_audio_track(audio_path)
        self.play_sound(audio_path)
        self.__load_timing()
        if auto_play_next_audio:
            self.__trigger_play_next_audio_timer(self.__current_audio_length)
        else:
            if self.__repeat_times > 0:
                self.__is_waiting_for_repeating = True
                self.__trigger_repeat_timer(self.__current_audio_length)
            else:
                self.__is_final_song = True
                self.__trigger_quit_timer(self.__current_audio_length)

    def play_mutiple_files(self, audio_files):
        self.__audio_files = audio_files
        auto_play_next_audio = False if self.audio_files_num == 1 else True
        self.play_file(
            self.__audio_files[self.__current_audio_position], auto_play_next_audio
        )

    @staticmethod
    def _cancel_timer(timer):
        if timer is not None:
            if timer.is_alive():
                timer.cancel()
                timer = None

    def __reset_current_track(self):
        self.reset_pausing()

        self.__current_audio_name = ""
        self.__current_audio_length = 0
        self.__current_playing_time = 0
        self.__the_rest_of_current_audio_length = 0

        self._cancel_timer(self.__play_next_audio_timer)
        self._cancel_timer(self.__load_timing_timer)
        self._cancel_timer(self.__repeat_timer)
        self._cancel_timer(self.__quit_timer)

    def play_next_audio(self):
        if self.__current_audio_position + 1 < self.audio_files_num:
            self.__is_waiting_for_repeating = False
            self.__reset_current_track()

            self.__current_audio_position = self.__current_audio_position + 1
            next_song = self.__audio_files[self.__current_audio_position]

            if self.__current_audio_position + 1 == self.audio_files_num:
                # play the final audio then quit
                self.play_file(next_song, auto_play_next_audio=False)
            else:
                self.play_file(next_song, auto_play_next_audio=True)

    def play_previous_audio(self):
        if self.__current_audio_position > 0:
            self.__is_final_song = False
            self.__reset_current_track()

            self.__current_audio_position = self.__current_audio_position - 1
            previous_song = self.__audio_files[self.__current_audio_position]

            self.play_file(previous_song, auto_play_next_audio=True)

    def pause_and_resume(self):
        if not self.is_paused():
            self.pause()
            self.__print_timing_info(is_pausing=True)
            self._cancel_timer(self.__play_next_audio_timer)
            self._cancel_timer(self.__quit_timer)
            self._cancel_timer(self.__repeat_timer)
        else:
            self.unpause()
            self.__print_timing_info()
            if self.__is_final_song:
                self.__trigger_quit_timer(self.__the_rest_of_current_audio_length)
            elif self.__is_waiting_for_repeating:
                self.__trigger_repeat_timer(self.__the_rest_of_current_audio_length)
            else:
                self.__trigger_play_next_audio_timer(
                    self.__the_rest_of_current_audio_length
                )

    def shuffel_audio_files(self):
        random.shuffle(self.__audio_files)

    def remove_current_audio(self):
        self.__audio_files.remove(self.__audio_files[self.__current_audio_position])
        self.__current_audio_position = self.__current_audio_position - 1
        self.play_next_audio()

    def quit(self, signal_from_keyboard=False):
        if not signal_from_keyboard:
            print(
                f"{LINE_FLUST}[{Style.BRIGHT}SoundPlayer{Style.RESET_ALL}]: Press 'enter' to quit",
                end="",
            )

        self.__is_playing = False
        self.__reset_current_track()
        self.quit_mixer()

        if self.__allow_sleep:
            SystemUtils.sleep()
