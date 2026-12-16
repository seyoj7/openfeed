import asyncio
from services.browser import BrowserManager
from services.auth import SessionManager


class X:
    def __init__(self):
        self.browser = BrowserManager()
        self.session = SessionManager()
        self.platform = "x"

    async def login(self):
        context = await self.browser.new_context(self.session.load(self.platform))

        try:
            if await self.is_logged_in(context):
                print("Already logged in")
                return

            page = await context.new_page()
            print("Page created")

            await page.goto(
                "https://x.com/i/flow/login",
                wait_until="domcontentloaded",
                timeout=30000,
            )
            print("Waiting for login...")

            while not await self.is_logged_in(context):
                await asyncio.sleep(1)
            print("Login detected")

            await self.session.save(self.platform, context)
            print("Session saved")

        finally:
            await context.close()

    async def is_logged_in(self, context):
        cookies = await context.cookies("https://x.com/")

        return any(
            cookie["name"] == "auth_token" and cookie["value"] for cookie in cookies
        )

    def logout(self):
        self.session.delete(self.platform)

    async def close(self):
        await self.browser.close()
        self.session.close()
