#!/usr/bin/env python3
"""
Fetch the latest Malayalam IPTV playlist from iptv-org, remove blocked
channels by name/tvg-id, put priority channels first in exact custom order,
and append all remaining (including newly added) channels after them.

Uses only Python 3 standard library modules.
"""

import re
import urllib.request
from dataclasses import dataclass
from typing import List, Set, Tuple

SOURCE_URL = "https://iptv-org.github.io/iptv/languages/mal.m3u"
OUTPUT_FILE = "mal_parents.m3u"

# Channels to remove, stored by exact tvg-id and normalized display name.
# Edit this list to hide or unhide channels.
BLOCKLIST: List[Tuple[str, str]] = [
    ("AJNetNews.in@SD", "AJ Net News"),                      # was #2
    ("AsianetMiddleEast.in@SD", "Asianet Middle East"),      # was #7
    ("CMalayalamTV.ca@SD", "C Malayalam TV"),                # was #11
    ("CCV.in@SD", "CCV"),                                    # was #13
    ("CityChannelHD.in@SD", "City Channel HD"),              # was #14
    ("DarshanaTV.in@SD", "Darshana TV"),                     # was #16
    ("DDMalayalam.in@SD", "DD Malayalam"),                   # was #17
    ("DrishyaTV.in@SD", "Drishya TV"),                       # was #18
    ("DrisyaTV.in@SD", "Drisya TV"),                         # was #19
    ("GarshomTV.uk@SD", "Garshom TV"),                       # was #21
    ("GoodnessTV.in@SD", "Goodness TV"),                     # was #22
    ("HarvestTV.in@SD", "Harvest TV"),                       # was #23
    ("HarvestTVKeralam.in@SD", "Harvest TV Keralam"),        # was #24
    ("KairaliArabia.in@SD", "Kairali Arabia"),               # was #28
    ("KappaTV.in@SD", "Kappa TV"),                           # was #33
    ("KasargodVision.in@SD", "Kasargod Vision"),             # was #34
    ("KCNKasargod.in@SD", "KCN Kasargod"),                   # was #35
    ("KeralaTodayTV.in@SD", "Kerala Today TV"),              # was #36
    ("KiteVicters.in@SD", "Kite Victers"),                   # was #38
    ("MagnavisionTV.uk@SD", "Magnavision TV"),               # was #39
    ("MalabarChannelLive.in@SD", "Malabar Channel Live"),    # was #40
    ("MazhavilManorama.in@SD", "Mazhavil Manorama"),         # was #45
    ("meWATCHLIVE1.sg@SD", "meWATCH LIVE 1"),                # was #49
    ("MTA7Asia.uk@SD", "MTA7 Asia"),                         # was #50
    ("NVision.in@SD", "N Vision"),                           # was #51
    ("Nattuvartha.in@SD", "Nattuvartha"),                    # was #52
    ("NewVisionHD.in@SD", "New Vision HD"),                  # was #53
    ("NewsMalayalam24x7.in@SD", "News Malayalam 24x7"),      # was #55
    ("NMMediaChannelHD.in@SD", "NM Media Channel HD"),       # was #56
    ("NTVUAEHD.ae@SD", "NTV UAE HD"),                        # was #57
    ("PeriyarVision.in@SD", "Periyar Vision"),               # was #58
    ("PottaDivineTVUSA.us@SD", "Potta-Divine TV USA"),       # was #59
    ("PowervisionTV.in@SD", "Powervision TV"),               # was #60
    ("PowranMedia.in@SD", "Powran Media"),                   # was #61
    ("PravasiChannel.in@SD", "Pravasi Channel"),             # was #62
    ("RajMusixMalayalam.in@SD", "Raj Musix Malayalam"),      # was #64
    ("RajNewsMalayalam.in@SD", "Raj News Malayalam"),        # was #65
    ("SafariTV.in@SD", "Safari TV"),                         # was #68
    ("Shalom.in@SD", "Shalom"),                              # was #69
    ("Shalom.in@Global", "Shalom Global"),                   # was #70
    ("ShalomAmerica.us@SD", "Shalom America"),               # was #71
    ("ShekinahTV.in@SD", "Shekinah TV"),                     # was #72
    ("SouthVision.in@SD", "South Vision"),                   # was #73
    ("Thanima.in@SD", "Thanima"),                            # was #76
    ("UTVHD24x7.in@SD", "UTV HD 24x7"),                      # was #77
    ("VBCNews.in@SD", "VBC News"),                           # was #79
    ("VCV.in@SD", "VCV"),                                    # was #80
    ("Vision.in@SD", "Vision (India)"),                      # was #81
    ("WayanadVision.in@SD", "Wayanad Vision"),               # was #82
    ("WayanadVisionMovies.in@SD", "Wayanad Vision Movies"),  # was #83
    ("WayanadVisionPlus.in@SD", "Wayanad Vision Plus"),      # was #84
]

