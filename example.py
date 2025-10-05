"""
Demo script to show how to use the exam adapter framework.

This script demonstrates how to process an HTML file using the adapter framework.
"""

import sys
import os
import json
from pathlib import Path

# Add project root to path to ensure imports work correctly
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.adapter_manager import ExamAdapterManager
from src.core.result_processor import ResultProcessor
from src.utils.html_parser import HTMLParserUtil


def main():
    """
    Main function to demonstrate the adapter framework.
    
    Usage:
        python example.py <path_to_html_file>
    """
    if len(sys.argv) < 2:
        print("Usage: python example.py <path_to_html_file>")
        return
    
    html_file = sys.argv[1]
    
    # Ensure file exists
    if not os.path.exists(html_file):
        print(f"Error: File '{html_file}' not found.")
        return
    
    try:
        # Load HTML content
        with open(html_file, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
        # Create adapter manager
        adapter_manager = ExamAdapterManager()
        
        # Get appropriate adapter
        adapter = adapter_manager.get_compatible_adapter(html_content)
        
        if not adapter:
            print("Could not find a compatible adapter for this HTML content.")
            return
        
        print(f"Selected adapter: {adapter._get_adapter_name()}")
        
        # Parse results
        results = adapter.parse_exam_html(html_content)
        
        # Process results to get summary
        summary = adapter.process_results(results)
        
        # Output basic information
        print(f"\nFound {len(results)} questions.")
        print(f"Exam type: {summary.get('exam_type', 'Unknown')}")
        print(f"Total score: {summary.get('total_score', 0):.2f}")
        print(f"Correct answers: {summary.get('correct_count', 0)}")
        print(f"Incorrect answers: {summary.get('incorrect_count', 0)}")
        print(f"Not answered: {summary.get('not_answered_count', 0)}")
        
        # Show section summary if available
        section_summary = summary.get('section_summary', {})
        if section_summary:
            print("\nSection-wise performance:")
            for section, stats in section_summary.items():
                print(f"  {section}: {stats.get('total_score', 0):.2f} " +
                      f"({stats.get('correct_count', 0)}/{stats.get('total_questions', 0)})")
        
        # Save results and summary if requested
        output_dir = os.path.dirname(html_file)
        base_name = os.path.splitext(os.path.basename(html_file))[0]
        
        # Save results
        results_file = os.path.join(output_dir, f"{base_name}_results.json")
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        # Save summary
        summary_file = os.path.join(output_dir, f"{base_name}_summary.json")
        with open(summary_file, 'w', encoding='utf-8') as f:
            json.dump(summary, f, indent=2, ensure_ascii=False)
        
        print(f"\nResults saved to: {results_file}")
        print(f"Summary saved to: {summary_file}")
        
    except Exception as e:
        print(f"Error processing HTML file: {e}")
        import traceback
        traceback.print_exc()
        

if __name__ == "__main__":
    main()