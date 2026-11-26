import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.local")

from django.core.management import execute_from_command_line

execute_from_command_line(["manage.py", "migrate", "--noinput"])
execute_from_command_line(["manage.py", "seed_demo"])
execute_from_command_line(["manage.py", "runserver", "127.0.0.1:8000", "--noreload"])
