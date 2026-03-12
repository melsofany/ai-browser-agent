"""
Browser Controller using Playwright
"""
from typing import Optional, Dict, Any
from playwright.async_api import async_playwright, Browser, Page, BrowserContext
import logging
import asyncio

logger = logging.getLogger(__name__)


class BrowserController:
    """Manages browser automation using Playwright"""
    
    def __init__(self, headless: bool = True, timeout: int = 30000):
        """
        Initialize Browser Controller
        
        Args:
            headless: Run browser in headless mode
            timeout: Default timeout in milliseconds
        """
        self.headless = headless
        self.timeout = timeout
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.page: Optional[Page] = None
        self.playwright = None
    
    async def start(self) -> bool:
        """
        Start browser
        
        Returns:
            True if successful
        """
        try:
            self.playwright = await async_playwright().start()
            self.browser = await self.playwright.chromium.launch(headless=self.headless)
            self.context = await self.browser.new_context()
            self.page = await self.context.new_page()
            
            logger.info("Browser started successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to start browser: {str(e)}")
            return False
    
    async def stop(self) -> bool:
        """
        Stop browser
        
        Returns:
            True if successful
        """
        try:
            if self.page:
                await self.page.close()
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
            
            logger.info("Browser stopped successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to stop browser: {str(e)}")
            return False
    
    async def navigate(self, url: str) -> bool:
        """
        Navigate to URL
        
        Args:
            url: URL to navigate to
            
        Returns:
            True if successful
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            await self.page.goto(url, wait_until="networkidle", timeout=self.timeout)
            logger.info(f"Navigated to: {url}")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate: {str(e)}")
            return False
    
    async def login(self, username: str, password: str, login_url: str, 
                   username_selector: str, password_selector: str, 
                   submit_selector: str) -> bool:
        """
        Perform login on website
        
        Args:
            username: Username
            password: Password
            login_url: Login page URL
            username_selector: CSS selector for username field
            password_selector: CSS selector for password field
            submit_selector: CSS selector for submit button
            
        Returns:
            True if successful
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            # Navigate to login page
            await self.navigate(login_url)
            
            # Fill username
            await self.page.fill(username_selector, username)
            logger.info("Username filled")
            
            # Fill password
            await self.page.fill(password_selector, password)
            logger.info("Password filled")
            
            # Click submit
            await self.page.click(submit_selector)
            logger.info("Submit button clicked")
            
            # Wait for navigation
            await self.page.wait_for_load_state("networkidle", timeout=self.timeout)
            logger.info("Login completed")
            
            return True
        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            return False
    
    async def fill_form(self, form_data: Dict[str, str]) -> bool:
        """
        Fill form with data
        
        Args:
            form_data: Dictionary of selector: value pairs
            
        Returns:
            True if successful
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            for selector, value in form_data.items():
                await self.page.fill(selector, value)
                logger.info(f"Filled {selector}")
            
            return True
        except Exception as e:
            logger.error(f"Failed to fill form: {str(e)}")
            return False
    
    async def click_button(self, selector: str) -> bool:
        """
        Click a button
        
        Args:
            selector: CSS selector for button
            
        Returns:
            True if successful
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            await self.page.click(selector)
            logger.info(f"Clicked button: {selector}")
            return True
        except Exception as e:
            logger.error(f"Failed to click button: {str(e)}")
            return False
    
    async def get_page_content(self) -> str:
        """
        Get page HTML content
        
        Returns:
            Page content
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            content = await self.page.content()
            return content
        except Exception as e:
            logger.error(f"Failed to get page content: {str(e)}")
            return ""
    
    async def wait_for_element(self, selector: str, timeout: Optional[int] = None) -> bool:
        """
        Wait for element to appear
        
        Args:
            selector: CSS selector
            timeout: Timeout in milliseconds
            
        Returns:
            True if element appeared
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            await self.page.wait_for_selector(selector, timeout=timeout or self.timeout)
            logger.info(f"Element appeared: {selector}")
            return True
        except Exception as e:
            logger.error(f"Element did not appear: {str(e)}")
            return False
    
    async def take_screenshot(self, path: str) -> bool:
        """
        Take screenshot
        
        Args:
            path: Path to save screenshot
            
        Returns:
            True if successful
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            await self.page.screenshot(path=path)
            logger.info(f"Screenshot saved: {path}")
            return True
        except Exception as e:
            logger.error(f"Failed to take screenshot: {str(e)}")
            return False
    
    async def get_current_url(self) -> str:
        """
        Get current page URL
        
        Returns:
            Current URL
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            return self.page.url
        except Exception as e:
            logger.error(f"Failed to get URL: {str(e)}")
            return ""
    
    async def download_file(self, url: str, save_path: str) -> bool:
        """
        Download file from URL
        
        Args:
            url: File URL
            save_path: Path to save file
            
        Returns:
            True if successful
        """
        try:
            if not self.page:
                raise RuntimeError("Browser not started")
            
            async with self.page.expect_download() as download_info:
                await self.page.goto(url)
            
            download = await download_info.value
            await download.save_as(save_path)
            logger.info(f"File downloaded: {save_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to download file: {str(e)}")
            return False


# Global instance
browser_controller = BrowserController()
