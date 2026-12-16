import asyncio
from services.browser import BrowserManager
from services.auth import SessionManager


class Instagram:
    def __init__(self):
        self.browser = BrowserManager()
        self.session = SessionManager()
        self.platform = "instagram"

    async def login(self):
        context = await self.browser.new_context(self.session.load(self.platform))

        try:
            if await self.is_logged_in(context):
                print("Already logged in")
                return

            page = await context.new_page()
            print("Page created")

            await page.goto("https://www.instagram.com/")
            print("Waiting for login...")

            while not await self.is_logged_in(context):
                await asyncio.sleep(1)
            print("Login detected")

            if await self.is_logged_in(context):
                await self.session.save(self.platform, context)
                print("Session saved")
            else:
                print("Login failed")
        finally:
            await context.close()

    async def is_logged_in(self, context):
        cookies = await context.cookies("https://www.instagram.com/")
        return any(
            cookie["name"] == "sessionid" and cookie["value"] for cookie in cookies
        )

    def logout(self):
        self.session.delete(self.platform)

    async def close(self):
        await self.browser.close()
