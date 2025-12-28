import asyncio
import json
import random
from playwright.async_api import async_playwright
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class FBFriendBot:
    def __init__(self, config_path="fb_config.json"):
        with open(config_path, "r") as f:
            self.config = json.load(f)
        self.add_count = 0
        self.confirm_count = 0

    async def human_delay(self, min_sec=1, max_sec=3):
        await asyncio.sleep(random.uniform(min_sec, max_sec))

    async def run(self):
        print("\n" + "="*60)
        print("FACEBOOK FRIEND BOT - ADD & CONFIRM")
        print("="*60)
        
        async with async_playwright() as p:
            print("\n🚀 Launching browser...")
            
            browser = await p.chromium.launch(
                headless=False,
                args=["--start-maximized"]
            )
            
            context = await browser.new_context(viewport=None)
            page = await context.new_page()
            
            print("📱 Opening Facebook...")
            await page.goto("https://www.facebook.com")
            await self.human_delay(3, 5)
            
            print("\n" + "="*60)
            print("⏰ You have 30 seconds to:")
            print("   1. Log in to Facebook")
            print("   2. Navigate to your target page/post")
            print("   3. Open reactions list if needed")
            print("="*60)
            
            for i in range(30, 0, -5):
                print(f"   ⏳ Starting in {i} seconds...")
                await asyncio.sleep(5)
            
            print("\n🤖 Bot is now active! Clicking buttons...\n")
            
            try:
                round_num = 0
                while self.add_count + self.confirm_count < self.config.get("daily_request_limit", 100):
                    round_num += 1
                    print(f"--- Round {round_num} ---")
                    
                    actions_this_round = 0
                    
                    # Strategy 1: Click Add Friend buttons
                    print("  🔍 Looking for Add Friend buttons...")
                    add_selectors = [
                        'div[aria-label="Add Friend"]',
                        'div[aria-label="Add friend"]',
                        'span:text("Add Friend")',
                        'span:text("Add friend")'
                    ]
                    
                    for selector in add_selectors:
                        try:
                            buttons = await page.query_selector_all(selector)
                            for btn in buttons:
                                try:
                                    if await btn.is_visible():
                                        # Get parent clickable element
                                        clickable = btn
                                        parent = await btn.evaluate_handle('el => el.closest("div[role=\\"button\\"]")')
                                        if parent:
                                            clickable = parent.as_element()
                                        
                                        print(f"     ✅ Clicking Add Friend")
                                        await clickable.click()
                                        self.add_count += 1
                                        actions_this_round += 1
                                        await self.human_delay(2, 4)
                                except Exception as e:
                                    continue
                        except:
                            continue
                    
                    # Strategy 2: Click Confirm buttons
                    print("  🔍 Looking for Confirm buttons...")
                    confirm_selectors = [
                        'div[aria-label="Confirm"]',
                        'div[aria-label="confirm"]',
                        'span:text("Confirm")',
                        'div[role="button"]:has-text("Confirm")'
                    ]
                    
                    for selector in confirm_selectors:
                        try:
                            buttons = await page.query_selector_all(selector)
                            for btn in buttons:
                                try:
                                    if await btn.is_visible():
                                        # Get parent clickable element
                                        clickable = btn
                                        parent = await btn.evaluate_handle('el => el.closest("div[role=\\"button\\"]")')
                                        if parent:
                                            clickable = parent.as_element()
                                        
                                        print(f"     ✅ Clicking Confirm")
                                        await clickable.click()
                                        self.confirm_count += 1
                                        actions_this_round += 1
                                        await self.human_delay(2, 4)
                                except Exception as e:
                                    continue
                        except:
                            continue
                    
                    # Strategy 3: Find buttons by text content
                    try:
                        all_buttons = await page.query_selector_all('div[role="button"]')
                        for btn in all_buttons:
                            try:
                                text = await btn.inner_text()
                                text = text.strip()
                                
                                if text == "Add Friend" or text == "Add friend":
                                    if await btn.is_visible():
                                        print(f"     ✅ Clicking Add Friend (text match)")
                                        await btn.click()
                                        self.add_count += 1
                                        actions_this_round += 1
                                        await self.human_delay(2, 4)
                                
                                elif text == "Confirm":
                                    if await btn.is_visible():
                                        print(f"     ✅ Clicking Confirm (text match)")
                                        await btn.click()
                                        self.confirm_count += 1
                                        actions_this_round += 1
                                        await self.human_delay(2, 4)
                            except:
                                continue
                    except:
                        pass
                    
                    print(f"  📊 This round: {actions_this_round} actions")
                    print(f"  📈 Total: {self.add_count} Add Friend, {self.confirm_count} Confirm")
                    
                    if actions_this_round == 0:
                        print("  ⚠️  No buttons found, scrolling...")
                    
                    # Scroll down
                    try:
                        await page.evaluate("window.scrollBy(0, 400)")
                    except:
                        pass
                    
                    await self.human_delay(3, 5)
                    
            except KeyboardInterrupt:
                print("\n\n⏹️  Stopped by user (Ctrl+C)")
            
            print("\n" + "="*60)
            print("✅ BOT FINISHED")
            print(f"   Add Friend clicked: {self.add_count}")
            print(f"   Confirm clicked: {self.confirm_count}")
            print(f"   Total actions: {self.add_count + self.confirm_count}")
            print("="*60)
            
            print("\n   Closing browser in 5 seconds...")
            await asyncio.sleep(5)
            await browser.close()

if __name__ == "__main__":
    bot = FBFriendBot()
    asyncio.run(bot.run())
