import os
from dotenv import load_dotenv

load_dotenv()

TASKS_FILE = os.getenv("TASKS_FILE")