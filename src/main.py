#!/usr/bin/env python3
"""
Main entry point for Spotify to YouTube Music migrator
"""

import argparse
from src.migration_service import MigrationService
from src.spotify_client import SpotifyClient
from src.ytmusic_client import YouTubeMusicClient
from config import settings

def main():
    parser = argparse.ArgumentParser(description='Migrate Spotify content to YouTube Music')
    parser.add_argument('--liked-songs', action='store_true', help='Migrate liked songs')
    parser.add_argument('--playlists', action='store_true', help='Migrate playlists')
    parser.add_argument('--all', action='store_true', help='Migrate everything')
    
    args = parser.parse_args()

    # Client init
    spotify_client = SpotifyClient(
        client_id=settings.SPOTIFY_CLIENT_ID,
        client_secret=settings.SPOTIFY_CLIENT_SECRET,
        redirect_uri=settings.SPOTIFY_REDIRECT_URI,
        cache_path=settings.SPOTIFY_OAUTH_PATH
    )
    
    ytmusic_client = YouTubeMusicClient(
        oauth_path=settings.YTMUSIC_OAUTH_PATH
    )
    
    # Migration service
    migrator = MigrationService(spotify_client, ytmusic_client)
    migrate_all = args.all or (not args.liked_songs and not args.playlists)
    
    if migrate_all or args.liked_songs:
        print("Migrating liked songs...")
        migrator.migrate_liked_songs()
    
    if migrate_all or args.playlists:
        print("Migrating playlists...")
        migrator.migrate_playlists()
    
    print("Migration completed!")

if __name__ == "__main__":
    main()