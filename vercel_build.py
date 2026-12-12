from pathlib import Path
import shutil
import subprocess
import sys


ROOT_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = ROOT_DIR / "public"
STATICFILES_DIR = ROOT_DIR / "staticfiles"

shutil.copytree(ROOT_DIR / "Frontend", PUBLIC_DIR, dirs_exist_ok=True)
subprocess.run(
    [
        sys.executable,
        str(ROOT_DIR / "Backend" / "manage.py"),
        "collectstatic",
        "--noinput",
    ],
    cwd=ROOT_DIR,
    check=True,
)
shutil.copytree(
    STATICFILES_DIR,
    PUBLIC_DIR / "static",
    dirs_exist_ok=True,
)
