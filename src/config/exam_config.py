"""
Exam Configuration

This module provides functionality to load and manage exam configuration.
"""

import os
import json
from typing import Dict, Any


class ExamConfig:
    """
    Load and manage exam configuration from JSON files.
    """
    
    CONFIG_DIR = os.path.dirname(os.path.abspath(__file__))
    
    @classmethod
    def get_exam_config(cls, exam_type: str) -> Dict[str, Any]:
        """
        Load configuration for a specific exam type.
        
        Args:
            exam_type (str): The exam type to load config for
            
        Returns:
            Dict[str, Any]: The exam configuration
        """
        # Convert spaces to underscores and lowercase
        config_name = exam_type.lower().replace(' ', '_')
        
        # Try to load the specific exam config
        config_path = os.path.join(cls.CONFIG_DIR, f"{config_name}.json")
        
        if os.path.exists(config_path):
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # Return a default configuration
            return cls.get_default_config()
    
    @classmethod
    def get_default_config(cls) -> Dict[str, Any]:
        """
        Get default exam configuration.
        
        Returns:
            Dict[str, Any]: The default configuration
        """
        return {
            "marking_scheme": {
                "correct": 1,
                "incorrect": -1/3,
                "not_answered": 0
            },
            "sections": [
                "General Knowledge",
                "Reasoning",
                "Quantitative Aptitude",
                "English"
            ]
        }
    
    @classmethod
    def save_exam_config(cls, exam_type: str, config: Dict[str, Any]) -> None:
        """
        Save configuration for a specific exam type.
        
        Args:
            exam_type (str): The exam type to save config for
            config (Dict[str, Any]): The configuration to save
        """
        # Convert spaces to underscores and lowercase
        config_name = exam_type.lower().replace(' ', '_')
        
        # Save the exam config
        config_path = os.path.join(cls.CONFIG_DIR, f"{config_name}.json")
        
        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)