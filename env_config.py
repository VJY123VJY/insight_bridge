import os
from dotenv import load_dotenv

load_dotenv()

# Required configuration
API_ENDPOINT = os.getenv("API_ENDPOINT")
API_KEY = os.getenv("API_KEY")

# Optional operation mode and batching parameters
MODE = os.getenv("MODE", "batch")
try:
	BATCH_SIZE = int(os.getenv("BATCH_SIZE", 5))
except ValueError:
	BATCH_SIZE = 5

try:
	TIME_WINDOW = int(os.getenv("TIME_WINDOW", 10))
except ValueError:
	TIME_WINDOW = 10

# Fail fast if critical configuration is missing
if not API_ENDPOINT:
	raise RuntimeError("API_ENDPOINT not set. Please add it to your .env or environment.")
if not API_KEY:
	raise RuntimeError("API_KEY not set. Please add it to your .env or environment.")
