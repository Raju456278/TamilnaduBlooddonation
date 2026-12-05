<<<<<<< HEAD
=======
import sys
from pathlib import Path

backend_dir = Path(__file__).resolve().parent / 'Backend'
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

>>>>>>> 9ced2e2e2f6a9bed57da95577df40c5dafed28c9
from tamilnadu_blood_donation.wsgi import application
