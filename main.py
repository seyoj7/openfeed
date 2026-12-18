import json
import asyncio
import argparse
import io
import sys
from platforms.instagram import Instagram
from platforms.x import X


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=["instagram", "x"])
    parser.add_argument("url", nargs="?", help="Instagram post or Reel URL")
    args = parser.parse_args()

    platforms = {"instagram": Instagram, "x": X}

    platform = platforms[args.platform]()

    try:
        if args.platform == "instagram" and args.url:
            post = await platform.fetch(args.url)
            if isinstance(sys.stdout, io.TextIOWrapper):
                sys.stdout.reconfigure(encoding="utf-8")
            print(json.dumps(post, indent=4, ensure_ascii=False))
        else:
            await platform.login()
    finally:
        await platform.close()


if __name__ == "__main__":
    asyncio.run(main())
