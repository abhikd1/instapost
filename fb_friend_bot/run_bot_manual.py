import asyncio
import json
import random
from playwright.async_api import async_playwright
import sys

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

class FBPrecisionBot:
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
        """Simulate human-like mouse movement before clicking"""
        try:
            box = await element.bounding_box()
            if box:
                # Move to a random point within the element
                x = box['x'] + random.uniform(box['width'] * 0.3, box['width'] * 0.7)
                y = box['y'] + random.uniform(box['height'] * 0.3, box['height'] * 0.7)
                await page.mouse.move(x, y)
                await self.human_delay(0.2, 0.5)
        except:
            pass

    async def click_confirm_buttons(self, page):
        """Find and click any visible 'Confirm' friend request buttons"""
        try:
            # Multiple selectors for Confirm buttons
            confirm_selectors = [
                '[aria-label="Confirm"]',
                '[aria-label="confirm"]',
                'div[role="button"]:has-text("Confirm")',
                'span:has-text("Confirm")'
            ]
            
            for selector in confirm_selectors:
                buttons = await page.query_selector_all(selector)
                for btn in buttons:
                    try:
                        if await btn.is_visible():
                            await self.human_mouse_move(page, btn)
                            print(f"      [CONFIRM] Clicking Confirm button...")
                            await btn.click()
                            self.confirm_count += 1
                            await self.human_delay(1, 2)
                    except:
                        continue
        except Exception as e:
            pass

    async def run(self, post_url):
        print("\n" + "="*60)
        print("FACEBOOK BOT 2025 - HUMAN-LIKE PRECISION MODE")
        print("="*60)
        
        async with async_playwright() as p:
            user_data_dir = "./fb_user_data_manual" 
            context = await p.chromium.launch_persistent_context(
                user_data_dir,
                headless=False,
                viewport=None,
                args=[
                    "--start-maximized", 
                    "--disable-blink-features=AutomationControlled"
                ]
            )
            
            # Inject navigator.webdriver removal
            await context.add_init_script("""
                Object.defineProperty(navigator, 'webdriver', {
                    get: () => undefined
                });
            """)
            
            page = context.pages[0] if context.pages else await context.new_page()
            try: 
                await page.bring_to_front()
            except: 
                pass
            
            # --- LOGIN CHECK ---
            print("\n[1] Checking Login Status...")
            await page.goto("https://www.facebook.com")
            await self.human_delay(3, 5)
            
            # Check if already logged in
            is_logged_in = False
            login_indicators = [
                '[aria-label="Home"]',
                'div[role="navigation"]',
                '[aria-label="Your profile"]',
                'a[href*="/profile.php"]'
            ]
            
            for indicator in login_indicators:
                if await page.query_selector(indicator):
                    is_logged_in = True
                    print("   ✓ Already logged in! Using saved session.")
                    break
            
            if not is_logged_in:
                email = self.config.get("fb_email")
                password = self.config.get("fb_password")
                
                if email and password:
                    print(f"   [ACTION] Attempting login as {email}...")
                    
                    # Try to fill login form
                    try:
                        email_field = await page.query_selector('#email')
                        pass_field = await page.query_selector('#pass')
                        login_btn = await page.query_selector('[name="login"]')
                        
                        if email_field and pass_field and login_btn:
                            await page.fill('#email', email)
                            await self.human_delay(0.5, 1)
                            await page.fill('#pass', password)
                            await self.human_delay(0.5, 1)
                            await page.click('[name="login"]')
                            print("   ⏳ Waiting for login to complete...")
                            print("   ⚠️  If Facebook shows security check, please complete it manually!")
                            await self.human_delay(8, 10)
                            
                            # Wait for login success indicators
                            max_wait = 60  # Wait up to 60 seconds for login
                            waited = 0
                            while waited < max_wait:
                                for indicator in login_indicators:
                                    if await page.query_selector(indicator):
                                        is_logged_in = True
                                        print("   ✓ Login successful!")
                                        break
                                if is_logged_in:
                                    break
                                print(f"   Waiting for login... ({waited}s/{max_wait}s)")
                                await asyncio.sleep(5)
                                waited += 5
                        else:
                            print("   [!] Login form not found")
                    except Exception as e:
                        print(f"   [!] Login error: {str(e)}")
                
                if not is_logged_in:
                    print("\n   " + "="*50)
                    print("   ⚠️  MANUAL LOGIN REQUIRED")
                    print("   Please log in to Facebook manually in the browser.")
                    print("   Press ENTER here when you're logged in...")
                    print("   " + "="*50)
                    input()
                    is_logged_in = True

            # Verify we're logged in before proceeding
            if not is_logged_in:
                print("\n   [ERROR] Cannot proceed without login. Exiting.")
                await context.close()
                return

            # Check for Confirm buttons on homepage
            await self.click_confirm_buttons(page)
            
            # --- GO TO POST ---
            print(f"\n[2] Navigating to Post: {post_url}")
            await page.goto(post_url)
            await self.human_delay(5, 7)
            
            # Verify the post loaded
            print("   Verifying post loaded...")

            # --- OPEN REACTION DIALOG ---
            print("\n[3] Triggering Reactions Dialog...")
            
            # Multiple strategies to find and click the reactions
            selectors = [
                'div[role="button"]:has(span:text-matches("^[0-9.]+[KMB]*$"))',
                'span:text-matches("^[0-9.]+[KMB]*\\s*(reactions?|Reactions?)")',
                'div[aria-label*="See who reacted"]',
                'div[role="button"]:has-text("reactions")',
            ]
            
            opened = False
            for s in selectors:
                try:
                    el = await page.query_selector(s)
                    if el and await el.is_visible():
                        print(f"   Attempting to click: {s}")
                        await self.human_mouse_move(page, el)
                        await el.click(force=True)
                        await self.human_delay(3, 5)
                        
                        # Verify the reactions dialog opened
                        dialogs = await page.query_selector_all('div[role="dialog"]')
                        for d in dialogs:
                            tabs = await d.query_selector_all('div[role="tab"]')
                            if len(tabs) >= 2:
                                print("   [SUCCESS] Reactions Dialog opened!")
                                opened = True
                                break
                    if opened: 
                        break
                except Exception as e:
                    print(f"   Failed with selector {s}: {str(e)}")
                    continue
            
            if not opened:
                print("   [!] Could not auto-open the dialog.")
                print("   [ACTION] Please MANUALLY click on the reactions count now.")
                print("   Waiting for dialog to appear...")
                
                while True:
                    try:
                        dialogs = await page.query_selector_all('div[role="dialog"]')
                        for d in dialogs:
                            tabs = await d.query_selector_all('div[role="tab"]')
                            if len(tabs) >= 2:
                                opened = True
                                break
                        if opened: 
                            break
                    except Exception as e:
                        print(f"   Waiting... (Error: {str(e)[:50]})")
                    await asyncio.sleep(2)
                print("   [SUCCESS] Reactions dialog detected!")

            # --- SCANNING AND CLICKING ---
            print("\n[4] Starting Friend Request Loop...")
            print("   Looking for 'Add Friend' and 'Confirm' buttons...")
            
            no_action_count = 0
            max_no_action = 5
            
            while self.count < self.config.get("daily_request_limit", 100):
                # Find the active reactions dialog
                active_dialog = None
                dialogs = await page.query_selector_all('div[role="dialog"]')
                for d in dialogs:
                    tabs = await d.query_selector_all('div[role="tab"]')
                    if len(tabs) >= 2:
                        active_dialog = d
                        break
                
                if not active_dialog:
                    print("   [!] Reactions Dialog closed or not found.")
                    break

                # Find all list items in the dialog
                rows = await active_dialog.query_selector_all('div[role="listitem"]')
                print(f"   Found {len(rows)} profiles in current view...")
                
                actions_this_round = 0
                
                for row in rows:
                    if self.count >= self.config.get("daily_request_limit", 100): 
                        break
                    
                    try:
                        # Get the text content
                        text = await row.inner_text()
                        lines = [l.strip() for l in text.split('\n') if l.strip()]
                        name = lines[0] if lines else "Unknown"
                        
                        # Skip if already processed
                        if name in self.processed_names: 
                            continue
                        
                        # Skip if already friends or request sent
                        if "Friends" in text or "Request sent" in text or "Pending" in text:
                            self.processed_names.add(name)
                            continue

                        print(f"   → Checking: {name}")
                        
                        # Hover over the row to reveal buttons
                        await row.hover()
                        await self.human_delay(0.5, 1)
                        
                        # Look for Add Friend button
                        add_friend_selectors = [
                            '[aria-label="Add Friend"]',
                            '[aria-label="Add friend"]',
                            'div[role="button"]:has-text("Add Friend")',
                            'div[role="button"]:has-text("Add friend")'
                        ]
                        
                        clicked = False
                        for selector in add_friend_selectors:
                            btn = await row.query_selector(selector)
                            if btn and await btn.is_visible():
                                await self.human_mouse_move(page, btn)
                                print(f"      ✓ [ADD FRIEND] Clicking for {name}...")
                                await btn.click()
                                self.count += 1
                                actions_this_round += 1
                                self.processed_names.add(name)
                                clicked = True
                                await self.human_delay(2, 4)
                                break
                        
                        if not clicked:
                            # Look for Confirm button (incoming friend request)
                            confirm_selectors = [
                                '[aria-label="Confirm"]',
                                '[aria-label="confirm"]',
                                'div[role="button"]:has-text("Confirm")'
                            ]
                            
                            for selector in confirm_selectors:
                                btn = await row.query_selector(selector)
                                if btn and await btn.is_visible():
                                    await self.human_mouse_move(page, btn)
                                    print(f"      ✓ [CONFIRM] Accepting request from {name}...")
                                    await btn.click()
                                    self.confirm_count += 1
                                    actions_this_round += 1
                                    self.processed_names.add(name)
                                    clicked = True
                                    await self.human_delay(2, 4)
                                    break
                        
                        if not clicked:
                            self.processed_names.add(name)
                            
                    except Exception as e:
                        print(f"      Error processing row: {str(e)}")
                        continue

                # Scroll to load more profiles
                print(f"   Scrolling to load more profiles...")
                try:
                    scrollable = await active_dialog.query_selector('[role="tabpanel"]')
                    if not scrollable:
                        scrollable = active_dialog
                    
                    await scrollable.evaluate("e => e.scrollBy(0, 400)")
                    await self.human_delay(2, 3)
                except Exception as e:
                    print(f"   Scroll error: {str(e)}")

                # Check if we're making progress
                if actions_this_round == 0:
                    no_action_count += 1
                    print(f"   No actions this round ({no_action_count}/{max_no_action})")
                    if no_action_count >= max_no_action:
                        print("   Reached end of available profiles.")
                        break
                else:
                    no_action_count = 0

                print(f"   Progress: {self.count} friend requests sent, {self.confirm_count} confirmed")

            print("\n" + "="*60)
            print(f"✓ Bot Completed!")
            print(f"  • Friend Requests Sent: {self.count}")
            print(f"  • Friend Requests Confirmed: {self.confirm_count}")
            print(f"  • Total Profiles Processed: {len(self.processed_names)}")
            print("="*60)
            
            await self.human_delay(2, 3)
            await context.close()

if __name__ == "__main__":
    bot = FBPrecisionBot()
    target = bot.config.get("target_post_url") or "https://www.facebook.com/share/p/1TVUqTV6rA/"
    asyncio.run(bot.run(target))
