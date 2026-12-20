<div align="center">

# Malayalam IPTV Playlist

**An automated, daily-updating Malayalam M3U playlist built for Sparkle TV & Android TV.**

*Curated list done by Adarsh.*

![Auto Update](https://github.com/adarshtg610/malayalam-iptv/actions/workflows/update.yml/badge.svg)
![License](https://img.shields.io/badge/source-iptv--org-blue)
![Schedule](https://img.shields.io/badge/updates-daily%205%3A30%20AM%20IST-brightgreen)
![Python](https://img.shields.io/badge/python-3.11-yellow)

</div>

---

## Playlist URL

Paste this direct link into **Sparkle TV**, **TiviMate**, **VLC**, or any IPTV player:

```text
https://raw.githubusercontent.com/adarshtg610/malayalam-iptv/main/mal_parents.m3u
```

---

## How It Works

```text
iptv-org (mal.m3u)
       │
       ▼  (Daily at 5:30 AM IST via GitHub Actions)
   filter.py
       ├── Removes blocked channels (by tvg-id + name)
       ├── Places 19 priority channels first in exact order
       ├── Keeps remaining non-blocked channels after them
       └── Auto-appends any newly added upstream channels
       │
       ▼
mal_parents.m3u  ──►  Sparkle TV / Android TV
```

- **Zero maintenance** — runs completely on GitHub Actions; your PC can stay off.
- **Name-based filtering** — uses `tvg-id` and normalized names instead of index numbers so upstream shifts never break your list.
- **Full metadata preserved** — keeps `#EXTINF`, `tvg-logo`, `group-title`, `#EXTVLCOPT`, and `#KODIPROP` lines intact for smooth playback.
- **Clean git history** — only commits when `mal_parents.m3u` actually changes.

---

## Priority Channel Order (Top 19)

| # | Channel | # | Channel |
|---|---|---|---|
| 1 | Asianet HD | 11 | Big TV 24x7 |
| 2 | Sun Surya HD | 12 | 24 News |
| 3 | Asianet Cinema | 13 | Janam TV |
| 4 | Asianet Movies | 14 | Kairali News |
| 5 | Flowers TV USA | 15 | Manorama News |
| 6 | Kairali TV | 16 | Mathrubhumi News |
| 7 | Mazhavil Manorama HD | 17 | Reporter TV |
| 8 | Amrita TV | 18 | News18 Kerala |
| 9 | Kairali We | 19 | Media One |
| 10 | Asianet News | | *+ 26 more channels below* |

---

## Quick Setup (Sparkle TV)

1. Open **Sparkle TV** → **Settings** → **Sources** → **Add Source**.
2. Choose **Playlist (M3U)**.
3. Paste the **Playlist URL** above.
4. Set update interval to **Daily**.
5. Save and enjoy!

---

## Customize

- **Hide / unhide channels:** Edit `BLOCKLIST` in [`filter.py`](filter.py).
- **Reorder top channels:** Edit `PRIORITY_ORDER` in [`filter.py`](filter.py).
- **Run manually anytime:** Go to the **Actions** tab → **Update Malayalam IPTV Playlist** → **Run workflow**.

---

## Source & Credits

Stream data is fetched daily from the community-maintained [iptv-org/iptv](https://github.com/iptv-org/iptv) repository.
