"""
Browser Tools for automation utilities
"""
from typing import Optional, List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class BrowserTools:
    """Browser automation tools"""
    
    @staticmethod
    async def click_element(page, selector: str) -> bool:
        """
        Click an element by selector
        
        Args:
            page: Playwright page object
            selector: CSS selector
            
        Returns:
            True if successful
        """
        try:
            await page.click(selector)
            logger.info(f"Clicked element: {selector}")
            return True
        except Exception as e:
            logger.error(f"Failed to click element: {str(e)}")
            return False
    
    @staticmethod
    async def fill_input(page, selector: str, text: str) -> bool:
        """
        Fill an input field
        
        Args:
            page: Playwright page object
            selector: CSS selector
            text: Text to fill
            
        Returns:
            True if successful
        """
        try:
            await page.fill(selector, text)
            logger.info(f"Filled input: {selector}")
            return True
        except Exception as e:
            logger.error(f"Failed to fill input: {str(e)}")
            return False
    
    @staticmethod
    async def get_text(page, selector: str) -> Optional[str]:
        """
        Get text from element
        
        Args:
            page: Playwright page object
            selector: CSS selector
            
        Returns:
            Text content or None
        """
        try:
            text = await page.text_content(selector)
            logger.info(f"Got text from: {selector}")
            return text
        except Exception as e:
            logger.error(f"Failed to get text: {str(e)}")
            return None
    
    @staticmethod
    async def get_page_content(page) -> str:
        """
        Get full page content
        
        Args:
            page: Playwright page object
            
        Returns:
            Page HTML content
        """
        try:
            content = await page.content()
            logger.info("Retrieved page content")
            return content
        except Exception as e:
            logger.error(f"Failed to get page content: {str(e)}")
            return ""
    
    @staticmethod
    async def wait_for_selector(page, selector: str, timeout: int = 30000) -> bool:
        """
        Wait for element to appear
        
        Args:
            page: Playwright page object
            selector: CSS selector
            timeout: Timeout in milliseconds
            
        Returns:
            True if element appeared
        """
        try:
            await page.wait_for_selector(selector, timeout=timeout)
            logger.info(f"Element appeared: {selector}")
            return True
        except Exception as e:
            logger.error(f"Element did not appear: {str(e)}")
            return False
    
    @staticmethod
    async def select_option(page, selector: str, value: str) -> bool:
        """
        Select an option from dropdown
        
        Args:
            page: Playwright page object
            selector: CSS selector
            value: Option value
            
        Returns:
            True if successful
        """
        try:
            await page.select_option(selector, value)
            logger.info(f"Selected option: {value}")
            return True
        except Exception as e:
            logger.error(f"Failed to select option: {str(e)}")
            return False
    
    @staticmethod
    async def take_screenshot(page, path: str) -> bool:
        """
        Take screenshot
        
        Args:
            page: Playwright page object
            path: Path to save screenshot
            
        Returns:
            True if successful
        """
        try:
            await page.screenshot(path=path)
            logger.info(f"Screenshot saved: {path}")
            return True
        except Exception as e:
            logger.error(f"Failed to take screenshot: {str(e)}")
            return False
    
    @staticmethod
    async def get_url(page) -> str:
        """
        Get current page URL
        
        Args:
            page: Playwright page object
            
        Returns:
            Current URL
        """
        try:
            url = page.url
            logger.info(f"Current URL: {url}")
            return url
        except Exception as e:
            logger.error(f"Failed to get URL: {str(e)}")
            return ""
    
    @staticmethod
    async def evaluate_javascript(page, script: str) -> Any:
        """
        Evaluate JavaScript on page
        
        Args:
            page: Playwright page object
            script: JavaScript code
            
        Returns:
            Result of evaluation
        """
        try:
            result = await page.evaluate(script)
            logger.info("JavaScript evaluated")
            return result
        except Exception as e:
            logger.error(f"Failed to evaluate JavaScript: {str(e)}")
            return None
    
    @staticmethod
    async def get_cookies(page) -> List[Dict]:
        """
        Get all cookies
        
        Args:
            page: Playwright page object
            
        Returns:
            List of cookies
        """
        try:
            cookies = await page.context.cookies()
            logger.info(f"Retrieved {len(cookies)} cookies")
            return cookies
        except Exception as e:
            logger.error(f"Failed to get cookies: {str(e)}")
            return []
    
    @staticmethod
    async def add_cookies(page, cookies: List[Dict]) -> bool:
        """
        Add cookies to page
        
        Args:
            page: Playwright page object
            cookies: List of cookies
            
        Returns:
            True if successful
        """
        try:
            await page.context.add_cookies(cookies)
            logger.info(f"Added {len(cookies)} cookies")
            return True
        except Exception as e:
            logger.error(f"Failed to add cookies: {str(e)}")
            return False
