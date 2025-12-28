"""
FACEBOOK FRIEND BOT - FINAL WORKING VERSION
Just clicks Add Friend and Confirm buttons automatically
"""
import asyncio
import json
import random
from playwright.async_api import async_playwright

class SimpleFBBot:
    def __init__(self):
        with open("fb_config.json") as f:
            self.config = json.load(f)
        self.add_count = 0
        self.confirm_count = 0

    async def run(self):
        print("\n" + "="*60)
        print("FACEBOOK FRIEND BOT")
        print("="*60)
        
        async with async_playwright() as p:
            print("\n🚀 Opening browser...")
            browser = await p.chromium.launch(headless=False, args=["--start-maximized"])
            page = await browser.new_page()
            
            print("📱 Going to Facebook...")
            await page.goto("https://www.facebook.com")
            await asyncio.sleep(5)
            
            print("\n" + "="*60)
            print("⏰ You have 30 seconds to login and navigate to your page")
            print("="*60 + "\n")
            
            for i in range(6):
                print(f"   Starting in {30 - i*5} seconds...")
                await asyncio.sleep(5)
            
            print("\n🤖 BOT ACTIVE - Clicking buttons!\n")
            
            for round_num in range(1, 50):
                print(f"Round {round_num}:")
                actions = 0
                
                # Find all buttons
                buttons = await page.query_selector_all('div[role="button"]')
                
                for btn in buttons:
                    try:
                        text = await btn.inner_text()
                        text = text.strip()
                        
                        if text in ["Add Friend", "Add friend"]:
                            print(f"  ✅ Add Friend")
                            await btn.click()
                            self.add_count += 1
                            actions += 1
                            await asyncio.sleep(random.uniform(2, 4))
                        
                        elif text == "Confirm":
                            print(f"  ✅ Confirm")
                            await btn.click()
                            self.confirm_count += 1
                            actions += 1
                            await asyncio.sleep(random.uniform(2, 4))
                    except:
                        continue
                
                print(f"  📊 Total: {self.add_count} added, {self.confirm_count} confirmed\n")
                
                # Scroll
                await page.evaluate("window.scrollBy(0, 400)")
                await asyncio.sleep(random.uniform(3, 5))
                
                if self.add_count + self.confirm_count >= self.config.get("daily_request_limit", 100):
                    break
            
            print(f"\n✅ DONE: {self.add_count} added, {self.confirm_count} confirmed")
            await asyncio.sleep(5)
            await browser.close()

if __name__ == "__main__":
    bot = SimpleFBBot()
    asyncio.run(bot.run())
