import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# Spotify API credentials
SPOTIFY_CLIENT_ID = os.getenv('SPOTIFY_CLIENT_ID', '')
SPOTIFY_CLIENT_SECRET = os.getenv('SPOTIFY_CLIENT_SECRET', '')
SPOTIFY_REDIRECT_URI = os.getenv('SPOTIFY_REDIRECT_URI', 'http://localhost:8888/callback')

# Paths
SPOTIFY_OAUTH_PATH = BASE_DIR / 'auth' / 'spotify_oauth.json'
YTMUSIC_OAUTH_PATH = BASE_DIR / 'auth' / 'ytmusic_oauth.json'
LOG_PATH = BASE_DIR / 'logs' / 'migration.log'

# Rate limiting (seconds between API calls)
REQUEST_DELAY = 0.1
