import asyncio
import json
import random
from playwright.async_api import async_playwright
import sys
import os
import ctypes

# Ensure logs are visible immediately in the terminal
def log(msg):
    print(msg, flush=True)

# Prevent Windows from sleeping while the bot is running
def prevent_sleep():
    if sys.platform == 'win32':
        log("   ⚡ Preventing system sleep...")
        # ES_CONTINUOUS | ES_SYSTEM_REQUIRED | ES_DISPLAY_REQUIRED
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001 | 0x00000002)

def allow_sleep():
    if sys.platform == 'win32':
        log("   💤 Re-enabling system sleep...")
        # ES_CONTINUOUS
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class FBClicker:
    def __init__(self, config_path="fb_config.json"):
        if not os.path.exists(config_path):
            # Try looking in the script's directory
            script_dir = os.path.dirname(os.path.abspath(__file__))
            config_path = os.path.join(script_dir, "fb_config.json")
            
        with open(config_path, "r") as f:
            self.config = json.load(f)
        self.count = 0
        self.confirm_count = 0

    async def human_delay(self, min_sec=1, max_sec=3):
        await asyncio.sleep(random.uniform(min_sec, max_sec))

    async def clear_interruptions(self, page):
        """Dismisses calls, chat windows, and popups that block the screen."""
        try:
            # 1. Close Messenger Chat Windows
            chat_selectors = [
                '[aria-label="Close chat"]',
                '[aria-label="Close Messenger"]',
                '[aria-label="Close"]',
                'div[role="button"]:has-text("Close")'
            ]
            for selector in chat_selectors:
                btns = await page.query_selector_all(selector)
                for btn in btns:
                    try:
                        if await btn.is_visible():
                            # SAFETY CHECK: Never click "Cancel Request"
                            inner_text = await btn.evaluate('el => el.innerText')
                            if "Cancel Request" in inner_text or "Friend Request Sent" in inner_text:
                                continue
                            
                            await btn.click()
                            log(f"   💬 Closed a chat/messenger popup (Selector: {selector}).")
                            await asyncio.sleep(0.5)
                    except: continue
            
            # 2. Decline/End Incoming Calls (Aggressive)
            call_selectors = [
                '[aria-label="Decline"]', 
                '[aria-label="End call"]', 
                '[aria-label="Ignore"]', 
                '[aria-label="Reject"]',
                '[aria-label="Hang up"]',
                'button:has-text("Decline")',
                'button:has-text("End call")',
                'button:has-text("Reject")',
                'button:has-text("End Call")',
                'button:has-text("Ignore")',
                'div[role="button"]:has-text("Decline")'
            ]
            
            for selector in call_selectors:
                btns = await page.query_selector_all(selector)
                for btn in btns:
                    try:
                        # Extra check: only click if it's visible and not a friend request button
                        if await btn.is_visible():
                            inner_text = await btn.evaluate('el => el.innerText')
                            if "Cancel Request" in inner_text or "Friend Request Sent" in inner_text:
                                continue

                            await btn.click()
                            log(f"   ⛔ Dismissed a call/interruption (Selector: {selector}).")
                            await asyncio.sleep(1)
                    except: continue

            # 3. General Popups (Not now, Dismiss, Wait, etc.)
            # Specifically exclude "Cancel" unless it's a generic popup
            dismiss_text = ["Not now", "Dismiss", "Maybe later", "Close", "Wait", "No thanks"]
            for text in dismiss_text:
                btns = await page.query_selector_all(f'text="{text}"')
                btns += await page.query_selector_all(f'button:has-text("{text}")')
                btns += await page.query_selector_all(f'div[role="button"]:has-text("{text}")')
                for btn in btns:
                    try:
                        if await btn.is_visible():
                            inner_text = await btn.evaluate('el => el.innerText')
                            if "Cancel Request" in inner_text or "Friend Request Sent" in inner_text:
                                continue

                            await btn.click()
                            log(f"   🔔 Dismissed popup: {text}")
                            await asyncio.sleep(0.5)
                    except: continue

            # Handle "Cancel" button ONLY if it's not a "Cancel Request" button
            cancel_btns = await page.query_selector_all('text="Cancel"')
            cancel_btns += await page.query_selector_all('button:has-text("Cancel")')
            cancel_btns += await page.query_selector_all('div[role="button"]:has-text("Cancel")')
            for btn in cancel_btns:
                try:
                    if await btn.is_visible():
                        btn_text = await btn.evaluate('el => el.innerText')
                        # EXCLUDE "Cancel Request" or anything that looks like a friend request action
                        if "Cancel Request" not in btn_text and btn_text.strip().lower() == "cancel":
                            # Check if it's inside a dialog or popup (Messenger/Call)
                            # Buttons in Facebook dialogs usually have a specific container
                            is_in_dialog = await btn.evaluate('''el => {
                                const parent = el.closest('[role="dialog"], [role="menu"], .fbMessengerCallPopup');
                                return !!parent;
                            }''')
                            if is_in_dialog:
                                await btn.click()
                                log("   🔔 Dismissed specific 'Cancel' popup.")
                                await asyncio.sleep(0.5)
                except: continue
        except: pass

    async def click_buttons(self, page, only_confirm=False, only_add=False, limit=0):
        """Scans and clicks buttons, scrolling if necessary to reach the limit."""
        await self.clear_interruptions(page)
        
        btn_type = 'CONFIRM' if only_confirm else 'ADD FRIEND'
        log(f"\n🔍 Scanning for {btn_type} (Target: {limit})...")
        
        round_clicks = 0
        max_scrolls = 30 # Increased safety break
        scrolls = 0
        
        while round_clicks < limit and scrolls < max_scrolls:
            # Find current visible buttons
            targets = []
            if only_confirm:
                targets = await page.query_selector_all('div[role="button"]:has-text("Confirm")')
                targets += await page.query_selector_all('[aria-label="Confirm"]')
            elif only_add:
                targets = await page.query_selector_all('div[role="button"]:has-text("Add Friend")')
                targets += await page.query_selector_all('div[role="button"]:has-text("Add friend")')
                targets += await page.query_selector_all('[aria-label="Add Friend"]')

            found_in_view = 0
            for btn in targets:
                if round_clicks >= limit: break
                try:
                    # Check for interruptions BEFORE every click attempt
                    await self.clear_interruptions(page)
                    
                    if await btn.is_visible():
                        # Verify the button is NOT "Cancel Request" or "Friend Request Sent" already
                        btn_text = await btn.evaluate('el => el.innerText')
                        if "Cancel Request" in btn_text or "Friend Request Sent" in btn_text:
                            log(f"   ⏭️ Skipping already sent request button.")
                            continue

                        # Random delay before click to look human
                        await self.human_delay(3, 7)
                        await btn.click()
                        
                        if only_confirm: self.confirm_count += 1
                        else: self.count += 1
                        
                        round_clicks += 1
                        found_in_view += 1
                        log(f"   🎯 Clicked {btn_type} #{round_clicks}/{limit}")
                        
                        # Verify if the text changed to "Cancel Request" or "Friend Request Sent"
                        await asyncio.sleep(2)
                        new_text = await btn.evaluate('el => el.innerText')
                        if "Cancel Request" in new_text or "Friend Request Sent" in new_text:
                            log(f"   ✅ Request successfully verified (Text: {new_text.strip()})")
                        
                        # Check for interruptions AFTER every click
                        await self.clear_interruptions(page)
                except: continue

            if round_clicks < limit:
                log(f"   ⏬ Still need {limit - round_clicks} more. Scrolling down...")
                await page.evaluate("window.scrollBy(0, 800)")
                await asyncio.sleep(3)
                await self.clear_interruptions(page)
                scrolls += 1
                
                # If we scrolled but found nothing new, break early
                if found_in_view == 0 and scrolls > 3:
                    log("   ⚠️ No more buttons found after scrolling. Moving to next stage.")
                    break
        
        return round_clicks

    async def run(self):
        log("\n" + "="*60)
        log("FACEBOOK STABLE CLICKER - HUMAN LOOP V3.2")
        log("="*60)
        
        prevent_sleep()
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False, args=["--start-maximized"])
            session_file = "fb_session.json"
            if not os.path.exists(session_file):
                script_dir = os.path.dirname(os.path.abspath(__file__))
                session_file = os.path.join(script_dir, "fb_session.json")
            
            if os.path.exists(session_file):
                log(f"   📂 Loading saved session from {session_file}...")
                context = await browser.new_context(storage_state=session_file, viewport=None)
            else:
                context = await browser.new_context(viewport=None)
                
            page = await context.new_page()
            
            try:
                log("   🌐 Going to Facebook Home...")
                await page.goto("https://www.facebook.com", wait_until="load", timeout=60000)
                await self.clear_interruptions(page)
            except Exception as e:
                log(f"   ⚠️ Initial navigation error: {e}. Retrying...")
                await page.goto("https://www.facebook.com", wait_until="load")

            # Login Detection
            log("\n[1] Checking login status...")
            await asyncio.sleep(5)
            is_logged_in = await page.query_selector('[aria-label="Home"]') or await page.query_selector('[aria-label="Your profile"]')
            
            if not is_logged_in:
                log("\n🔐 Login required. Please log in manually in the browser...")
                while not is_logged_in:
                    await asyncio.sleep(5)
                    is_logged_in = await page.query_selector('[aria-label="Home"]')
                log("   ✅ Login detected! Saving session...")
                await context.storage_state(path=session_file)

            log("\n🚀 BOT ACTIVE!")
            
            try:
                loop_count = 0
                while True:
                    loop_count += 1
                    log(f"\n{'='*25} LOOP {loop_count} {'='*25}")

                    # --- STAGE 1: CONFIRM (5-15 random) ---
                    target_confirm = random.randint(15,25)
                    try:
                        log(f"\n[STAGE 1] Navigating to Friend Requests...")
                        await page.goto("https://www.facebook.com/friends/requests", wait_until="load")
                        await asyncio.sleep(5)
                        await self.clear_interruptions(page)
                        await self.click_buttons(page, only_confirm=True, limit=target_confirm)
                    except Exception as e: log(f"   ⚠️ Stage 1 Error: {e}")

                    # --- STAGE 2: ADD (Suggestions - /friends/suggestions) ---
                    target_add = random.randint(0, 2)
                    try:
                        log(f"\n[STAGE 2] Navigating to Friend Suggestions...")
                        await page.goto("https://www.facebook.com/friends/suggestions", wait_until="load")
                        await asyncio.sleep(5)
                        await self.clear_interruptions(page)
                        await self.click_buttons(page, only_add=True, limit=target_add)
                    except Exception as e: log(f"   ⚠️ Stage 2 Error: {e}")

                    # --- STAGE 2.5: ADDITIONAL SUGGESTIONS (/suggestions) ---
                    # REMOVED Stage 2.5 to avoid "Content not available" errors.

                    # --- STAGE 3: HOME SCROLL (2-5 min) ---
                    log("\n[STAGE 3] Human Behavior Simulation (Home Feed)...")
                    try:
                        await page.goto("https://www.facebook.com/", wait_until="load")
                        await asyncio.sleep(5)
                        await self.clear_interruptions(page)

                        duration = random.uniform(2, 5)
                        log(f"   🌀 Browsing feed for {duration:.1f} minutes...")
                        end_time = asyncio.get_event_loop().time() + (duration * 60)
                        
                        while asyncio.get_event_loop().time() < end_time:
                            if page.is_closed(): break
                            # Scroll and ALWAYS check for interruptions
                            await page.evaluate(f"window.scrollBy(0, {random.randint(400, 800)})")
                            await self.clear_interruptions(page)
                            await self.human_delay(6, 15)
                    except Exception as e: log(f"   ⚠️ Stage 3 Error: {e}")

                    log(f"\n✅ Loop {loop_count} finished. Resuming cycle...")

            except KeyboardInterrupt:
                log("\nStopped.")
            finally:
                allow_sleep()
            
            log("\nBrowser will stay open. Close it manually when done.")
            while not page.is_closed():
                await asyncio.sleep(10)

if __name__ == "__main__":
    bot = FBClicker()
    asyncio.run(bot.run())
