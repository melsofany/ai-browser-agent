"""
Browser Agent for browser automation and control
"""
from typing import Dict, Any, Optional, List
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class BrowserAgent:
    """Handles browser automation tasks"""
    
    def __init__(self):
        """Initialize Browser Agent"""
        self.browser_session_history: List[Dict] = []
        self.current_session: Optional[Dict] = None
    
    async def start_session(self) -> Dict[str, Any]:
        """
        Start a browser session
        
        Returns:
            Session information
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info("Starting browser session")
            
            success = await browser_controller.start()
            
            if success:
                self.current_session = {
                    "session_id": self._generate_session_id(),
                    "started_at": datetime.now().isoformat(),
                    "status": "active",
                    "actions": []
                }
                self.browser_session_history.append(self.current_session)
                logger.info(f"Browser session started: {self.current_session['session_id']}")
                return {
                    "success": True,
                    "session_id": self.current_session["session_id"]
                }
            else:
                return {"success": False, "error": "Failed to start browser"}
                
        except Exception as e:
            logger.error(f"Failed to start browser session: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def end_session(self) -> Dict[str, Any]:
        """
        End current browser session
        
        Returns:
            Session end result
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info("Ending browser session")
            
            success = await browser_controller.stop()
            
            if self.current_session:
                self.current_session["status"] = "closed"
                self.current_session["ended_at"] = datetime.now().isoformat()
            
            return {"success": success}
            
        except Exception as e:
            logger.error(f"Failed to end browser session: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def navigate_to_url(self, url: str) -> Dict[str, Any]:
        """
        Navigate to a URL
        
        Args:
            url: URL to navigate to
            
        Returns:
            Navigation result
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info(f"Navigating to: {url}")
            
            success = await browser_controller.navigate(url)
            
            if self.current_session:
                self.current_session["actions"].append({
                    "action": "navigate",
                    "url": url,
                    "success": success,
                    "timestamp": datetime.now().isoformat()
                })
            
            return {
                "success": success,
                "url": url
            }
            
        except Exception as e:
            logger.error(f"Navigation failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def perform_login(self, credentials: Dict[str, str], selectors: Dict[str, str]) -> Dict[str, Any]:
        """
        Perform login operation
        
        Args:
            credentials: Dictionary with username, password, login_url
            selectors: Dictionary with CSS selectors for form fields
            
        Returns:
            Login result
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info("Performing login")
            
            success = await browser_controller.login(
                username=credentials.get("username", ""),
                password=credentials.get("password", ""),
                login_url=credentials.get("login_url", ""),
                username_selector=selectors.get("username_selector", ""),
                password_selector=selectors.get("password_selector", ""),
                submit_selector=selectors.get("submit_selector", "")
            )
            
            if self.current_session:
                self.current_session["actions"].append({
                    "action": "login",
                    "success": success,
                    "timestamp": datetime.now().isoformat()
                })
            
            return {"success": success}
            
        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def fill_and_submit_form(self, form_data: Dict[str, str], submit_selector: str) -> Dict[str, Any]:
        """
        Fill form and submit
        
        Args:
            form_data: Dictionary of selector: value pairs
            submit_selector: CSS selector for submit button
            
        Returns:
            Form submission result
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info("Filling and submitting form")
            
            # Fill form
            success = await browser_controller.fill_form(form_data)
            
            if success:
                # Submit form
                success = await browser_controller.click_button(submit_selector)
            
            if self.current_session:
                self.current_session["actions"].append({
                    "action": "fill_form",
                    "success": success,
                    "timestamp": datetime.now().isoformat()
                })
            
            return {"success": success}
            
        except Exception as e:
            logger.error(f"Form submission failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def extract_page_content(self) -> Dict[str, Any]:
        """
        Extract page content
        
        Returns:
            Page content
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info("Extracting page content")
            
            content = await browser_controller.get_page_content()
            
            if self.current_session:
                self.current_session["actions"].append({
                    "action": "extract_content",
                    "success": True,
                    "timestamp": datetime.now().isoformat()
                })
            
            return {
                "success": True,
                "content": content
            }
            
        except Exception as e:
            logger.error(f"Failed to extract content: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def take_screenshot(self, path: str) -> Dict[str, Any]:
        """
        Take screenshot
        
        Args:
            path: Path to save screenshot
            
        Returns:
            Screenshot result
        """
        try:
            from browser.browser_controller import browser_controller
            
            logger.info(f"Taking screenshot: {path}")
            
            success = await browser_controller.take_screenshot(path)
            
            if self.current_session:
                self.current_session["actions"].append({
                    "action": "screenshot",
                    "path": path,
                    "success": success,
                    "timestamp": datetime.now().isoformat()
                })
            
            return {
                "success": success,
                "path": path
            }
            
        except Exception as e:
            logger.error(f"Screenshot failed: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        import uuid
        return f"session_{uuid.uuid4().hex[:8]}"
    
    def get_session_history(self, limit: int = 50) -> List[Dict]:
        """Get session history"""
        return self.browser_session_history[-limit:]
    
    def get_current_session(self) -> Optional[Dict]:
        """Get current session"""
        return self.current_session


# Global instance
browser_agent = BrowserAgent()
