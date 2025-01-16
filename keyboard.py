import random

from pynput.keyboard import Listener

from utils import DEFAULT_TAB_NAME, UP_FRONT_LINE, clear_screen
from pid import get_active_window_pid, mark_current_tab, is_playing_tab, is_playing_window, \
      get_active_window_name


class KeyboardController:
    def __init__(self, sound_player):
        self.__sound_player = sound_player
        self.__current_window_pid = get_active_window_pid()
        self.__current_window_name = get_active_window_name()
        self.__current_playing_tab = 'SoundPlayer (' + str(random.randint(1000, 9999)) + ')'
        mark_current_tab(self.__current_playing_tab)
        self.__listener = None

    def __key_enter(self):
        if self.__sound_player.is_playing():
            self.__sound_player.quit(True)
        self.__listener.stop()
        mark_current_tab(DEFAULT_TAB_NAME)
        print(UP_FRONT_LINE, end='')

    def __key_right(self):
        self.__sound_player.play_next_audio()

    def __key_left(self):
        self.__sound_player.play_previous_audio()

    def __key_space(self):
       self.__sound_player.pause_and_resume()

    def __key_s(self):
        self.__sound_player.shuffel_audio_files()

    def __key_c(self):
        clear_screen()

    def __key_r(self):
        if self.__sound_player.get_num_audio_files() > 1:
            self.__sound_player.remove_current_audio()
        else:
            self.__key_enter()

    def __handle_key_event(self, key):
        if is_playing_window(self.__current_window_pid):
            if is_playing_tab(self.__current_window_name, self.__current_playing_tab):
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
        with Listener(on_press=self.__handle_key_event) as self.__listener:
            self.__listener.join()
