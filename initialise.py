#!/usr/bin/env python3

import yaml, os, subprocess

config = yaml.load(open('config.yaml', 'r+').read(), Loader=yaml.Loader)
mpd_pass = config['mpd_pass']

icecast_cfg = open('icecast_template.xml', 'r+').read()

#generate the auth part of icecast.xml
icecast_cfg += """\n
    <authentication>
        <source-password>{mpd_pass}</source-password>
        <relay-password>{mpd_pass}</relay-password>
        
        <admin-user>{admin_name}</admin-user>
        <admin-password>{admin_pass}</admin-password>
    </authentication>

""".format(mpd_pass=mpd_pass, admin_name=config['icecast']['admin_name'], admin_pass=config['icecast']['admin_pass'])


# create the appropriate directories
def create_mpd_dirs(name, conf_out):
    paths = [
        f"/srv/radio/data/{name}",
        f"/srv/radio/data/{name}/music",
        f"/srv/radio/data/{name}/playlists"
    ]
    files = [
       # f"/srv/radio/data/{name}/db",
       # f"/srv/radio/data/{name}/state",
       # f"/srv/radio/data/{name}/sticker.sql"
    ]
    config_path = f"/srv/radio/data/{name}/mpd.conf"
    for path in paths:
        os.makedirs(path, exist_ok=True)
        os.chmod(path, 0o777)
    for file in files:
        open(file, 'a').close()
        os.chmod(file, 0o777)
    with open(config_path, 'w+') as c:
        c.write(conf_out)
    c.close()
    return 0


i=0
for station in config['stations']:
    #create mpd configs
    output = """
music_directory     "/srv/radio/data/{name}/music"
playlist_directory  "/srv/radio/data/{name}/playlists"
db_file             "/srv/radio/data/{name}/db"
state_file          "/srv/radio/data/{name}/state"
sticker_file        "/srv/radio/data/{name}/sticker.sql"
log_file            "/srv/radio/data/{name}/mpd.log"
bind_to_address "127.0.0.1"
port "{port}"

audio_output {{
    type        "shout"
    name        "{name}"
    host        "localhost"
    port        "8123"
    mount       "/{name}.mp3"
    user        "source"
    password    "{mpd_pass}"
    #encoding    "mp3"
    encoder     "lame"

# Set either quality or bit rate
   quality     "3.0"
    #bitrate     "128"
    format      "44100:16:2"
# Optional Parameters
   description "{desc}"
   genre       "{genre}"
    always_on "yes"
}}

# Need this so that mpd still works if icecast is not running
audio_output {{
    type "null"
    name "fake out"
}}
""".format(port=station['port'],
           name=station['name'],
           mpd_pass=mpd_pass,
           desc=station['desc'],
           genre=station['genre'])
    #write the files 
    create_mpd_dirs(station['name'], output)
    
    # appending to the icecast file
    icecast_cfg += """\n
   <mount>
    <mount-name>/{name}.mp3</mount-name>
    <password>{mpd_pass}</password>
    <stream-name>{name}</stream-name>
    <stream-description>{desc}</stream-description>
    <public>1</public>
  </mount>
""".format(name=station['name'],
           mpd_pass=mpd_pass,
           desc=station['desc'])


#write out the icecast file
icecast_cfg += '\n </icecast>'

with open('icecast.xml', 'w+') as f:
    f.write(icecast_cfg)
f.close()

subprocess.Popen(["icecast","-c","icecast.xml"], start_new_session=True)

