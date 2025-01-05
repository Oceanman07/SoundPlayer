import os
import sys
import random 
import threading

import pygame
from colorama import Fore, Style
from pynput.keyboard import Listener

from .pid import *
from .utils import *

class SoundManager:
    def __init__(self):
        pygame.mixer.init()
        self.is_paused = False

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

class SoundControler(SoundManager):
    def __init__(self, allow_sleep):
        super().__init__()
        self.allow_sleep = allow_sleep
        self.listener = None
        self.audio_files = []
        self.play_next_audio_timer = None
        self.load_timing_timer = None
        self.quit_timer = None
        self.is_final_song = False
        self.current_audio_name = ''
        self.current_audio_position = 0
        self.current_audio_length = 0
        self.current_playing_time = 0
        self.the_rest_of_current_audio_length = 0

    def update_play_time(self):
        self.the_rest_of_current_audio_length = self.the_rest_of_current_audio_length - 1
        self.current_playing_time = self.current_playing_time + 1

    def print_timing_info(self, action):
        if action == 'playing':
            logger = f'{LINE_FLUST}{Fore.BLACK}{(convert_seconds(self.current_playing_time))}/{convert_seconds(self.current_audio_length)}{Style.BRIGHT}{Fore.RESET} {self.current_audio_name}{Style.RESET_ALL}'
        elif action == 'pausing':
            logger = f'{LINE_FLUST}{Style.BRIGHT}{Fore.RESET}Pause{Style.RESET_ALL}{Fore.BLACK}       {self.current_audio_name}'

        print(logger, end='')

    def load_timing(self):
        if self.is_paused:
            self.print_timing_info('pausing')
        else:
            self.update_play_time()
            if self.current_playing_time <= self.current_audio_length:
                self.print_timing_info('playing')

        self.load_timing_timer = threading.Timer(interval=1, function=self.load_timing)
        self.load_timing_timer.start()

    def set_current_audio_name(self, audio_path):
        audio_name = os.path.basename(audio_path)
        if len(audio_name) >= FITTED_TERMINAL_COLUMNS:
            self.current_audio_name = audio_name[:FITTED_TERMINAL_COLUMNS] + '...'
        else:
            self.current_audio_name = audio_name

    def init_new_info_audio_track(self, audio_path):
        self.current_audio_length = self.the_rest_of_current_audio_length = get_audio_length(audio_path)
        self.set_current_audio_name(audio_path)

    def trigger_play_next_audio_timer(self, interval):
        self.play_next_audio_timer = threading.Timer(interval=interval, function=self.play_next_audio)
        self.play_next_audio_timer.start()
    
    def trigger_quit_timer(self, interval):
        self.quit_timer = threading.Timer(interval=interval, function=self.quit)
        self.quit_timer.start()

    def play_file(self, audio_path, auto_play_next_audio=False):
        self.init_new_info_audio_track(audio_path)
        self.play_sound(audio_path)
        self.load_timing()
        if auto_play_next_audio:
            self.trigger_play_next_audio_timer(self.current_audio_length)
        else:
            self.is_final_song = True
            self.trigger_quit_timer(self.current_audio_length)

    def play_mutiple_files(self, audio_files):
        if audio_files:
            self.audio_files = audio_files
            self.play_file(self.audio_files[self.current_audio_position], auto_play_next_audio=True)
        else:
            self.quit()

    def cancel_timer(self, timer):
        if timer is not None:
            if timer.is_alive():
                timer.cancel()
                timer = None 

    def reset_current_track(self):
        self.is_paused = False
        self.current_audio_name = ''
        self.current_audio_length = 0
        self.current_playing_time = 0
        self.the_rest_of_current_audio_length = 0
        
        self.cancel_timer(self.play_next_audio_timer)
        self.cancel_timer(self.load_timing_timer)
        self.cancel_timer(self.quit_timer)

    def play_next_audio(self):
        if self.current_audio_position + 1 < len(self.audio_files):
            self.reset_current_track()

            self.current_audio_position = self.current_audio_position + 1
            next_song = self.audio_files[self.current_audio_position]
            
            if self.current_audio_position + 1 == len(self.audio_files):
                # play the final audio then quit
                self.play_file(next_song, auto_play_next_audio=False)
            else:
                self.play_file(next_song, auto_play_next_audio=True)

    def play_previous_audio(self):
        if self.current_audio_position >= 0 and len(self.audio_files) != 0:
            self.is_final_song = False
            self.reset_current_track()

            self.current_audio_position = self.current_audio_position - 1
            previous_song = self.audio_files[self.current_audio_position]

            self.play_file(previous_song, auto_play_next_audio=True)

    def shuffel(self):
        random.shuffle(self.audio_files)

    def remove_current_song(self):
        self.audio_files.remove(self.audio_files[self.current_audio_position])
        self.current_audio_position = self.current_audio_position - 1
        self.play_next_audio()

    def quit(self):
        mark_current_tab('-zsh')
        print(UP_FRONT_LINE, end='')

        self.reset_current_track()
        self.quit_mixer() # quit mixer before stop listener to avoid trace trap 
        self.listener.stop()
        
        if self.allow_sleep:
            sleep()
        sys.exit()

class SoundPlayer(SoundControler):
    def __init__(self, allow_sleep):
        self.current_window_pid = get_active_window_pid()
        self.current_playing_tab = 'SoundPlayer (' + str(random.randint(1000, 9999)) + ')'
        mark_current_tab(self.current_playing_tab)

        super().__init__(allow_sleep)

    def key_enter(self):
        self.quit()

    def key_s(self):
        self.shuffel()

    def key_c(self):
        os.system('clear')
        self.print_timing_info('playing')

    def key_right(self):
        self.play_next_audio()

    def key_left(self):
        self.play_previous_audio()

    def key_space(self):
        if not self.is_paused:
            self.pause()
            self.cancel_timer(self.play_next_audio_timer)
            self.cancel_timer(self.quit_timer)
            self.print_timing_info('pausing')
        else:
            self.unpause()
            if self.is_final_song:
                self.trigger_quit_timer(self.the_rest_of_current_audio_length)
            else:
                self.trigger_play_next_audio_timer(self.the_rest_of_current_audio_length)
            self.print_timing_info('playing')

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

                del string_key, key_handler
        del key

    def keep_alive(self):
        with Listener(on_press=self.handle_key_event) as self.listener:
            self.listener.join()
