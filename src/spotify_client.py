import spotipy
from spotipy.oauth2 import SpotifyOAuth
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
from .models import SpotifySong, SpotifyPlaylist

logger = logging.getLogger(__name__)

class SpotifyClient:
    """Client for interacting with Spotify API"""
    
    def __init__(self, client_id: str, client_secret: str, redirect_uri: str, cache_path: Path):
        """
        Initialize Spotify client
        
        Args:
            client_id: Spotify API client ID
            client_secret: Spotify API client secret
            redirect_uri: OAuth redirect URI
            cache_path: Path to store OAuth cache
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self.redirect_uri = redirect_uri
        self.cache_path = str(cache_path)
        
        # Ensure cache directory exists
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.sp = None
        self._init_client()
    
    def _init_client(self):
        """Initialize Spotify client with OAuth"""
        try:
            self.sp = spotipy.Spotify(auth_manager=SpotifyOAuth(
                client_id=self.client_id,
                client_secret=self.client_secret,
                redirect_uri=self.redirect_uri,
                scope="user-library-read playlist-read-private",
                cache_path=self.cache_path
            ))
            logger.info("Spotify client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Spotify client: {str(e)}")
            raise
    
    def get_liked_songs(self, limit: int = 50) -> List[SpotifySong]:
        """
        Retrieve user's liked songs from Spotify
        
        Args:
            limit: Number of songs to retrieve per request (max 50)
            
        Returns:
            List of SpotifySong objects
        """
        if not self.sp:
            raise Exception("Spotify client not initialized")
        
        songs = []
        results = self.sp.current_user_saved_tracks(limit=limit)
        
        while results:
            for item in results['items']:
                track = item['track']
                song = SpotifySong(
                    id=track['id'],
                    title=track['name'],
                    artists=[artist['name'] for artist in track['artists']],
                    album=track['album']['name'],
                    duration_ms=track['duration_ms'],
                    popularity=track.get('popularity', 0),
                    explicit=track.get('explicit', False),
                    added_at=item.get('added_at')
                )
                songs.append(song)
            
            if results['next']:
                results = self.sp.next(results)
            else:
                break
        
        logger.info(f"Retrieved {len(songs)} liked songs from Spotify")
        return songs
    
    def get_playlists(self, limit: int = 50) -> List[SpotifyPlaylist]:
        """
        Retrieve user's playlists from Spotify
        
        Args:
            limit: Number of playlists to retrieve per request (max 50)
            
        Returns:
            List of SpotifyPlaylist objects
        """
        if not self.sp:
            raise Exception("Spotify client not initialized")
        
        playlists = []
        results = self.sp.current_user_playlists(limit=limit)
        
        while results:
            for playlist in results['items']:
                # Skip collaborative playlists if needed
                if playlist['owner']['id'] != self.sp.current_user()['id']:
                    continue
                
                # Get playlist tracks
                tracks = []
                track_results = self.sp.playlist_tracks(playlist['id'])
                
                while track_results:
                    for item in track_results['items']:
                        if item['track']:
                            track = item['track']
                            song = SpotifySong(
                                id=track['id'],
                                title=track['name'],
                                artists=[artist['name'] for artist in track['artists']],
                                album=track['album']['name'],
                                duration_ms=track['duration_ms'],
                                popularity=track.get('popularity', 0),
                                explicit=track.get('explicit', False),
                                added_at=item.get('added_at')
                            )
                            tracks.append(song)
                    
                    if track_results['next']:
                        track_results = self.sp.next(track_results)
                    else:
                        break
                
                playlist_obj = SpotifyPlaylist(
                    id=playlist['id'],
                    name=playlist['name'],
                    description=playlist.get('description', ''),
                    tracks=tracks,
                    public=playlist.get('public', False),
                    collaborative=playlist.get('collaborative', False)
                )
                playlists.append(playlist_obj)
            
            if results['next']:
                results = self.sp.next(results)
            else:
                break
        
        logger.info(f"Retrieved {len(playlists)} playlists from Spotify")
        return playlists
    
    def get_current_user(self) -> Dict[str, Any]:
        """Get current user profile"""
        if not self.sp:
            raise Exception("Spotify client not initialized")
        
        return self.sp.current_user()