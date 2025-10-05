"""
Base Exam Adapter Framework

This module defines the abstract base class for all exam adapters.
Each exam type should implement its own adapter by extending this class.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class BaseExamAdapter(ABC):
    """Abstract base class for exam adapters that process different exam formats."""
    
    def __init__(self, marking_scheme: Dict[str, float] = None):
        """
        Initialize the exam adapter with an optional marking scheme.
        
        Args:
            marking_scheme (Dict[str, float], optional): Dictionary defining marks for different answer statuses.
                Default is {"correct": 1, "incorrect": -1/3, "not_answered": 0}
        """
        self.marking_scheme = marking_scheme or {
            "correct": 1,
            "incorrect": -1/3,
            "not_answered": 0
        }
        self.name = self._get_adapter_name()
    
    @abstractmethod
    def _get_adapter_name(self) -> str:
        """
        Return the name of the adapter implementation.
        
        Returns:
            str: A descriptive name for the adapter
        """
        pass
    
    @abstractmethod
    def parse_exam_html(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse the HTML content of an exam result page.
        
        Args:
            html_content (str): The HTML content to parse
            
        Returns:
            List[Dict[str, Any]]: List of parsed question data
        """
        pass
    
    @abstractmethod
    def extract_question_info(self, question_block: Any, index: int) -> tuple:
        """
        Extract question number and text from a question block.
        
        Args:
            question_block (Any): The HTML element containing the question
            index (int): The index of the question
            
        Returns:
            tuple: (question_number, question_text)
        """
        pass
    
    @abstractmethod
    def find_correct_answer(self, question_block: Any) -> tuple:
        """
        Extract options and identify the correct answer from a question block.
        
        Args:
            question_block (Any): The HTML element containing the question and options
            
        Returns:
            tuple: (options, correct_answer)
        """
        pass
    
    @abstractmethod
    def find_chosen_option(self, question_block: Any) -> Optional[str]:
        """
        Find the option chosen by the user from a question block.
        
        Args:
            question_block (Any): The HTML element containing the question and options
            
        Returns:
            Optional[str]: The chosen option or None if not found
        """
        pass
    
    def calculate_marks(self, status: str) -> float:
        """
        Calculate marks based on the answer status and the marking scheme.
        
        Args:
            status (str): The status of the answer ('correct', 'incorrect', or 'not_answered')
            
        Returns:
            float: The marks awarded according to the marking scheme
        """
        return self.marking_scheme.get(status, 0)
    
    def process_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process parsed results to generate summary statistics.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            
        Returns:
            Dict[str, Any]: Summary statistics including total marks, correct count, etc.
        """
        total_questions = len(results)
        
        # Handle case where there are no results
        if total_questions == 0:
            return {
                "total_questions": 0,
                "correct_count": 0,
                "incorrect_count": 0,
                "not_answered_count": 0,
                "total_score": 0,
                "correct_percentage": 0,
                "incorrect_percentage": 0,
                "not_answered_percentage": 0,
                "exam_type": self.name
            }
        
        correct_count = sum(1 for r in results if r.get("status") == "correct")
        incorrect_count = sum(1 for r in results if r.get("status") == "incorrect")
        not_answered_count = sum(1 for r in results if r.get("status") == "not_answered")
        total_score = sum(r.get("marks", 0) for r in results)
        
        return {
            "total_questions": total_questions,
            "correct_count": correct_count,
            "incorrect_count": incorrect_count,
            "not_answered_count": not_answered_count,
            "total_score": total_score,
            "correct_percentage": (correct_count / total_questions * 100) if total_questions > 0 else 0,
            "incorrect_percentage": (incorrect_count / total_questions * 100) if total_questions > 0 else 0,
            "not_answered_percentage": (not_answered_count / total_questions * 100) if total_questions > 0 else 0,
            "exam_type": self.name
        }
    
    def is_compatible(self, html_content: str) -> bool:
        """
        Check if this adapter is compatible with the given HTML content.
        Each adapter should implement its own logic to determine compatibility.
        
        Args:
            html_content (str): The HTML content to check
            
        Returns:
            bool: True if this adapter can parse the HTML content, False otherwise
        """
        # Default implementation always returns False
        # Child classes should override this method
        return False