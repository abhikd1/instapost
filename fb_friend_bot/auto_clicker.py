import asyncio
import json
import random
from playwright.async_api import async_playwright
import sys
import os

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class FBAutoClicker:
    def __init__(self, config_path="fb_config.json"):
        with open(config_path, "r") as f:
            self.config = json.load(f)
        self.count = 0
        self.confirm_count = 0
        self.processed_names = set()
        self.session_dir = "./fb_session_data"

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

    async def click_buttons_on_page(self, page):
        """Click all Add Friend and Confirm buttons on current page, prioritizing Confirm buttons."""
        print("\n🔍 Scanning page for buttons...")
        
        actions = 0
        
        # 1. Identify all buttons on the page
        all_buttons = await page.query_selector_all('div[role="button"]')
        
        confirm_buttons = []
        add_friend_buttons = []
        
        # Selectors for aria-labels
        confirm_selectors = ['[aria-label="Confirm"]', '[aria-label="confirm"]']
        add_selectors = ['[aria-label="Add Friend"]', '[aria-label="Add friend"]']
        
        # Collect buttons by aria-label
        for s in confirm_selectors:
            confirm_buttons.extend(await page.query_selector_all(s))
        for s in add_selectors:
            add_friend_buttons.extend(await page.query_selector_all(s))
            
        # Collect buttons by text match
        for btn in all_buttons:
            try:
                if not await btn.is_visible():
                    continue
                text = (await btn.inner_text()).strip()
                if text == "Confirm" and btn not in confirm_buttons:
                    confirm_buttons.append(btn)
                elif text in ["Add Friend", "Add friend"] and btn not in add_friend_buttons:
                    add_friend_buttons.append(btn)
            except:
                continue

        # Filter to unique, visible buttons
        visible_confirms = [b for b in set(confirm_buttons) if await b.is_visible()]
        visible_adds = [b for b in set(add_friend_buttons) if await b.is_visible()]

        # 2. PRIORITIZE CONFIRM BUTTONS
        if visible_confirms:
            print(f"   🎯 Found {len(visible_confirms)} Confirm buttons. Prioritizing these...")
            for btn in visible_confirms:
                try:
                    await self.human_mouse_move(page, btn)
                    print(f"   ✓ Clicking Confirm button...")
                    await btn.click()
                    self.confirm_count += 1
                    actions += 1
                    await self.human_delay(2, 4)
                except:
                    continue
            # Return after processing confirms to re-scan if needed
            return actions

        # 3. ONLY IF NO CONFIRMS, click Add Friend
        if visible_adds:
            print(f"   👤 No Confirm buttons found. Clicking {len(visible_adds)} Add Friend buttons...")
            for btn in visible_adds:
                try:
                    await self.human_mouse_move(page, btn)
                    print(f"   ✓ Clicking Add Friend button...")
                    await btn.click()
                    self.count += 1
                    actions += 1
                    await self.human_delay(2, 4)
                except:
                    continue
        
        return actions

    async def run(self):
        print("\n" + "="*60)
        print("FACEBOOK AUTO-CLICKER - SESSION MANAGED")
        print("="*60)
        
        async with async_playwright() as p:
            print(f"\n[1] Launching browser...")
            
            browser = await p.chromium.launch(headless=False, args=["--start-maximized"])
            
            # Check if session file exists
            session_file = "fb_session.json"
            if os.path.exists(session_file):
                print(f"   📂 Loading saved session from {session_file}...")
                context = await browser.new_context(storage_state=session_file, viewport=None)
            else:
                print("   🆕 No saved session found. Starting fresh.")
                context = await browser.new_context(viewport=None)
            
            page = await context.new_page()
            await page.bring_to_front()
            
            # Check if logged in
            print("\n[2] Checking login status...")
            await page.goto("https://www.facebook.com")
            await self.human_delay(3, 5)
            
            is_logged_in = False
            login_indicators = [
                '[aria-label="Home"]',
                'div[role="navigation"]',
                '[aria-label="Your profile"]'
            ]
            
            for indicator in login_indicators:
                if await page.query_selector(indicator):
                    is_logged_in = True
                    print("   ✓ Already logged in! Reusing session.")
                    break
            
            if not is_logged_in:
                print("\n" + "="*60)
                print("⚠️  NOT LOGGED IN")
                print("Please log in to Facebook in the browser window.")
                print("The bot will auto-detect when you're logged in and SAVE your session.")
                print("="*60)
                
                # Wait for login (auto-detect)
                max_wait = 300  # 5 minutes for manual login
                waited = 0
                while waited < max_wait and not is_logged_in:
                    await asyncio.sleep(5)
                    waited += 5
                    for indicator in login_indicators:
                        if await page.query_selector(indicator):
                            is_logged_in = True
                            print("\n   ✓ Login detected! Saving session for next time...")
                            # Save the storage state!
                            await context.storage_state(path=session_file)
                            print(f"   💾 Session saved to {session_file}")
                            break
                    if not is_logged_in:
                        print(f"   Waiting for login... ({waited}s)")
            
            if not is_logged_in:
                print("\n   ❌ Login timeout. Please restart and login faster.")
                await browser.close()
                return
            
            # Main loop - just click buttons on whatever page is open
            print("\n[3] Starting Auto-Clicker...")
            print("   The bot prioritized 'Confirm' buttons.")
            print("   Only if no 'Confirm' is visible, it will click 'Add Friend'.")
            print("   Navigate to any Facebook page and it will work there.")
            print("   Press Ctrl+C to stop\n")
            
            round_num = 0
            no_action_rounds = 0
            
            try:
                while self.add_count + self.confirm_count < self.config.get("daily_request_limit", 100):
                    if page.is_closed():
                        print("\n   ⚠️  Page closed! Re-opening a new page...")
                        page = await context.new_page()
                        await page.goto("https://www.facebook.com")
                        await asyncio.sleep(5)

                    round_num += 1
                    print(f"\n--- Round {round_num} ---")
                    
                    try:
                        # Click all visible buttons on current page
                        actions = await self.click_buttons_on_page(page)
                        
                        if actions == 0:
                            no_action_rounds += 1
                            print(f"   No buttons found this round ({no_action_rounds}/3)")
                            
                            if no_action_rounds >= 3:
                                print("\n   ℹ️  No buttons found for 3 rounds. Try scrolling or navigating.")
                                no_action_rounds = 0
                        else:
                            no_action_rounds = 0
                        
                        # Scroll down
                        try:
                            await page.evaluate("window.scrollBy(0, 400)")
                            await self.human_delay(2, 3)
                        except:
                            pass
                    except Exception as loop_e:
                        print(f"   ⚠️  Error in round: {loop_e}. Continuing...")
                        await asyncio.sleep(5)
                    
                    print(f"   📊 Progress: {self.count} added, {self.confirm_count} confirmed")
                    await self.human_delay(3, 5)
                    
            except KeyboardInterrupt:
                print("\n\n   ⏹️  Stopped by user")
            except Exception as e:
                print(f"\n   🛑 Critical Error: {e}")
            
            print("\n" + "="*60)
            print("✅ FINISHED / PAUSED")
            print(f"   Add Friend Sent: {self.count}")
            print(f"   Confirm Clicked: {self.confirm_count}")
            print("   Browser will REMAIN OPEN so you can see results.")
            print("="*60)
            
            # Keep browser open for a long time at the end
            while True:
                await asyncio.sleep(60)

if __name__ == "__main__":
    bot = FBAutoClicker()
    asyncio.run(bot.run())
