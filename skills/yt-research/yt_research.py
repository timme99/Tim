#!/usr/bin/env python3
"""
YouTube Research Tool — powered by yt-dlp
Scrapes video metadata (title, views, author, duration, URL) for a search query.
"""

import argparse
import json
import sys

import yt_dlp


def format_duration(seconds: int | None) -> str:
    if not seconds:
        return "unknown"
    h, rem = divmod(int(seconds), 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def format_views(views: int | None) -> str:
    if views is None:
        return "unknown"
    if views >= 1_000_000:
        return f"{views / 1_000_000:.1f}M"
    if views >= 1_000:
        return f"{views / 1_000:.1f}K"
    return str(views)


def search_youtube(query: str, max_results: int = 25) -> list[dict]:
    """Search YouTube and return video metadata."""
    ydl_opts = {
        "quiet": True,
        "no_warnings": True,
        "extract_flat": True,           # fast — no full download
        "skip_download": True,
        "playlist_items": f"1-{max_results}",
    }

    search_url = f"ytsearch{max_results}:{query}"

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(search_url, download=False)

    results = []
    if info and "entries" in info:
        for i, entry in enumerate(info["entries"], start=1):
            if not entry:
                continue
            video_id = entry.get("id", "")
            results.append(
                {
                    "rank": i,
                    "title": entry.get("title", "N/A"),
                    "author": entry.get("uploader") or entry.get("channel") or "N/A",
                    "views": format_views(entry.get("view_count")),
                    "views_raw": entry.get("view_count"),
                    "duration": format_duration(entry.get("duration")),
                    "duration_seconds": entry.get("duration"),
                    "url": f"https://www.youtube.com/watch?v={video_id}" if video_id else entry.get("url", ""),
                    "video_id": video_id,
                    "description": (entry.get("description") or "")[:200],
                    "upload_date": entry.get("upload_date", ""),
                    "thumbnail": entry.get("thumbnail", ""),
                }
            )
    return results


def print_table(results: list[dict], query: str) -> None:
    print(f"\nYouTube Research Results for: \"{query}\"")
    print(f"Found {len(results)} videos\n")
    print(f"{'#':<4} {'Title':<55} {'Author':<25} {'Views':<10} {'Duration'}")
    print("-" * 110)
    for r in results:
        title = r["title"][:54] if len(r["title"]) > 54 else r["title"]
        author = r["author"][:24] if len(r["author"]) > 24 else r["author"]
        print(f"{r['rank']:<4} {title:<55} {author:<25} {r['views']:<10} {r['duration']}")
    print()


def main():
    parser = argparse.ArgumentParser(description="YouTube Research Tool using yt-dlp")
    parser.add_argument("query", help="Search query")
    parser.add_argument(
        "-n", "--max-results",
        type=int,
        default=25,
        help="Maximum number of results (default: 25)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON",
    )
    args = parser.parse_args()

    results = search_youtube(args.query, args.max_results)

    if args.json:
        json.dump(results, sys.stdout, indent=2, ensure_ascii=False)
        print()
    else:
        print_table(results, args.query)

    return results


if __name__ == "__main__":
    main()
