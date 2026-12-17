import asyncio
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from services.browser import BrowserManager
from services.auth import SessionManager


class X:
    def __init__(self):
        self.browser = BrowserManager()
        self.session = SessionManager()
        self.platform = "x"

    async def login(self):
        saved_state = self.session.load(self.platform)
        context = await self.browser.new_context(saved_state)

        try:
            if saved_state and await self.is_logged_in(context):
                print("Already logged in")
                return
            if saved_state:
                self.session.delete(self.platform)
                await context.clear_cookies()
                print("Saved session expired; please log in again")

            page = await context.new_page()
            print("Page created")

            await page.goto(
                "https://x.com/i/flow/login",
                wait_until="domcontentloaded",
                timeout=30000,
            )
            print("Waiting for login...")

            while not await self.is_logged_in(context, page):
                await asyncio.sleep(1)
            print("Login detected")

            await self.session.save(self.platform, context)
            print("Session saved")

        finally:
            await context.close()

    async def is_logged_in(self, context, page=None):
        cookies = await context.cookies("https://x.com/")
        if not any(cookie["name"] == "auth_token" and cookie["value"] for cookie in cookies):
            return False

        own_page = page is None
        if own_page:
            page = await context.new_page()
        try:
            if own_page:
                await page.goto("https://x.com/home", wait_until="domcontentloaded")
            await page.locator(
                '[data-testid="SideNav_AccountSwitcher_Button"]'
            ).wait_for(state="attached", timeout=5000 if own_page else 1000)
            return True
        except PlaywrightTimeoutError:
            return (
                page.url.split("?", 1)[0].rstrip("/") == "https://x.com/home"
                and not await page.locator('input[autocomplete="username"]').count()
            )
        finally:
            if own_page:
                await page.close()

    def logout(self):
        self.session.delete(self.platform)

    async def close(self):
        await self.browser.close()
        self.session.close()