# Exact custom ordering for the top channels.
# Each entry is (label, list_of_tvg_ids, list_of_alias_patterns).
PRIORITY_ORDER: List[Tuple[str, List[str], List[str]]] = [
    ("Asianet HD", ["Asianet.in@HD", "Asianet.in@SD"], ["asianet hd", "asianet"]),
    ("Sun Surya (Surya TV)", ["SunSurya.in@HD", "SunSurya.in@SD"], ["sun surya", "surya tv"]),
    ("Asianet Cinema", ["AsianetCinema.in@SD", "AsianetCinema.in@HD"], ["asianet cinema"]),
    ("Asianet Movies", ["AsianetMovies.in@SD", "AsianetMovies.in@HD"], ["asianet movies"]),
    ("Flowers USA", ["FlowersTVUSA.us@SD", "FlowersTV.in@SD"], ["flowers tv usa", "flowers usa"]),
    ("Kairali TV", ["KairaliTV.in@SD", "KairaliTV.in@HD"], ["kairali tv"]),
    ("Mazhavil Manorama HD", ["MazhavilManorama.in@HD"], ["mazhavil manorama hd"]),
    ("Amrita TV (Amrita)", ["AmritaTV.in@SD", "AmritaTV.in@HD"], ["amrita tv", "amrita"]),
    ("Kairali WE", ["KairaliWe.in@SD", "KairaliWe.in@HD"], ["kairali we"]),
    ("Asianet News", ["AsianetNews.in@SD", "AsianetNews.in@HD"], ["asianet news"]),
    ("Big TV", ["BigTV24x7.in@SD"], ["big tv 24x7", "big tv"]),
    ("24 (24 News)", ["24News.in@SD", "24News.in@HD"], ["24 news", "twenty four"]),
    ("Janam (Janam TV)", ["JanamTV.in@SD", "JanamTV.in@HD"], ["janam tv", "janam"]),
    ("Kairali News", ["KairaliNews.in@SD", "KairaliNews.in@HD"], ["kairali news"]),
    ("Manorama News", ["ManoramaNews.in@SD", "ManoramaNews.in@HD"], ["manorama news"]),
    ("Mathrubhumi News", ["MathrubhumiNews.in@SD", "MathrubhumiNews.in@HD"], ["mathrubhumi news"]),
    ("Reporter TV", ["ReporterTV.in@SD", "ReporterTV.in@HD"], ["reporter tv"]),
    ("News 18 (News18 Kerala)", ["News18Kerala.in@SD", "News18Kerala.in@HD"], ["news18 kerala", "news 18 kerala", "news 18"]),
    ("Media One (MediaOne)", ["MediaOne.in@SD", "MediaOne.in@HD"], ["media one", "mediaone"]),
]


@dataclass
class Channel:
    tvg_id: str
    display_name: str
    norm_name: str
    lines: List[str]


def extract_display_name(extinf_line: str) -> str:
    """Return the display name after the last comma outside double quotes."""
    in_quotes = False
    last_comma = -1
    for i, ch in enumerate(extinf_line):
        if ch == '"':
            in_quotes = not in_quotes
        elif ch == "," and not in_quotes:
            last_comma = i
    if last_comma == -1:
        return ""
    return extinf_line[last_comma + 1 :].strip()


def normalize_name(name: str) -> str:
    """Strip resolution/status tags, punctuation, and extra spaces for matching."""
    # Remove trailing bracketed/parenthesized tags like (1080p), (576i), [Not 24/7]
    cleaned = re.sub(r"\[[^\]]*\]", " ", name)
    cleaned = re.sub(r"\(\s*\d+[pi]\s*\)", " ", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"[^a-z0-9]+", " ", cleaned.lower())
    return " ".join(cleaned.split())


