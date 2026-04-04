import os
from dotenv import load_dotenv

load_dotenv()

#API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

#Audio settings
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 1024
RECORDING_FORMAT = "wav"

#Whisper
WHISPER_MODEL = "base"

#Paths
DATA_DIR = "data"
REPORTS_DIR = "reports"

#Agent model
GPT_MODEL = "gpt-4o"