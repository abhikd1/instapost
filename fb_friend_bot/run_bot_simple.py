import asyncio
import json
import random
from playwright.async_api import async_playwright
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class FBBot:
    def __init__(self, config_path="fb_config.json"):
        with open(config_path, "r") as f:
            self.config = json.load(f)
        self.count = 0
        self.confirm_count = 0
        self.processed_names = set()

    async def human_delay(self, min_sec=1, max_sec=3):
        """Mimic human-like delays"""
        await asyncio.sleep(random.uniform(min_sec, max_sec))

    async def human_mouse_move(self, page, element):
        """Simulate human-like mouse movement"""
        try:
            box = await element.bounding_box()
            if box:
                x = box['x'] + random.uniform(box['width'] * 0.3, box['width'] * 0.7)
                y = box['y'] + random.uniform(box['height'] * 0.3, box['height'] * 0.7)
                await page.mouse.move(x, y)
                await self.human_delay(0.2, 0.5)
        except:
            pass

    async def run(self, post_url):
        print("\n" + "="*60)
        print("FACEBOOK BOT - SIMPLE & RELIABLE MODE")
        print("="*60)
        
        async with async_playwright() as p:
            # Simple browser launch - no persistence
            browser = await p.chromium.launch(
                headless=False,
                args=["--start-maximized"]
            )
            context = await browser.new_context(
                viewport=None,
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            page = await context.new_page()
            
            # --- MANUAL LOGIN ---
            print("\n[1] Opening Facebook...")
            await page.goto("https://www.facebook.com")
            await self.human_delay(3, 4)
            
            print("\n" + "="*60)
            print("PLEASE LOG IN TO FACEBOOK MANUALLY IN THE BROWSER")
            print("Complete any security checks if needed")
            print("Press ENTER here when you're logged in and ready...")
            print("="*60)
            input()
            
            # --- GO TO POST ---
            print(f"\n[2] Navigating to Post...")
            await page.goto(post_url)
            await self.human_delay(5, 7)
            
            # --- OPEN REACTIONS DIALOG ---
            print("\n[3] Opening Reactions Dialog...")
            print("   Please MANUALLY click on the reactions count to open the list")
            print("   Press ENTER when the reactions dialog is open...")
            input()
            
            # --- MAIN LOOP ---
            print("\n[4] Starting to click Add Friend and Confirm buttons...")
            print("   Bot will run until limit reached or you press Ctrl+C")
            
            no_action_rounds = 0
            
            while self.count < self.config.get("daily_request_limit", 100):
                try:
                    # Find reactions dialog
                    dialogs = await page.query_selector_all('div[role="dialog"]')
                    active_dialog = None
                    
                    for d in dialogs:
                        tabs = await d.query_selector_all('div[role="tab"]')
                        if len(tabs) >= 2:
                            active_dialog = d
                            break
                    
                    if not active_dialog:
                        print("   [!] Dialog not found. Please keep it open!")
                        await asyncio.sleep(3)
                        continue
                    
                    # Get all profile rows
                    rows = await active_dialog.query_selector_all('div[role="listitem"]')
                    print(f"   Scanning {len(rows)} profiles...")
                    
                    actions_this_round = 0
                    
                    for row in rows:
                        if self.count >= self.config.get("daily_request_limit", 100):
                            break
                        
                        try:
                            text = await row.inner_text()
                            lines = [l.strip() for l in text.split('\n') if l.strip()]
                            name = lines[0] if lines else "Unknown"
                            
                            if name in self.processed_names:
                                continue
                            
                            if "Friends" in text or "Request sent" in text or "Pending" in text:
                                self.processed_names.add(name)
                                continue
                            
                            # Hover to reveal buttons
                            await row.hover()
                            await self.human_delay(0.5, 1)
                            
                            # Try Add Friend
                            add_friend_btn = None
                            for selector in ['[aria-label="Add Friend"]', '[aria-label="Add friend"]', 'div[role="button"]:has-text("Add Friend")']:
                                btn = await row.query_selector(selector)
                                if btn and await btn.is_visible():
                                    add_friend_btn = btn
                                    break
                            
                            if add_friend_btn:
                                await self.human_mouse_move(page, add_friend_btn)
                                print(f"      ✓ [ADD] {name}")
                                await add_friend_btn.click()
                                self.count += 1
                                actions_this_round += 1
                                self.processed_names.add(name)
                                await self.human_delay(2, 4)
                                continue
                            
                            # Try Confirm
                            confirm_btn = None
                            for selector in ['[aria-label="Confirm"]', 'div[role="button"]:has-text("Confirm")']:
                                btn = await row.query_selector(selector)
                                if btn and await btn.is_visible():
                                    confirm_btn = btn
                                    break
                            
                            if confirm_btn:
                                await self.human_mouse_move(page, confirm_btn)
                                print(f"      ✓ [CONFIRM] {name}")
                                await confirm_btn.click()
                                self.confirm_count += 1
                                actions_this_round += 1
                                self.processed_names.add(name)
                                await self.human_delay(2, 4)
                                continue
                            
                            self.processed_names.add(name)
                            
                        except Exception as e:
                            continue
                    
                    # Scroll
                    try:
                        scrollable = await active_dialog.query_selector('[role="tabpanel"]') or active_dialog
                        await scrollable.evaluate("e => e.scrollBy(0, 400)")
                        await self.human_delay(2, 3)
                    except:
                        pass
                    
                    # Check progress
                    if actions_this_round == 0:
                        no_action_rounds += 1
                        if no_action_rounds >= 5:
                            print("   No more actions available. Done!")
                            break
                    else:
                        no_action_rounds = 0
                    
                    print(f"   Progress: {self.count} added, {self.confirm_count} confirmed")
                    
                except KeyboardInterrupt:
                    print("\n   Stopped by user")
                    break
                except Exception as e:
                    print(f"   Error: {str(e)[:100]}")
                    await asyncio.sleep(2)
            
            print("\n" + "="*60)
            print(f"✓ COMPLETED!")
            print(f"  Friend Requests Sent: {self.count}")
            print(f"  Friend Requests Confirmed: {self.confirm_count}")
            print(f"  Total Processed: {len(self.processed_names)}")
            print("="*60)
            
            print("\nPress ENTER to close browser...")
            input()
            await browser.close()

if __name__ == "__main__":
    bot = FBBot()
    target = bot.config.get("target_post_url") or "https://www.facebook.com/share/p/1TVUqTV6rA/"
    asyncio.run(bot.run(target))
