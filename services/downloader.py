import shutil
import subprocess
from pathlib import Path
from urllib.parse import urlsplit
from urllib.request import urlopen
from uuid import uuid4
from config import IMAGE_DIR, VIDEO_DIR


def download_videos(urls):
    if not urls:
        return []

    VIDEO_DIR.mkdir(parents=True, exist_ok=True)
    paths = []
    try:
        for index, url in enumerate(urls, 1):
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not parsed.hostname:
                raise ValueError(f"Video {index} does not have a valid HTTPS URL")
            if not parsed.path.lower().endswith((".mp4", ".m3u8")):
                raise ValueError(f"Video {index} is not an MP4 or M3U8 URL")

            path = VIDEO_DIR / f"{uuid4().hex}.mp4"
            temporary = path.with_suffix(".part.mp4")
            try:
                if parsed.path.lower().endswith(".m3u8"):
                    ffmpeg = Path(__file__).resolve().parent.parent / "bin" / "ffmpeg.exe"
                    if not ffmpeg.is_file():
                        ffmpeg = shutil.which("ffmpeg")
                    if not ffmpeg:
                        raise RuntimeError("Place ffmpeg.exe in the project's bin folder or add FFmpeg to PATH")
                    subprocess.run(
                        [str(ffmpeg), "-nostdin", "-loglevel", "error", "-i", url,
                         "-c", "copy", str(temporary)],
                        check=True,
                        capture_output=True,
                        text=True,
                    )
                else:
                    with urlopen(url, timeout=30) as source, temporary.open("xb") as target:
                        shutil.copyfileobj(source, target)
                temporary.replace(path)
            except (OSError, subprocess.CalledProcessError) as exc:
                temporary.unlink(missing_ok=True)
                raise RuntimeError(f"Could not download video {index}: {exc}") from exc
            paths.append(path)
    except Exception:
        for path in paths:
            path.unlink(missing_ok=True)
        raise
    return [str(path) for path in paths]


def download_images(urls):
    if not urls:
        return []

    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    extensions = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
        "image/avif": ".avif",
    }
    paths = []
    try:
        for index, url in enumerate(urls, 1):
            parsed = urlsplit(url)
            if parsed.scheme != "https" or not parsed.hostname:
                raise ValueError(f"Image {index} does not have a valid HTTPS URL")

            try:
                with urlopen(url, timeout=30) as source:
                    content_type = source.headers.get("Content-Type", "").split(";")[0].lower()
                    extension = extensions.get(content_type)
                    if not extension:
                        raise ValueError(f"Image {index} has an unsupported content type: {content_type or 'missing'}")
                    path = IMAGE_DIR / f"{uuid4().hex}{extension}"
                    temporary = path.with_suffix(f".part{extension}")
                    try:
                        with temporary.open("xb") as target:
                            shutil.copyfileobj(source, target)
                        temporary.replace(path)
                    except OSError:
                        temporary.unlink(missing_ok=True)
                        raise
            except OSError as exc:
                raise RuntimeError(f"Could not download image {index}: {exc}") from exc
            paths.append(path)
    except Exception:
        for path in paths:
            path.unlink(missing_ok=True)
        raise
    return [str(path) for path in paths]
