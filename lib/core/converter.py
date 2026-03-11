import json
import subprocess
import re
from pathlib import Path
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import JSONResponse
from dir_config import STORAGE_DATA_FILE, AUDIO_DIR, FALLBACK_METADATA_FILE, LOGO_FILE

router = APIRouter()
AUDIO_DIR.mkdir(parents=True, exist_ok=True)

def load_json_file(path: Path, default):
    if not path.exists():
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        return default

def get_metadata(entry: dict, fallback: dict):
    return {
        "filename": entry.get("filename"),
        "title": entry.get("title") or fallback.get("title") or "Unknown Title",
        "artist": entry.get("artist") or fallback.get("artist") or "Unknown Artist",
        "genre": entry.get("genre") or fallback.get("genre") or "Unknown Genre",
        "year": entry.get("year") or fallback.get("year") or "2026"
    }

def sanitize_filename(name: str, default_ext: str) -> str:
    if not name:
        name = "audio"
    name = re.sub(r'[^a-zA-Z0-9_-]', '_', name.strip())
    name = re.sub(r'_+', '_', name).strip('_')
    if not name:
        name = "audio"
    if not name.lower().endswith(('.mp3','.m4a','.aac','.ogg','.opus','.wav','.flac')):
        name += f".{default_ext.lower()}"
    return name

@router.post("/convert")
async def convert_video(uid: str = Query(...)):
    storage = load_json_file(STORAGE_DATA_FILE, [])
    entry = next((e for e in storage if e.get("uid") == uid), None)
    if not entry:
        raise HTTPException(404, "UID not found")

    video_path_str = entry.get("video_path")
    if not video_path_str:
        raise HTTPException(400, "video_path missing in entry")
    video_path = Path(video_path_str)
    if not video_path.exists():
        raise HTTPException(404, "Video file not found")

    fmt = entry.get("format", "mp3").lower().strip()
    bitrate_raw = entry.get("bitrate", "192k")
    bitrate = re.sub(r'(kbps|kbit/s)', 'k', bitrate_raw.lower()).replace(' ', '')

    fallback = load_json_file(FALLBACK_METADATA_FILE, {})
    meta = get_metadata(entry, fallback)

    filename = sanitize_filename(meta["filename"], fmt)
    output_path = AUDIO_DIR / filename
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    format_map = {
        "mp3":  {"codec": "libmp3lame", "format": "mp3",  "ext": "mp3",  "preset": "fast"},
        "m4a":  {"codec": "aac",         "format": "ipod", "ext": "m4a"},
        "aac":  {"codec": "aac",         "format": "adts", "ext": "aac"},
        "ogg":  {"codec": "libvorbis",   "format": "ogg",  "ext": "ogg"},
        "opus": {"codec": "libopus",     "format": "ogg",  "ext": "opus"},
        "wav":  {"codec": "pcm_s16le",   "format": "wav",  "ext": "wav"},
        "flac": {"codec": "flac",        "format": "flac", "ext": "flac"},
    }

    if fmt not in format_map:
        raise HTTPException(400, f"Unsupported format '{fmt}'")

    cfg = format_map[fmt]
    if not str(output_path).lower().endswith(f".{cfg['ext']}"):
        output_path = output_path.with_suffix(f".{cfg['ext']}")

    cmd = [
        "ffmpeg", "-y", "-nostdin", "-loglevel", "warning",
        "-i", str(video_path)
    ]

    logo_exists = LOGO_FILE.is_file()
    if logo_exists:
        cmd += ["-i", str(LOGO_FILE)]

    cmd += ["-map", "0:a:0?"]
    if logo_exists:
        cmd += ["-map", "1:0"]

    if logo_exists:
        cmd += [
            "-c:v", "copy", "-disposition:v", "attached_pic",
            "-metadata:s:v", "title=Album cover",
            "-metadata:s:v", "comment=Cover",
            "-id3v2_version", "3"
        ]
    else:
        cmd += ["-vn"]

    can_copy = not logo_exists and fmt in ("mp3", "m4a", "aac", "ogg", "opus")
    if can_copy:
        cmd += ["-c:a", "copy"]
    else:
        cmd += ["-c:a", cfg["codec"], "-b:a", bitrate]
        if "preset" in cfg:
            cmd += ["-preset", cfg["preset"]]
        if fmt in ("mp3", "m4a", "aac"):
            cmd += ["-threads", "0"]

    cmd += [
        "-metadata", f"title={meta['title']}",
        "-metadata", f"artist={meta['artist']}",
        "-metadata", f"genre={meta['genre']}",
        "-metadata", f"date={meta['year']}",
        "-f", cfg["format"],
        str(output_path)
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=3600
        )

        if result.returncode != 0:
            error = (result.stderr or result.stdout or "no output")[-1200:]
            raise HTTPException(
                500,
                f"FFmpeg failed (code {result.returncode})\n"
                f"Command: {' '.join(cmd[:30])} ... \nError:\n{error}"
            )

    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Conversion timeout (file may be very large)")
    except Exception as e:
        raise HTTPException(500, f"Conversion error: {str(e)}")

    entry["audio_path"] = str(output_path)

    if "video_path" in entry:
        new_entry = {}
        for k, v in entry.items():
            new_entry[k] = v
            if k == "video_path":
                new_entry["audio_path"] = str(output_path)
        # Replace old entry with ordered one
        for i, e in enumerate(storage):
            if e.get("uid") == uid:
                storage[i] = new_entry
                break

    # Atomic write
    tmp_file = STORAGE_DATA_FILE.with_suffix('.tmp')
    try:
        with open(tmp_file, "w", encoding="utf-8") as f:
            json.dump(storage, f, indent=None, separators=(',', ':'), ensure_ascii=False)
        tmp_file.replace(STORAGE_DATA_FILE)  # atomic on POSIX + safe on Windows
    except Exception as e:
        if tmp_file.exists():
            tmp_file.unlink()
        raise HTTPException(500, f"Failed to save storage: {str(e)}")

    return JSONResponse({
        "status": "success",
        "uid": uid,
        "audio_file": str(output_path),
        "metadata": {
            "title": meta["title"],
            "artist": meta["artist"],
            "genre": meta["genre"],
            "year": meta["year"],
            "format": fmt,
            "bitrate": bitrate
        }
    })