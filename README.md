# YouTube MP4 / MP3 Downloader

A simple command-line Python script to download YouTube videos as **MP4** (video) or **MP3** (audio) using [yt-dlp](https://github.com/yt-dlp/yt-dlp).

## Prerequisites

1. **Python 3.8+**
2. **FFmpeg** — required for MP3 conversion and merging video+audio streams.
   - Download from [ffmpeg.org](https://ffmpeg.org/download.html) or install via:
     ```
     # Windows (with winget)
     winget install FFmpeg

     # Windows (with choco)
     choco install ffmpeg
     ```
   - Make sure `ffmpeg` is on your system `PATH`.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
# Download as MP4 video (best quality)
python yt_downloader.py <youtube_url> --mp4

# Download as MP3 audio (192 kbps)
python yt_downloader.py <youtube_url> --mp3

# Specify an output directory
python yt_downloader.py <youtube_url> --mp4 -o ./downloads
python yt_downloader.py <youtube_url> --mp3 -o ~/Music
```

### Examples

```bash
python yt_downloader.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --mp4
python yt_downloader.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --mp3
python yt_downloader.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" --mp3 -o ./music
```

## How It Works

- Uses **yt-dlp** (a maintained fork of youtube-dl) as a Python library
- `--mp4`: Downloads the best available video + audio and merges them into an MP4 container
- `--mp3`: Downloads the best audio stream and converts it to MP3 at 192 kbps using FFmpeg
- Files are saved with the video title as the filename
