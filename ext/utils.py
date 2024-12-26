import os
import re
import logging
import subprocess

import yt_dlp
import requests
from mutagen.mp3 import MP3

logger = logging.getLogger('yt_dlp')
logger.setLevel(logging.CRITICAL)

LINE_FLUST = '\r\033[K'
UP_FRONT_LINE = '\033[F'

def download_audio_from_yt(url):
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [
            {
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }
        ],
        'logger': logger
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info_dict = ydl.extract_info(url, download=False)
        title = info_dict.get('title', 'N/A')
    
    outtmpl = os.path.join(os.getcwd(), title)
    ydl_opts['outtmpl'] = outtmpl

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return outtmpl + '.mp3'

def find_url_from_yt_title(url_or_title):
    query = 'https://www.youtube.com/results?search_query=' + '+'.join(url_or_title.split())

    response = requests.get(query)
    content = re.search(pattern=r'"videoId":".*?"', string=str(response.content))

    id = str(content.group()).replace('"', '').split(':')[1]
    return f'https://www.youtube.com/watch?v={id}'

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

def get_terminal_columns():
    columns = subprocess.check_output('tput cols', shell=True).decode().strip()
    return int(columns)
