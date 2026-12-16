import asyncio
import argparse
from platforms.instagram import Instagram
from platforms.x import X


async def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=["instagram", "x"])
    args = parser.parse_args()

    platforms = {"instagram": Instagram, "x": X}

    platform = platforms[args.platform]()

    try:
        await platform.login()
    finally:
        await platform.close()


if __name__ == "__main__":
    asyncio.run(main())
