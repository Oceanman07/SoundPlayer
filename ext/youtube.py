import os
import re
import logging

import yt_dlp
import requests

logger = logging.getLogger('yt_dlp')
logger.setLevel(logging.CRITICAL)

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
