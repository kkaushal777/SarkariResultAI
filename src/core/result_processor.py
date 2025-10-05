"""
Result Processor

This module provides functionality to process and format exam results.
"""

import json
import csv
from datetime import datetime
from typing import List, Dict, Any


class ResultProcessor:
    """
    Process exam results for display and export.
    """
    
    @staticmethod
    def save_results(results: List[Dict[str, Any]], summary: Dict[str, Any], file_path: str) -> None:
        """
        Save results and summary to a JSON file.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            summary (Dict[str, Any]): Summary statistics
            file_path (str): Path where the file will be saved
        """
        data = {
            "results": results,
            "summary": summary
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    @staticmethod
    def export_to_csv(results: List[Dict[str, Any]], summary: Dict[str, Any], file_path: str) -> None:
        """
        Export results to a CSV file.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            summary (Dict[str, Any]): Summary statistics
            file_path (str): Path where the file will be saved
        """
        # Define the CSV columns
        columns = [
            "Q.No", "Question", "Your Answer", "Correct Answer", 
            "Status", "Marks", "Section"
        ]
        
        # Write the CSV file
        with open(file_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()
            
            # Write the data rows
            for r in results:
                writer.writerow({
                    "Q.No": r.get("q_num", ""),
                    "Question": r.get("question", ""),
                    "Your Answer": r.get("chosen_option", ""),
                    "Correct Answer": r.get("correct_answer", ""),
                    "Status": r.get("status", ""),
                    "Marks": r.get("marks", 0),
                    "Section": r.get("section", "")
                })
    
    @staticmethod
    def generate_summary_text(summary: Dict[str, Any]) -> str:
        """
        Generate a formatted text summary of results.
        
        Args:
            summary (Dict[str, Any]): Summary statistics
            
        Returns:
            str: Formatted text summary
        """
        exam_type = summary.get("exam_type", "Exam")
        total_questions = summary.get("total_questions", 0)
        correct_count = summary.get("correct_count", 0)
        incorrect_count = summary.get("incorrect_count", 0)
        not_answered_count = summary.get("not_answered_count", 0)
        total_score = summary.get("total_score", 0)
        correct_percentage = summary.get("correct_percentage", 0)
        incorrect_percentage = summary.get("incorrect_percentage", 0)
        not_answered_percentage = summary.get("not_answered_percentage", 0)
        
        # Format the summary text
        summary_text = f"""
=========================================
          {exam_type.upper()} RESULTS SUMMARY
=========================================

PERFORMANCE STATISTICS:
-----------------------------------------
Total Questions:    {total_questions}
Correct Answers:    {correct_count} ({correct_percentage:.1f}%)
Incorrect Answers:  {incorrect_count} ({incorrect_percentage:.1f}%)
Not Answered:       {not_answered_count} ({not_answered_percentage:.1f}%)

FINAL SCORE: {total_score:.2f} out of {total_questions}
-----------------------------------------

MARKING SCHEME:
• Correct Answer:   +{summary.get("marking_scheme", {}).get("correct", 1)} mark(s)
• Wrong Answer:     {summary.get("marking_scheme", {}).get("incorrect", 0)} mark(s)
• Not Answered:     {summary.get("marking_scheme", {}).get("not_answered", 0)} mark(s)

Generated on: {summary.get("generated_date", "")}
=========================================
"""
        return summary_text