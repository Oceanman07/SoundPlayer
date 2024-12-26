import os
import sys
import random 
import threading

import pygame
from colorama import Fore, Style
from pynput.keyboard import Listener

from .pid import *
from .utils import *

class SoundControler:
    def __init__(self):
        pygame.mixer.init()

    def play_sound(self, audio):
        pygame.mixer.music.load(audio)
        pygame.mixer.music.play()

    def pause(self):
        self.is_paused = True
        pygame.mixer.music.pause()

    def unpause(self):
        self.is_paused = False
        pygame.mixer.music.unpause()

    def quit_mixer(self):
        pygame.mixer.quit()

class SoundManager(SoundControler):
    def __init__(self, max_audio_files, allow_repeats, allow_sleep):
        super().__init__()
        self.max_audio_files = max_audio_files
        self.allow_repeats = allow_repeats
        self.allow_sleep = allow_sleep
        self.audio_files = []
        self.is_paused = False
        self.play_next_song_timer = None
        self.scale_timer = None
        self.current_audio_name = ''
        self.current_audio_position = 0
        self.current_audio_length = 0
        self.current_time_playing = 0
        self.the_rest_of_current_audio_length = 0
        self.terminal_columns = get_terminal_columns()

    def reset_current_track(self):
        self.is_paused = False
        self.current_audio_name = ''
        self.current_audio_length = 0
        self.current_time_playing = 0

    def print_scale_info(self, action):
        if action == 'playing':
            log = f'{LINE_FLUST}{Fore.BLACK}{(convert_seconds(self.current_time_playing))}/{convert_seconds(self.current_audio_length)}{Style.BRIGHT}{Fore.RESET} {self.current_audio_name}{Style.RESET_ALL}'
        elif action == 'pausing':
            log = f'{LINE_FLUST}{Style.BRIGHT}{Fore.RESET}Pause{Style.RESET_ALL}{Fore.BLACK}       {self.current_audio_name}'

        print(log, end='')

    def set_current_audio_name(self, audio_path, color_chrs_num=22):
        audio_name = os.path.basename(audio_path)
        if len(audio_name) >= self.terminal_columns - color_chrs_num:
            self.current_audio_name = audio_name[:self.terminal_columns - color_chrs_num] + '...'
        else:
            self.current_audio_name = audio_name

    def load_scale(self):
        if self.is_paused:
            self.print_scale_info('pausing')
        else:
            self.the_rest_of_current_audio_length = self.the_rest_of_current_audio_length - 1
            self.current_time_playing = self.current_time_playing + 1
            if self.current_time_playing <= self.current_audio_length:
                self.print_scale_info('playing')

        self.scale_timer = threading.Timer(interval=1, function=self.load_scale)
        self.scale_timer.start()

    def trigger_play_next_song_timer(self, interval):
        self.play_next_song_timer = threading.Timer(interval=interval, function=self.play_next_song)
        self.play_next_song_timer.start()

    def play_file(self, audio_path):
        self.reset_current_track()
        self.set_current_audio_name(audio_path)
        self.current_audio_length = self.the_rest_of_current_audio_length = get_audio_length(audio_path)
        self.play_sound(audio_path)
        self.load_scale()
        self.trigger_play_next_song_timer(round(self.current_audio_length))

    def play_files_in_directory(self, dir_path):
        self.load_audio_files_in_directory(dir_path)
        if self.audio_files:
            self.play_file(self.audio_files[self.current_audio_position])
        else:
            mark_current_tab('-zsh')
            sys.exit()

    def select_random_audio_files(self, current_audio_files):
        if self.allow_repeats:
            self.audio_files = random.choices(current_audio_files, k=self.max_audio_files)
        else:
            random.shuffle(current_audio_files)
            audio_files = []
            for audio in current_audio_files:
                if audio not in audio_files:
                    audio_files.append(audio)
            self.audio_files = audio_files[:self.max_audio_files]

    def load_audio_files_in_directory(self, dir_path):
        current_audio_files = []
        for path in os.listdir(dir_path):
            if is_mp3(path):
                audio_path = os.path.join(dir_path, path)
                current_audio_files.append(audio_path)

        self.select_random_audio_files(current_audio_files)

    def play_next_song(self):
        self.current_audio_position = self.current_audio_position + 1

        if self.current_audio_position < len(self.audio_files):
            if self.play_next_song_timer is not None: # cancel the previous timer
                self.play_next_song_timer.cancel() 

            if self.scale_timer is not None:
                self.scale_timer.cancel()

            next_song = self.audio_files[self.current_audio_position]
            self.play_file(next_song)

        else:
            self.quit()

    def play_previous_song(self):
        self.current_audio_position = self.current_audio_position - 1

        if self.current_audio_position >= 0:
            if self.play_next_song_timer is not None: # cancel the previous timer
                self.play_next_song_timer.cancel() 

            if self.scale_timer is not None:
                self.scale_timer.cancel()

            previous_song = self.audio_files[self.current_audio_position]
            self.play_file(previous_song)

        else:
            self.current_audio_position = self.current_audio_position + 1

    def shuffel(self):
        random.shuffle(self.audio_files)

    def remove_current_song(self):
        self.audio_files.remove(self.audio_files[self.current_audio_position])
        self.current_audio_position = self.current_audio_position - 1
        self.play_next_song()

    def quit(self):
        mark_current_tab('-zsh')
        print(UP_FRONT_LINE, end='')

        if self.play_next_song_timer is not None:
            self.play_next_song_timer.cancel()
        if self.scale_timer is not None:
            self.scale_timer.cancel()

        self.listener.stop()
        self.quit_mixer()
        
        if self.allow_sleep:
            sleep()
        else:
            sys.exit()

class SoundPlayer(SoundManager):
    def __init__(self, max_audio_files, allow_repeats, allow_sleep):
        self.current_window_pid = get_active_window_pid()
        self.current_playing_tab = 'SoundPlayer (' + str(random.randint(1000, 9999)) + ')'
        mark_current_tab(self.current_playing_tab)
        super().__init__(max_audio_files, allow_repeats, allow_sleep)
        self.listener = None

    def key_enter(self):
        self.quit()

    def key_s(self):
        self.shuffel()

    def key_c(self):
        os.system('clear')
        self.print_scale_info('playing')

    def key_right(self):
        self.play_next_song()

    def key_left(self):
        self.play_previous_song()

    def key_space(self):
        if not self.is_paused:
            self.pause()
            if self.play_next_song_timer is not None:
                self.play_next_song_timer.cancel()
            self.print_scale_info('pausing')
        else:
            self.unpause()
            self.trigger_play_next_song_timer(round(self.the_rest_of_current_audio_length))
            self.print_scale_info('playing')

    def key_r(self):
        if self.audio_files:
            self.remove_current_song()
        else:
            self.quit()

    def handle_key_event(self, key):
        if is_playing_window(self.current_window_pid):
            if is_playing_tab(self.current_playing_tab):
                string_key = str(key)
                key_methods = {
                    'Key.right': self.key_right,
                    'Key.left' : self.key_left,
                    'Key.space': self.key_space,
                    'Key.enter': self.key_enter,
                    "'s'"      : self.key_s,
                    "'c'"      : self.key_c,
                    "'r'"      : self.key_r,
                }
                key_handler = key_methods.get(string_key, None)
                if key_handler:
                    key_handler()

    def keep_alive(self):
        with Listener(on_press=self.handle_key_event) as self.listener:
            self.listener.join()
