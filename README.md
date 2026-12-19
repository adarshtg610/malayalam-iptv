# Malayalam IPTV Playlist (Sparkle TV)

Automatically updates `mal_parents.m3u` every day at **midnight UTC (5:30 AM IST)** from [`iptv-org/iptv`](https://iptv-org.github.io/iptv/languages/mal.m3u).

## Playlist URL for Sparkle TV

```
https://raw.githubusercontent.com/adarshtg610/malayalam-iptv/main/mal_parents.m3u
```

## How to Customize

- **Hide or unhide channels:** Edit `BLOCKLIST` in [`filter.py`](filter.py). Each entry is a `(tvg_id, display_name)` tuple.
- **Change the top channel order:** Edit `PRIORITY_ORDER` in [`filter.py`](filter.py). Each entry is `(label, list_of_tvg_ids, list_of_alias_names)`.
- **New channels:** Any new channel added upstream by `iptv-org` that is not in `BLOCKLIST` or `PRIORITY_ORDER` is automatically appended to the end of `mal_parents.m3u`.

## Run Manually

```bash
python filter.py
```

Or trigger the **Update Malayalam IPTV Playlist** workflow manually from the GitHub **Actions** tab.
