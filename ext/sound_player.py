import os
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
        self.__allow_sleep = allow_sleep
        self.audio_files = []
        self.listener = None
        self.__play_next_audio_timer = None
        self.__load_timing_timer = None
        self.__quit_timer = None
        self.__is_final_song = False
        self.__current_audio_name = ''
        self.__current_audio_position = 0
        self.__current_audio_length = 0
        self.__current_playing_time = 0
        self.__the_rest_of_current_audio_length = 0

    def __update_play_time(self):
        self.__the_rest_of_current_audio_length = self.__the_rest_of_current_audio_length - 1
        self.__current_playing_time = self.__current_playing_time + 1

    def __print_timing_info(self, action):
        if action == 'playing':
            logger = f'{LINE_FLUST}{Fore.BLACK}{(convert_seconds(self.__current_playing_time))}/{convert_seconds(self.__current_audio_length)}{Style.BRIGHT}{Fore.RESET} {self.__current_audio_name}{Style.RESET_ALL}'
        elif action == 'pausing':
            logger = f'{LINE_FLUST}{Style.BRIGHT}{Fore.RESET}Pause{Style.RESET_ALL}{Fore.BLACK}       {self.__current_audio_name}'

        print(logger, end='', flush=True)

    def __load_timing(self):
        if self.is_paused:
            self.__print_timing_info('pausing')
        else:
            self.__update_play_time()
            self.__print_timing_info('playing')

        self.__load_timing_timer = threading.Timer(interval=1, function=self.__load_timing)
        self.__load_timing_timer.start()

    def __set_current_audio_name(self, audio_path):
        audio_name = os.path.basename(audio_path)
        if len(audio_name) >= FITTED_TERMINAL_COLUMNS:
            self.__current_audio_name = audio_name[:FITTED_TERMINAL_COLUMNS] + '...'
        else:
            self.__current_audio_name = audio_name

    def __init_new_info_audio_track(self, audio_path):
        self.__current_audio_length = self.__the_rest_of_current_audio_length = get_audio_length(audio_path)
        self.__set_current_audio_name(audio_path)

    def __trigger_play_next_audio_timer(self, interval):
        self.__play_next_audio_timer = threading.Timer(interval=interval, function=self.play_next_audio)
        self.__play_next_audio_timer.start()
    
    def __trigger_quit_timer(self, interval):
        self.__quit_timer = threading.Timer(interval=interval, function=self.quit)
        self.__quit_timer.start()

    def play_file(self, audio_path, auto_play_next_audio=False):
        self.__init_new_info_audio_track(audio_path)
        self.play_sound(audio_path)
        self.__load_timing()
        if auto_play_next_audio:
            self.__trigger_play_next_audio_timer(self.__current_audio_length)
        else:
            self.__is_final_song = True
            self.__trigger_quit_timer(self.__current_audio_length)

    def play_mutiple_files(self, audio_files):
        self.audio_files = audio_files
        if len(self.audio_files) == 1:
            auto_play_next_audio = False
        else:
            auto_play_next_audio = True
        self.play_file(self.audio_files[self.__current_audio_position], auto_play_next_audio=auto_play_next_audio)

    def __cancel_timer(self, timer):
        if timer is not None:
            if timer.is_alive():
                timer.cancel()
                timer = None 

    def __reset_current_track(self):
        self.is_paused = False

        self.__current_audio_name = ''
        self.__current_audio_length = 0
        self.__current_playing_time = 0
        self.__the_rest_of_current_audio_length = 0
        
        self.__cancel_timer(self.__play_next_audio_timer)
        self.__cancel_timer(self.__load_timing_timer)
        self.__cancel_timer(self.__quit_timer)

    def play_next_audio(self):
        if self.__current_audio_position + 1 < len(self.audio_files):
            self.__reset_current_track()

            self.__current_audio_position = self.__current_audio_position + 1
            next_song = self.audio_files[self.__current_audio_position]
            
            if self.__current_audio_position + 1 == len(self.audio_files):
                # play the final audio then quit
                self.play_file(next_song, auto_play_next_audio=False)
            else:
                self.play_file(next_song, auto_play_next_audio=True)

    def play_previous_audio(self):
        if self.__current_audio_position > 0 and len(self.audio_files) > 1:
            self.__is_final_song = False
            self.__reset_current_track()

            self.__current_audio_position = self.__current_audio_position - 1
            previous_song = self.audio_files[self.__current_audio_position]

            self.play_file(previous_song, auto_play_next_audio=True)

    def pause_and_resume(self):
        if not self.is_paused:
            self.pause()
            self.__cancel_timer(self.__play_next_audio_timer)
            self.__cancel_timer(self.__quit_timer)
            self.__print_timing_info('pausing')
        else:
            self.unpause()
            if self.__is_final_song:
                self.__trigger_quit_timer(self.__the_rest_of_current_audio_length)
            else:
                self.__trigger_play_next_audio_timer(self.__the_rest_of_current_audio_length)
            self.__print_timing_info('playing')

    def shuffel(self):
        random.shuffle(self.audio_files)

    def remove_current_song(self):
        self.audio_files.remove(self.audio_files[self.__current_audio_position])
        self.__current_audio_position = self.__current_audio_position - 1
        self.play_next_audio()

    def quit(self):
        mark_current_tab('-zsh')
        print(UP_FRONT_LINE, end='')

        self.__reset_current_track()
        self.quit_mixer() # quit mixer before stop listener to avoid trace trap 
        self.listener.stop()
        
        if self.__allow_sleep:
            sleep()

class SoundPlayer(SoundControler):
    def __init__(self, allow_sleep):
        super().__init__(allow_sleep)
        self.__current_window_pid = get_active_window_pid()
        self.__current_playing_tab = 'SoundPlayer (' + str(random.randint(1000, 9999)) + ')'
        mark_current_tab(self.__current_playing_tab)

    def __key_enter(self):
        self.quit()

    def __key_s(self):
        self.shuffel()

    def __key_c(self):
        os.system('clear')
        self.__print_timing_info('playing')

    def __key_right(self):
        self.play_next_audio()

    def __key_left(self):
        self.play_previous_audio()

    def __key_space(self):
       self.pause_and_resume()

    def __key_r(self):
        if self.audio_files:
            self.remove_current_song()
        else:
            self.quit()

    def __handle_key_event(self, key):
        if is_playing_window(self.__current_window_pid):
            if is_playing_tab(self.__current_playing_tab):
                string_key = str(key)
                key_methods = {
                    'Key.right': self.__key_right,
                    'Key.left' : self.__key_left,
                    'Key.space': self.__key_space,
                    'Key.enter': self.__key_enter,
                    "'s'"      : self.__key_s,
                    "'c'"      : self.__key_c,
                    "'r'"      : self.__key_r,
                }
                key_handler = key_methods.get(string_key, None)
                if key_handler:
                    key_handler()

        del key

    def keep_alive(self):
        with Listener(on_press=self.__handle_key_event) as self.listener:
            self.listener.join()
