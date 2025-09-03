#!/usr/bin/env python3

import yaml, os, yt_dlp
from mpd import MPDClient


config = yaml.load(open('config.yaml', 'r+').read(), Loader=yaml.Loader)

def download_playlist(name, link):
    ytdl = yt_dlp.YoutubeDL({
        'verbose' : True,
        #'directory_path' : name,
        'extract_audio' : True,
        'embed_thumbnail' : True,
        'embed_metadata' : True,
        'format' : 'bestaudio/best',
        'postprocessors' : [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': '192',
            }],
        'audio_format' : 'mp3',
        'ignoreerrors' : True,
        'download_archive' : 'archive.txt',
        'yes_playlist' : True,
        'no_warnings' : True,
        'geo_bypass' : True,
        'skip_unavailable_fragments' : True
        })
    ytdl.download(link) 
    return None

def make_m3u(path):
    tracks = ['#EXTM3U\n']
    out = open('tracklist.m3u', 'w+')
    directory = os.fsencode(path)
    for file in os.listdir(directory):
        filename = os.fsdecode(file)
        if not filename.endswith('.txt'):
            tracks.append(filename + '\n')
    out.writelines(tracks)
    out.close()


def update_q(name, port):
    client = MPDClient()
    client.connect('localhost', port)
    
    #set consume shuffle off
    client.consume(0)
    client.repeat(1)
    client.random(1)

     # Get currently playing song
    current_song = client.currentsong()
    current_id = current_song.get("id")

    # Remove everything but the current song
    if current_id:
        queue = client.playlistid()
        for song in queue:
            if song["id"] != current_id:
                client.deleteid(song["id"])
    

    client.load('tracklist')

    #MAKE SURE IS PLAYING AAAA
    client.play()
    client.disconnect()

for station in config['stations']:
    name = station['name']
    link = station['playlist']
    port = int(station['port'])
    os.chdir(f"/srv/radio/data/{name}/music")
    download_playlist(name, link)
    os.chdir(f"/srv/radio/data/{name}/playlists")
    make_m3u(f"/srv/radio/data/{name}/music")
    #connect to mpd client
    update_q(name, port)



