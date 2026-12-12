#!/usr/bin/env bash
# Render build skripti: kutubxonalar, statik fayllar va ma'lumotlar bazasi jadvallari.
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
