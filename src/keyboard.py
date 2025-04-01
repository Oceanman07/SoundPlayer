from pynput.keyboard import Listener, Key, Controller
from colorama import Fore, Style

from .sound_player import SoundPlayer
from .utils import SystemUtils
from .elements import KeyPress, RANGE_SPACE_TO_AUDIO_NAME, UP_FRONT_LINE, LINE_FLUST
from .pid import get_current_window_pid, get_current_tab_pid, mark_current_tab, is_playing_window, is_playing_tab

class KeyboardController:
    def __init__(self, sound_player: SoundPlayer):
        self.__sound_player = sound_player
        self.__keyboard = Controller()
        self.__listener = None
        self.__key_methods = {
            KeyPress.RIGHT: self.__key_right,
            KeyPress.LEFT : self.__key_left,
            KeyPress.SPACE: self.__key_space,
            KeyPress.ENTER: self.__key_enter,
            KeyPress.S    : self.__key_s,
            KeyPress.C    : self.__key_c,
            KeyPress.R    : self.__key_r,
            KeyPress.P    : self.__key_p,
        }
        self.__current_window_pid = get_current_window_pid()
        self.__current_tab_name = 'SoundPlayer - ' + get_current_tab_pid()
        mark_current_tab(self.__current_tab_name)

    def __key_enter(self):
        if self.__sound_player.is_playing():
            self.__sound_player.quit(True)
        self.__stop_listener()
        print(LINE_FLUST, end='')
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
        SystemUtils.sleep()

    def __key_r(self):
        if self.__sound_player.audio_files_num > 1:
            self.__sound_player.remove_current_audio()
        else:
            self.__key_enter()

    def __key_p(self):
        num_audio_files = self.__sound_player.audio_files_num
        if num_audio_files:
            audio_name = self.__sound_player.current_audio_name
            audio_position = self.__sound_player.current_audio_position
            position_info = f'[{audio_position+1}/{num_audio_files}]'
            blank_space_from_info_to_audio_name = (RANGE_SPACE_TO_AUDIO_NAME-len(position_info)) * " "
            print(
                f'{LINE_FLUST}{Fore.RESET}{Style.BRIGHT}{position_info}{blank_space_from_info_to_audio_name}{audio_name}{Style.RESET_ALL}',
                end='',
                flush=True
            )

    def __delete_key_chr_on_terminal(self):
        self.__keyboard.press(Key.backspace)
        self.__keyboard.release(Key.backspace)

    def __stop_listener(self):
        if self.__listener:
            self.__listener.stop()
            self.__listener = None

    @staticmethod
    def _is_char(key):
        try:
            key.char
            return True
        except AttributeError:
            return False

    def __handle_key_event(self, key):
        if not is_playing_window(self.__current_window_pid):
            return
        if not is_playing_tab(self.__current_tab_name):
            return 
        if not self.__sound_player.is_playing():
            self.__key_enter()
            return

        if self._is_char(key):
            self.__delete_key_chr_on_terminal()

        key_handler = self.__key_methods.get(str(key), None)
        if key_handler:
            key_handler()

    def keep_alive(self):
        with Listener(on_press=self.__handle_key_event) as self.__listener:
            self.__listener.join()

