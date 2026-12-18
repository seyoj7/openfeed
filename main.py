import json
import asyncio
import argparse
import io
import sys
from urllib.parse import urlsplit
from database import PostDatabase
from platforms.instagram import Instagram
from platforms.x import X
from services.downloader import download_images, download_videos


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=["instagram", "x"])
    parser.add_argument("url", nargs="?", help="Instagram post/Reel or X post URL")
    args = parser.parse_args()

    platforms = {"instagram": Instagram, "x": X}

    platform = platforms[args.platform]()

    try:
        if args.url:
            post = await platform.fetch(args.url)
            video_paths = download_videos(post["video_urls"])
            image_paths = download_images(post["image_urls"])
            post_id = urlsplit(args.url).path.strip("/").split("/")[-1]
            db = PostDatabase()
            try:
                record = db.save(args.platform, post_id, post, video_paths)
            finally:
                db.close()
            record["local_image_paths"] = image_paths
            if isinstance(sys.stdout, io.TextIOWrapper):
                sys.stdout.reconfigure(encoding="utf-8")
            print(json.dumps(record, indent=4, ensure_ascii=False))
        else:
            await platform.login()
    finally:
        await platform.close()


if __name__ == "__main__":
    asyncio.run(main())
