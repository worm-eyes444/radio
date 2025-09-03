#!/usr/bin/env python3

import yaml, subprocess

config = yaml.load(open('config.yaml', 'r+').read(), Loader=yaml.Loader)


for station in config['stations']:
    name = station['name']
    config_path = f"/srv/radio/data/{name}/mpd.conf"
    
    subprocess.Popen(["mpd",config_path])

