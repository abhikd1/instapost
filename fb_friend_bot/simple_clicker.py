import asyncio
import json
import random
from playwright.async_api import async_playwright
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class FBClickBot:
    def __init__(self, config_path="fb_config.json"):
        with open(config_path, "r") as f:
            self.config = json.load(f)
        self.count = 0
        self.confirm_count = 0

    async def human_delay(self, min_sec=1, max_sec=3):
        await asyncio.sleep(random.uniform(min_sec, max_sec))

    async def run(self):
        print("\n" + "="*60)
        print("FACEBOOK BUTTON CLICKER")
        print("="*60)
        
        async with async_playwright() as p:
            print("\n[1] Launching browser...")
            
            # Simple browser launch
            browser = await p.chromium.launch(
                headless=False,
                args=["--start-maximized"]
            )
            
            context = await browser.new_context(viewport=None)
            page = await context.new_page()
            
            print("[2] Opening Facebook...")
            await page.goto("https://www.facebook.com")
            await self.human_delay(3, 5)
            
            print("\n" + "="*60)
            print("INSTRUCTIONS:")
            print("1. Log in to Facebook in the browser")
            print("2. Navigate to your target post/page")
            print("3. Bot will auto-start clicking buttons in 30 seconds")
            print("="*60)
            
            # Wait 30 seconds for user to login and navigate
            for i in range(30, 0, -5):
                print(f"   Starting in {i} seconds...")
                await asyncio.sleep(5)
            
            print("\n[3] Starting button clicker...")
            
            try:
                for round_num in range(1, 100):
                    print(f"\n--- Round {round_num} ---")
                    
                    actions = 0
                    
                    # Find and click Add Friend buttons
                    try:
                        add_btns = await page.query_selector_all('[aria-label*="Add"]')
                        for btn in add_btns:
                            try:
                                if await btn.is_visible():
                                    text = await btn.inner_text()
                                    if "Add" in text or "Friend" in text:
                                        print(f"   ✓ Clicking: {text[:20]}")
                                        await btn.click()
                                        self.count += 1
                                        actions += 1
                                        await self.human_delay(2, 4)
                            except:
                                continue
                    except:
                        pass
                    
                    # Find and click Confirm buttons
                    try:
                        confirm_btns = await page.query_selector_all('[aria-label*="Confirm"]')
                        for btn in confirm_btns:
                            try:
                                if await btn.is_visible():
                                    print(f"   ✓ Clicking Confirm")
                                    await btn.click()
                                    self.confirm_count += 1
                                    actions += 1
                                    await self.human_delay(2, 4)
                            except:
                                continue
                    except:
                        pass
                    
                    print(f"   📊 Total: {self.count} added, {self.confirm_count} confirmed")
                    
                    if actions == 0:
                        print("   No buttons found, scrolling...")
                    
                    # Scroll
                    await page.evaluate("window.scrollBy(0, 400)")
                    await self.human_delay(3, 5)
                    
                    if self.count >= self.config.get("daily_request_limit", 100):
                        print("\n   ✅ Reached daily limit!")
                        break
                        
            except KeyboardInterrupt:
                print("\n   ⏹️  Stopped")
            
            print("\n" + "="*60)
            print(f"✅ DONE: {self.count} added, {self.confirm_count} confirmed")
            print("="*60)
            
            await asyncio.sleep(5)
            await browser.close()

if __name__ == "__main__":
    bot = FBClickBot()
    asyncio.run(bot.run())
