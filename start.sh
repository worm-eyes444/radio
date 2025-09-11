#!/bin/bash

# run initialise script that also launches icecast (hence sudo)
sudo python3 initialise.py

#start the mpd servers
python3 start_mpd.py

#run the syncing script thing
python3 sync_playlists.py

systemctl enable cronie.service
systemctl start cronie.service

sudo cp sync_playlists.py /etc/cron.daily/sync_playlists.py


