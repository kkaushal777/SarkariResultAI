"""
Exam Adapter Manager

This module provides a manager class to handle multiple exam adapters
and find the most appropriate one for a given HTML content.
"""

from typing import List, Dict, Any, Optional, Type
import importlib
import os
import pkgutil
from src.core.base_exam_adapter import BaseExamAdapter


class ExamAdapterManager:
    """
    Manages exam adapters and selects the appropriate one based on HTML content.
    """
    
    def __init__(self):
        """
        Initialize the exam adapter manager.
        """
        self.adapters = []
        self._load_adapters()
    
    def _load_adapters(self):
        """
        Load all available exam adapters from the adapters directory.
        """
        self.adapters = []
        
        # Import all modules from the adapters package
        import src.adapters
        adapters_pkg_path = os.path.dirname(src.adapters.__file__)
        
        for _, module_name, is_pkg in pkgutil.iter_modules([adapters_pkg_path]):
            if not is_pkg:
                try:
                    module = importlib.import_module(f"src.adapters.{module_name}")
                    
                    # Find all classes in the module that are subclasses of BaseExamAdapter
                    for attr_name in dir(module):
                        attr = getattr(module, attr_name)
                        if isinstance(attr, type) and issubclass(attr, BaseExamAdapter) and attr != BaseExamAdapter:
                            # Create an instance of the adapter and add it to our list
                            adapter_instance = attr()
                            self.adapters.append(adapter_instance)
                except Exception as e:
                    print(f"Error loading adapter module {module_name}: {e}")
    
    def get_compatible_adapter(self, html_content: str, adapter_name: str = None) -> Optional[BaseExamAdapter]:
        """
        Get a compatible adapter for the given HTML content.
        
        Args:
            html_content (str): The HTML content to parse
            adapter_name (str, optional): The name of a specific adapter to use
            
        Returns:
            Optional[BaseExamAdapter]: A compatible adapter or None if no adapter is found
        """
        if adapter_name:
            # If a specific adapter is requested, try to find it by name
            for adapter in self.adapters:
                if adapter.name.lower() == adapter_name.lower():
                    return adapter
            return None
        
        # Try to find a compatible adapter
        for adapter in self.adapters:
            if adapter.is_compatible(html_content):
                return adapter
        
        # If no compatible adapter is found, return the first one as a fallback
        return self.adapters[0] if self.adapters else None
    
    def list_available_adapters(self) -> List[str]:
        """
        List all available exam adapters.
        
        Returns:
            List[str]: List of adapter names
        """
        return [adapter.name for adapter in self.adapters]
    
    def parse_exam_html(self, html_content: str, adapter_name: str = None) -> Dict[str, Any]:
        """
        Parse the HTML content using the most appropriate adapter.
        
        Args:
            html_content (str): The HTML content to parse
            adapter_name (str, optional): The name of a specific adapter to use
            
        Returns:
            Dict[str, Any]: Parsed results and summary statistics
        """
        adapter = self.get_compatible_adapter(html_content, adapter_name)
        
        if not adapter:
            raise ValueError("No compatible adapter found for the provided HTML content")
        
        results = adapter.parse_exam_html(html_content)
        summary = adapter.process_results(results)
        
        return {
            "results": results,
            "summary": summary
        }