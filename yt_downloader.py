#!/usr/bin/env python3
"""
YouTube MP4/MP3 Downloader
--------------------------
Downloads YouTube videos as MP4 (video) or MP3 (audio) using yt-dlp.

Usage:
    python yt_downloader.py <youtube_url> --mp4        # Download as MP4 video
    python yt_downloader.py <youtube_url> --mp3        # Download as MP3 audio
    python yt_downloader.py <youtube_url> --mp4 -o DIR # Specify output directory
    python yt_downloader.py <youtube_url> --mp3 -o DIR # Specify output directory

Requirements:
    pip install yt-dlp
    FFmpeg must be installed (required for MP3 conversion and for merging
    best video+audio into a single MP4). The script will auto-detect FFmpeg
    from PATH or common install locations.
"""

import argparse
import glob
import os
import shutil
import sys

from yt_dlp import YoutubeDL


def find_ffmpeg() -> str | None:
    """
    Auto-detect FFmpeg location.
    Checks PATH first, then common Windows install locations (winget, choco, etc.).
    Returns the directory containing ffmpeg.exe, or None if not found.
    """
    # 1. Check if ffmpeg is already on PATH
    ffmpeg_on_path = shutil.which("ffmpeg")
    if ffmpeg_on_path:
        return os.path.dirname(ffmpeg_on_path)

    # 2. Search common Windows install locations
    search_patterns = [
        # Winget install location
        os.path.join(
            os.environ.get("LOCALAPPDATA", ""),
            "Microsoft", "WinGet", "Packages", "Gyan.FFmpeg*",
            "ffmpeg-*", "bin", "ffmpeg.exe",
        ),
        # Chocolatey
        os.path.join("C:\\", "ProgramData", "chocolatey", "lib",
                      "ffmpeg", "tools", "ffmpeg", "bin", "ffmpeg.exe"),
        # Scoop
        os.path.join(os.environ.get("USERPROFILE", ""),
                      "scoop", "apps", "ffmpeg", "current", "bin", "ffmpeg.exe"),
        # Common manual installs
        os.path.join("C:\\", "ffmpeg", "bin", "ffmpeg.exe"),
        os.path.join("C:\\", "Program Files", "ffmpeg", "bin", "ffmpeg.exe"),
    ]

    for pattern in search_patterns:
        matches = glob.glob(pattern)
        if matches:
            return os.path.dirname(matches[0])

    return None


def build_mp4_options(output_dir: str, ffmpeg_dir: str | None) -> dict:
    """Return yt-dlp options for downloading the best MP4 video+audio."""
    opts = {
        # Prefer best mp4 video + best m4a audio, fall back to best single file
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
    }
    if ffmpeg_dir:
        opts["ffmpeg_location"] = ffmpeg_dir
    return opts


def build_mp3_options(output_dir: str, ffmpeg_dir: str | None) -> dict:
    """Return yt-dlp options for extracting audio and converting to MP3."""
    opts = {
        "format": "bestaudio/best",
        "outtmpl": os.path.join(output_dir, "%(title)s.%(ext)s"),
        "noplaylist": True,
        "quiet": False,
        "no_warnings": False,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }
        ],
    }
    if ffmpeg_dir:
        opts["ffmpeg_location"] = ffmpeg_dir
    return opts


def download(url: str, options: dict) -> None:
    """Download a YouTube video/audio with the given yt-dlp options."""
    with YoutubeDL(options) as ydl:
        print(f"\n{'='*60}")
        print(f"  Downloading: {url}")
        print(f"{'='*60}\n")
        ydl.download([url])
        print(f"\n{'='*60}")
        print("  Download complete!")
        print(f"{'='*60}\n")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download YouTube videos as MP4 or MP3.",
        epilog="Examples:\n"
               "  python yt_downloader.py https://youtube.com/watch?v=abc123 --mp4\n"
               "  python yt_downloader.py https://youtube.com/watch?v=abc123 --mp3\n"
               "  python yt_downloader.py https://youtube.com/watch?v=abc123 --mp3 -o ~/Music",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "url",
        help="YouTube video URL to download",
    )

    format_group = parser.add_mutually_exclusive_group(required=True)
    format_group.add_argument(
        "--mp4",
        action="store_true",
        help="Download as MP4 video (best quality)",
    )
    format_group.add_argument(
        "--mp3",
        action="store_true",
        help="Download as MP3 audio (192 kbps)",
    )

    parser.add_argument(
        "-o", "--output-dir",
        default=".",
        help="Directory to save the downloaded file (default: current directory)",
    )

    args = parser.parse_args()

    # Locate FFmpeg
    ffmpeg_dir = find_ffmpeg()
    if ffmpeg_dir:
        print(f"FFmpeg: {ffmpeg_dir}")
    else:
        print("WARNING: FFmpeg not found! MP3 conversion and MP4 merging may fail.")
        print("         Install FFmpeg: winget install Gyan.FFmpeg")

    # Validate output directory
    output_dir = os.path.abspath(args.output_dir)
    if not os.path.isdir(output_dir):
        os.makedirs(output_dir, exist_ok=True)
        print(f"Created output directory: {output_dir}")

    # Build options based on format choice
    if args.mp4:
        options = build_mp4_options(output_dir, ffmpeg_dir)
        print(f"Format: MP4 (video)")
    else:
        options = build_mp3_options(output_dir, ffmpeg_dir)
        print(f"Format: MP3 (audio)")

    print(f"Output: {output_dir}")

    # Download
    try:
        download(args.url, options)
    except Exception as e:
        print(f"\nError: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()

