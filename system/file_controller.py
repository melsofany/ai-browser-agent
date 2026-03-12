"""
File Controller for file operations
"""
import os
import shutil
from typing import List, Optional, Dict
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class FileController:
    """Handles file operations"""
    
    def __init__(self, base_path: str = "/tmp/ai-agent"):
        """
        Initialize File Controller
        
        Args:
            base_path: Base path for file operations
        """
        self.base_path = base_path
        self._ensure_base_path()
    
    def _ensure_base_path(self):
        """Ensure base path exists"""
        os.makedirs(self.base_path, exist_ok=True)
    
    def create_file(self, file_path: str, content: str) -> bool:
        """
        Create a file with content
        
        Args:
            file_path: Path to file (relative to base_path)
            content: File content
            
        Returns:
            True if successful
        """
        try:
            full_path = os.path.join(self.base_path, file_path)
            os.makedirs(os.path.dirname(full_path), exist_ok=True)
            
            with open(full_path, 'w', encoding='utf-8') as f:
                f.write(content)
            
            logger.info(f"File created: {full_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to create file: {str(e)}")
            return False
    
    def read_file(self, file_path: str) -> Optional[str]:
        """
        Read file content
        
        Args:
            file_path: Path to file (relative to base_path)
            
        Returns:
            File content or None if error
        """
        try:
            full_path = os.path.join(self.base_path, file_path)
            
            if not os.path.exists(full_path):
                logger.warning(f"File not found: {full_path}")
                return None
            
            with open(full_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Failed to read file: {str(e)}")
            return None
    
    def edit_file(self, file_path: str, content: str) -> bool:
        """
        Edit file content
        
        Args:
            file_path: Path to file (relative to base_path)
            content: New content
            
        Returns:
            True if successful
        """
        return self.create_file(file_path, content)
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file
        
        Args:
            file_path: Path to file (relative to base_path)
            
        Returns:
            True if successful
        """
        try:
            full_path = os.path.join(self.base_path, file_path)
            
            if os.path.exists(full_path):
                os.remove(full_path)
                logger.info(f"File deleted: {full_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete file: {str(e)}")
            return False
    
    def list_files(self, directory: str = ".") -> List[str]:
        """
        List files in directory
        
        Args:
            directory: Directory path (relative to base_path)
            
        Returns:
            List of file paths
        """
        try:
            full_path = os.path.join(self.base_path, directory)
            
            if not os.path.exists(full_path):
                return []
            
            files = []
            for root, dirs, filenames in os.walk(full_path):
                for filename in filenames:
                    file_path = os.path.join(root, filename)
                    rel_path = os.path.relpath(file_path, self.base_path)
                    files.append(rel_path)
            
            return files
        except Exception as e:
            logger.error(f"Failed to list files: {str(e)}")
            return []
    
    def create_directory(self, dir_path: str) -> bool:
        """
        Create a directory
        
        Args:
            dir_path: Directory path (relative to base_path)
            
        Returns:
            True if successful
        """
        try:
            full_path = os.path.join(self.base_path, dir_path)
            os.makedirs(full_path, exist_ok=True)
            logger.info(f"Directory created: {full_path}")
            return True
        except Exception as e:
            logger.error(f"Failed to create directory: {str(e)}")
            return False
    
    def get_file_info(self, file_path: str) -> Optional[Dict]:
        """
        Get file information
        
        Args:
            file_path: Path to file (relative to base_path)
            
        Returns:
            Dictionary with file info or None
        """
        try:
            full_path = os.path.join(self.base_path, file_path)
            
            if not os.path.exists(full_path):
                return None
            
            stat = os.stat(full_path)
            return {
                "path": file_path,
                "size": stat.st_size,
                "created": stat.st_ctime,
                "modified": stat.st_mtime,
                "is_file": os.path.isfile(full_path),
                "is_dir": os.path.isdir(full_path)
            }
        except Exception as e:
            logger.error(f"Failed to get file info: {str(e)}")
            return None


# Global instance
file_controller = FileController()
