"""
HTML Parser Module for Sarkari Naukari Result Checker

This module provides functions and classes to parse exam HTML and extract question information,
correct answers, and chosen options.

The module is optimized for performance and readability, and includes a utility class
that can be used by specific exam adapters.
"""

import re
from bs4 import BeautifulSoup
from typing import Tuple, List, Dict, Any, Optional, Union
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('html_parser')

def clean_text(s: Optional[str]) -> str:
    """Clean text by removing extra whitespace and trimming.
    
    Args:
        s: The string to clean
        
    Returns:
        A cleaned string
    """
    if not s:
        return ""
    return re.sub(r"\s+", " ", s).strip()

def extract_question_info(question_block: BeautifulSoup, index: int) -> Tuple[str, str]:
    """Extract question number and text from a question block.
    
    Args:
        question_block: The BeautifulSoup object containing the question
        index: The index of the question for fallback numbering
        
    Returns:
        A tuple of (question_number, question_text)
    """
    # Try multiple selector patterns for better compatibility
    selectors = [
        "td.bold[valign='top']",
        "td.question-no",
        "div.question-no",
        "span.question-no"
    ]
    
    q_num = None
    for selector in selectors:
        q_num_cell = question_block.select_one(selector)
        if q_num_cell:
            q_num = clean_text(q_num_cell.get_text())
            break
    
    # Use fallback if no matching selector found
    if not q_num:
        q_num = f"Q.{index}"
    
    # Try multiple selectors for question text
    text_selectors = [
        "td.bold[valign='top'][style*='text-align: left']",
        "td.question-text",
        "div.question-text",
        "span.question-text"
    ]
    
    q_text = ""
    for selector in text_selectors:
        q_text_cell = question_block.select_one(selector)
        if q_text_cell:
            q_text = clean_text(q_text_cell.get_text())
            break
    
    # Fallback to getting all text if specific selectors failed
    if not q_text:
        q_text = clean_text(question_block.get_text(" "))
    
    return q_num, q_text

def find_correct_answer(question_block: BeautifulSoup) -> Tuple[List[Dict[str, Any]], Optional[str]]:
    """Extract options and identify the correct answer from a question block.
    
    Args:
        question_block: The BeautifulSoup object containing the options
        
    Returns:
        A tuple of (options_list, correct_answer)
    """
    option_labels = ["A", "B", "C", "D"]
    options = []
    
    # Try multiple selectors for better compatibility
    option_selectors = [
        "td.rightAns, td.wrngAns",
        "div.right-option, div.wrong-option",
        "span.right-option, span.wrong-option",
        "li.option[data-correct], li.option"
    ]
    
    option_cells = []
    for selector in option_selectors:
        option_cells = question_block.select(selector)
        if option_cells:
            break
    
    correct_answer = None
    
    for i, cell in enumerate(option_cells):
        if i >= len(option_labels):
            logger.warning(f"Found more than {len(option_labels)} options, ignoring extras")
            break
            
        # Check various indicators of correct answer
        is_correct = any([
            "rightAns" in cell.get("class", []),
            "right-option" in cell.get("class", []),
            cell.get("data-correct") == "true",
            "correct" in cell.get("class", [])
        ])
        
        option_text = clean_text(cell.get_text())
        
        # Extract just the text part (after A., B., etc.)
        option_match = re.match(r'[A-D]\.\s*(.*)', option_text)
        if option_match:
            option_text = option_match.group(1)
        
        if is_correct:
            correct_answer = option_labels[i]
        
        options.append({
            "label": option_labels[i],
            "text": option_text,
            "is_correct": is_correct
        })
    
    return options, correct_answer

def find_chosen_option(question_block: BeautifulSoup) -> Optional[str]:
    """Find the option chosen by the user from a question block.
    
    Args:
        question_block: The BeautifulSoup object containing the chosen option
        
    Returns:
        The chosen option (A, B, C, D) or None if not found
    """
    # Strategy 1: Try to find menu table
    menu_table = question_block.select_one("table.menu-tbl")
    if menu_table:
        chosen_row = menu_table.find("td", text=lambda t: "Chosen Option" in t if t else False)
        if chosen_row and chosen_row.find_next_sibling("td"):
            return clean_text(chosen_row.find_next_sibling("td").get_text())
    
    # Strategy 2: Look for cells containing "Chosen Option"
    chosen_cells = question_block.find_all(["td", "div", "span"], 
                                          text=lambda t: "Chosen Option" in t if t else False)
    for cell in chosen_cells:
        next_cell = cell.find_next_sibling()
        if next_cell:
            return clean_text(next_cell.get_text())
    
    # Strategy 3: Try regex on the entire text
    text = question_block.get_text()
    patterns = [
        r'Chosen Option\s*:\s*([A-D])',
        r'Selected Answer\s*:\s*([A-D])',
        r'Your Answer\s*:\s*([A-D])',
        r'Your Response\s*:\s*([A-D])'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, text)
        if match:
            return match.group(1)
    
    # Strategy 4: Look for selected/checked radio inputs
    selected_inputs = question_block.select('input[type="radio"][checked]')
    if selected_inputs:
        for input_el in selected_inputs:
            value = input_el.get('value', '')
            if value in ["A", "B", "C", "D"]:
                return value
    
    return None