def parse_m3u(text: str) -> List[Channel]:
    """Parse M3U text while keeping full entry blocks (#EXTINF + options + URL)."""
    lines = [line.rstrip("\r\n") for line in text.splitlines()]
    channels: List[Channel] = []
    i = 0
    while i < len(lines):
        if lines[i].startswith("#EXTINF"):
            block = [lines[i]]
            i += 1
            while i < len(lines) and not lines[i].startswith("#EXTINF"):
                stripped = lines[i].strip()
                if stripped:
                    block.append(lines[i])
                    if not stripped.startswith("#"):
                        i += 1
                        break
                i += 1
            extinf = block[0]
            m_id = re.search(r'tvg-id="([^"]*)"', extinf)
            tvg_id = m_id.group(1).strip() if m_id else ""
            display_name = extract_display_name(extinf)
            channels.append(
                Channel(
                    tvg_id=tvg_id,
                    display_name=display_name,
                    norm_name=normalize_name(display_name),
                    lines=block,
                )
            )
        else:
            i += 1
    return channels


def fetch_playlist(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "malayalam-iptv-filter/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8")


def is_blocked(ch: Channel, blocked_ids: Set[str], blocked_names: Set[str]) -> bool:
    if ch.tvg_id and ch.tvg_id.lower() in blocked_ids:
        return True
    if ch.norm_name and ch.norm_name in blocked_names:
        return True
    return False


def match_priority(
    candidates: List[Channel],
    used_indices: Set[int],
    tvg_ids: List[str],
    aliases: List[str],
) -> int:
    """Return index of best matching unused channel, or -1 if not found."""
    id_set = {tid.lower() for tid in tvg_ids}
    # 1. Exact tvg-id match (highest precision)
    for idx, ch in enumerate(candidates):
        if idx in used_indices:
            continue
        if ch.tvg_id.lower() in id_set:
            return idx

    # 2. Exact normalized alias match (prevents "24" or "News 18" false positives)
    norm_aliases = [normalize_name(a) for a in aliases]
    for alias in norm_aliases:
        for idx, ch in enumerate(candidates):
            if idx in used_indices:
                continue
            if ch.norm_name == alias:
                return idx

    # 3. Alias match without trailing "hd" / "sd"
    for alias in norm_aliases:
        for idx, ch in enumerate(candidates):
            if idx in used_indices:
                continue
            stripped_ch = re.sub(r"\b(hd|sd)\b", "", ch.norm_name).strip()
            stripped_ch = " ".join(stripped_ch.split())
            stripped_al = re.sub(r"\b(hd|sd)\b", "", alias).strip()
            stripped_al = " ".join(stripped_al.split())
            if stripped_ch and stripped_ch == stripped_al:
                return idx

    return -1


def main() -> None:
    print(f"Fetching {SOURCE_URL} ...")
    raw = fetch_playlist(SOURCE_URL)
    all_channels = parse_m3u(raw)
    print(f"Parsed {len(all_channels)} total channels from source.")

    blocked_ids = {tid.lower() for tid, _ in BLOCKLIST if tid}
    blocked_names = {normalize_name(name) for _, name in BLOCKLIST if name}

    kept: List[Channel] = []
    removed_count = 0
    for ch in all_channels:
        if is_blocked(ch, blocked_ids, blocked_names):
            removed_count += 1
        else:
            kept.append(ch)

    print(f"Removed {removed_count} blocked channels; {len(kept)} channels remain.")

    ordered: List[Channel] = []
    used_indices: Set[int] = set()
    missing_priorities: List[str] = []

    for label, tvg_ids, aliases in PRIORITY_ORDER:
        match_idx = match_priority(kept, used_indices, tvg_ids, aliases)
        if match_idx != -1:
            ordered.append(kept[match_idx])
            used_indices.add(match_idx)
        else:
            missing_priorities.append(label)

    # Append all remaining non-blocked channels (including future new ones)
    for idx, ch in enumerate(kept):
        if idx not in used_indices:
            ordered.append(ch)

    # Write output playlist
    output_lines = ["#EXTM3U"]
    for ch in ordered:
        output_lines.extend(ch.lines)

    with open(OUTPUT_FILE, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(output_lines) + "\n")

    print(f"Wrote {len(ordered)} channels to {OUTPUT_FILE}.")
    if missing_priorities:
        print("WARNING - Priority channels not found:")
        for m in missing_priorities:
            print(f"  - {m}")
    else:
        print("All 19 priority channels matched cleanly!")


if __name__ == "__main__":
    main()
