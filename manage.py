#!/usr/bin/env python
"""Root-level entry point for the Django project in Backend."""

import os
import sys
from pathlib import Path


BACKEND_DIR = Path(__file__).resolve().parent / 'Backend'
sys.path.insert(0, str(BACKEND_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'tamilnadu_blood_donation.settings')


def main():
    """Run Django management commands from the repository root."""
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Couldn't import Django. Are you sure it's installed and "
            "available on your PYTHONPATH environment variable? Did you "
            "forget to activate a virtual environment?"
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
