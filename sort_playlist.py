import os
import spotipy
from spotipy.oauth2 import SpotifyOAuth

auth_manager = SpotifyOAuth(
    client_id=os.environ["SPOTIFY_CLIENT_ID"],
    client_secret=os.environ["SPOTIFY_CLIENT_SECRET"],
    redirect_uri="http://127.0.0.1:8888/callback",
    scope="playlist-read-private playlist-modify-public playlist-modify-private",
    open_browser=False,
)
token_info = auth_manager.refresh_access_token(os.environ["SPOTIFY_REFRESH_TOKEN"])
sp = spotipy.Spotify(auth=token_info["access_token"])

playlist_id = os.environ["SPOTIFY_PLAYLIST_ID"]

items = []
offset = 0
while True:
    page = sp.playlist_items(playlist_id, offset=offset, limit=100, additional_types=("track",))
    batch = page.get("items", [])
    if not batch:
        break
    items.extend(batch)
    if page.get("next") is None:
        break
    offset += len(batch)

valid_tracks = []
for idx, item in enumerate(items):
    track = item.get("track")
    if not track or not track.get("uri"):
        continue
    release_date = (track.get("album") or {}).get("release_date") or "9999-99-99"
    valid_tracks.append((release_date, idx, track["uri"]))

valid_tracks.sort(key=lambda x: x[0], reverse=True)
sorted_uris = [uri for _, _, uri in valid_tracks]

if sorted_uris:
    sp.playlist_replace_items(playlist_id, sorted_uris[:100])
    for i in range(100, len(sorted_uris), 100):
        sp.playlist_add_items(playlist_id, sorted_uris[i : i + 100])

print(f"Playlist triee : {len(sorted_uris)} morceaux traites.")
