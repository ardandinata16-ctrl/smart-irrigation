#!/bin/bash

cd /home/ardan/smart-irrigation || exit

git fetch origin main

LOCAL=$(git rev-parse HEAD)
REMOTE=$(git rev-parse origin/main)

if [ "$LOCAL" != "$REMOTE" ]; then

    git pull origin main

    sudo systemctl restart smart-irrigation

fi