class HTMLParserUtil:
    """
    Utility class for common HTML parsing operations used across multiple adapters.
    """
    
    @staticmethod
    def clean_text(s: str) -> str:
        """
        Clean up text by collapsing whitespace and stripping.
        
        Args:
            s (str): The string to clean
            
        Returns:
            str: The cleaned string
        """
        return clean_text(s)
    
    @staticmethod
    def extract_question_number(element: BeautifulSoup, default_index: int) -> str:
        """
        Extract question number from an element.
        
        Args:
            element (BeautifulSoup): The BeautifulSoup Tag to extract from
            default_index (int): Default index to use if no question number found
            
        Returns:
            str: The extracted question number
        """
        # Common selectors for question numbers
        selectors = [
            ".qno", ".quesno", ".question-no", ".question-num", 
            ".q-no", ".questionNumber", "td.bold:first-child"
        ]
        
        for selector in selectors:
            q_num_elem = element.select_one(selector)
            if q_num_elem:
                q_num = clean_text(q_num_elem.get_text())
                if q_num:
                    return q_num
        
        # If no element found, try regex match on the text
        text = element.get_text()
        q_num_match = re.search(r'(?:Question|Q\.)\s*(\d+)', text)
        if q_num_match:
            return f"Q.{q_num_match.group(1)}"
        
        return f"Q.{default_index}"
    
    @staticmethod
    def extract_option_text(option_element: BeautifulSoup, label: str) -> str:
        """
        Extract clean option text from an option element.
        
        Args:
            option_element (BeautifulSoup): The BeautifulSoup Tag containing the option
            label (str): The option label (A, B, C, D)
            
        Returns:
            str: The cleaned option text
        """
        option_text = clean_text(option_element.get_text())
        
        # If option text starts with the label (A., B., etc.), remove it
        label_pattern = re.compile(rf'{label}\s*[\.|\)]\s*(.*)')
        option_match = label_pattern.match(option_text)
        if option_match:
            option_text = option_match.group(1)
            
        return option_text
    
    @staticmethod
    def extract_from_table_row(row: BeautifulSoup, header_text: str) -> str:
        """
        Extract value from a table row based on header text.
        
        Args:
            row (BeautifulSoup): The table row element
            header_text (str): The header text to look for
            
        Returns:
            str: The extracted value or empty string if not found
        """
        cells = row.find_all(['td', 'th'])
        
        for i, cell in enumerate(cells):
            if header_text.lower() in cell.get_text().lower() and i + 1 < len(cells):
                return clean_text(cells[i + 1].get_text())
                
        return ""
    
    @staticmethod
    def get_heading_text(soup: BeautifulSoup) -> str:
        """
        Extract the main heading from the HTML document.
        
        Args:
            soup (BeautifulSoup): The parsed HTML
            
        Returns:
            str: The extracted heading text or empty string if not found
        """
        heading_selectors = ["h1", "h2", "h3", ".header", ".title", ".page-title"]
        
        for selector in heading_selectors:
            heading = soup.select_one(selector)
            if heading:
                return clean_text(heading.get_text())
                
        return ""


def parse_exam_html(html: str) -> List[Dict[str, Any]]:
    """Parse exam HTML content and extract all question data.
    
    Args:
        html: The HTML content to parse
        
    Returns:
        A list of question dictionaries with extracted information
    """
    try:
        soup = BeautifulSoup(html, "html.parser")

        # Try various selectors for question blocks
        selectors = [
            "div.question-pnl",
            "div.question",
            "div.quesSec",
            "li.question",
            "div.assessmentQuestion",
            "div.questionContainer"
        ]
        
        question_blocks = []
        for selector in selectors:
            question_blocks = soup.select(selector)
            if question_blocks:
                logger.info(f"Found {len(question_blocks)} questions using selector: {selector}")
                break
        
        # If no questions found with specific selectors, try a more generic approach
        if not question_blocks:
            logger.info("No questions found with specific selectors, trying generic approach")
            candidates = soup.select("div, li")
            question_blocks = [c for c in candidates if c.select("input[type=radio], input[type=checkbox]")]
            logger.info(f"Found {len(question_blocks)} questions using generic selector")

        results = []

        for qi, qb in enumerate(question_blocks, start=1):
            try:
                # Extract question information
                q_num, q_text = extract_question_info(qb, qi)
                
                # Find options and correct answer
                options, correct_answer = find_correct_answer(qb)
                
                # Find chosen option
                chosen_option = find_chosen_option(qb)
                
                # Determine question status
                status = "not_answered"
                is_correct = False
                
                if chosen_option in ["--", None, ""]:
                    status = "not_answered"
                elif chosen_option == correct_answer:
                    status = "correct"
                    is_correct = True
                else:
                    status = "incorrect"
                
                # Build the record
                record = {
                    "q_num": q_num,
                    "question": q_text,
                    "options": [{"label": o["label"], "text": o["text"]} for o in options],
                    "correct_answer": correct_answer,
                    "chosen_option": chosen_option,
                    "status": status,
                    "is_correct": is_correct
                }
                results.append(record)
            except Exception as e:
                logger.error(f"Error processing question {qi}: {e}")
                continue

        return results
    except Exception as e:
        logger.error(f"Error parsing HTML: {e}")
        raise