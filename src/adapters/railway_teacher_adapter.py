"""
RRB Railway Teacher Exam Adapter

This module implements a specific adapter for RRB Railway Teacher exams.
"""

import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup, Tag
from src.core.base_exam_adapter import BaseExamAdapter
from src.config.exam_config import ExamConfig


class RRBRailwayTeacherAdapter(BaseExamAdapter):
    """
    Adapter for processing RRB Railway Teacher exam results including PRT, TGT, and PGT.
    This adapter handles the specific HTML structure of Railway Teacher exam result pages.
    """
    
    def __init__(self, marking_scheme: Dict[str, float] = None):
        """
        Initialize with default marking scheme for Railway Teacher Exams
        """
        # Load configuration for this exam type
        config = ExamConfig.get_exam_config("railway_teacher")
        
        # Default marking scheme for Railway Teacher Exams
        default_marking_scheme = config.get("marking_scheme", {
            "correct": 1,
            "incorrect": -1/3,
            "not_answered": 0
        })
        
        # Initialize teacher category
        self.teacher_category = "Teacher"  # Default value, will be updated in parse_exam_html
        self.config = config
        
        super().__init__(marking_scheme or default_marking_scheme)
    
    def _get_adapter_name(self) -> str:
        """
        Return the name of this adapter.
        
        Returns:
            str: The adapter name
        """
        if self.teacher_category:
            return f"RRB Railway {self.teacher_category} Exam"
        return "RRB Railway Teacher Exam"
    
    def _detect_teacher_category(self, html_content: str) -> str:
        """
        Detect the specific teacher category (PRT, TGT, PGT) from the HTML content
        
        Args:
            html_content (str): The HTML content to analyze
            
        Returns:
            str: Detected category or "Teacher" if can't determine specifically
        """
        if "PRT" in html_content or "Primary Teacher" in html_content:
            return "PRT"
        elif "PGT" in html_content or "Post Graduate Teacher" in html_content:
            return "PGT"
        elif "TGT" in html_content or "Trained Graduate Teacher" in html_content:
            return "TGT"
        return "Teacher"
    
    def is_compatible(self, html_content: str) -> bool:
        """
        Check if the HTML content is compatible with this adapter.
        
        Args:
            html_content (str): The HTML content to check
            
        Returns:
            bool: True if this adapter can parse the HTML content, False otherwise
        """
        # Check for specific keywords related to RRB Railway Teacher exams
        keywords = self.config.get("keywords", [])
        
        # Look for specific keywords in the content
        has_keywords = any(keyword in html_content for keyword in keywords)
        
        # Also check for structural elements
        soup = BeautifulSoup(html_content, "html.parser")
        
        selectors = self.config.get("selectors", {})
        question_selectors = selectors.get("question_blocks", ["div.question-pnl"])
        option_selectors = selectors.get("options", ["td.rightAns", "td.wrngAns"])
        
        # Check for question blocks and options
        has_question_blocks = any(bool(soup.select(selector)) for selector in question_selectors)
        has_options = any(bool(soup.select(selector)) for selector in option_selectors)
        
        # Either keywords match AND has expected structure, or just has the very specific structure
        return (has_keywords and (has_question_blocks or has_options)) or (has_question_blocks and has_options)
    
    def clean_text(self, s: str) -> str:
        """
        Clean up text by collapsing whitespace and stripping.
        
        Args:
            s (str): The string to clean
            
        Returns:
            str: The cleaned string
        """
        if not s:
            return ""
        # Collapse whitespace and strip
        return re.sub(r"\s+", " ", s).strip()
    
    def extract_question_info(self, question_block: Tag, index: int) -> tuple:
        """
        Extract question number and text from a question block.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question
            index (int): The index of the question
            
        Returns:
            tuple: (question_number, question_text)
        """
        # Question number - from the sample format
        q_num_cell = question_block.select_one("td.bold[valign='top']")
        q_num = q_num_cell.get_text().strip() if q_num_cell else f"Q.{index}"
        
        # Question text
        q_text_cell = question_block.select_one("td.bold[valign='top'][style*='text-align: left']")
        q_text = self.clean_text(q_text_cell.get_text()) if q_text_cell else ""
        
        if not q_text:  # Fallback
            # Try to find any element with question text
            question_divs = question_block.select("div.question-text, div.questionText")
            if question_divs:
                q_text = self.clean_text(question_divs[0].get_text())
            else:
                # Last resort: use the full text of the block
                q_text = self.clean_text(question_block.get_text(" "))
        
        return q_num, q_text
    
    def find_correct_answer(self, question_block: Tag) -> tuple:
        """
        Extract options and identify the correct answer from a question block.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question and options
            
        Returns:
            tuple: (options, correct_answer)
        """
        option_labels = ["A", "B", "C", "D"]
        options = []
        
        # Find all option cells (rightAns or wrngAns)
        option_cells = question_block.select("td.rightAns, td.wrngAns")
        
        correct_answer = None
        
        for i, cell in enumerate(option_cells):
            if i >= len(option_labels):  # Safety check
                break
                
            is_correct = "rightAns" in cell.get("class", [])
            option_text = self.clean_text(cell.get_text())
            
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
        
        # If no options were found using the primary method, try alternative methods
        if not options:
            # Try to find options with radio buttons or labels
            option_divs = question_block.select("div.option, label.option")
            
            for i, div in enumerate(option_divs):
                if i >= len(option_labels):  # Safety check
                    break
                    
                is_correct = "correct" in div.get("class", [])
                option_text = self.clean_text(div.get_text())
                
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
        
        # If still no options found, create default options
        if not options:
            for i, label in enumerate(option_labels):
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "is_correct": False
                })
            
            # Try to find correct answer in text
            text = question_block.get_text()
            correct_match = re.search(r'(?:Correct Answer|Correct Option)\s*:\s*([A-D])', text)
            if correct_match:
                correct_answer = correct_match.group(1)
                # Update the is_correct flag
                for option in options:
                    if option["label"] == correct_answer:
                        option["is_correct"] = True
        
        # If no correct answer found, default to first option
        if not correct_answer and options:
            correct_answer = options[0]["label"]
            options[0]["is_correct"] = True
        
        return options, correct_answer
    
    def find_chosen_option(self, question_block: Tag) -> Optional[str]:
        """
        Find the option chosen by the user from a question block.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question and options
            
        Returns:
            Optional[str]: The chosen option or None if not found
        """
        # First try to find the menu-tbl table
        menu_table = question_block.select_one("table.menu-tbl")
        if menu_table:
            # Look for the cell containing "Chosen Option :"
            chosen_row = menu_table.find("td", text=lambda t: "Chosen Option" in t if t else False)
            if chosen_row and chosen_row.find_next_sibling("td"):
                return self.clean_text(chosen_row.find_next_sibling("td").get_text())
        
        # Fallback - try to find any cell with "Chosen Option"
        chosen_cells = question_block.find_all("td", text=lambda t: "Chosen Option" in t if t else False)
        for cell in chosen_cells:
            next_cell = cell.find_next_sibling("td")
            if next_cell:
                return self.clean_text(next_cell.get_text())
        
        # Try to find elements with "Selected" or "Your Answer"
        for text_pattern in ["Selected", "Your Answer", "Selected Option", "Chosen"]:
            cells = question_block.find_all(["td", "div"], text=lambda t: text_pattern in t if t else False)
            for cell in cells:
                # Check if the next sibling or parent contains A, B, C, or D
                if cell.find_next_sibling():
                    text = self.clean_text(cell.find_next_sibling().get_text())
                    if text in ["A", "B", "C", "D"]:
                        return text
        
        # Last resort - try to extract from any text containing "Chosen Option: X"
        text = question_block.get_text()
        for pattern in [r'Chosen Option\s*:\s*([A-D])', r'Selected\s*:\s*([A-D])', r'Your Answer\s*:\s*([A-D])']:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        return None
    
    def parse_exam_html(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse the HTML content of a Railway Teacher exam result page.
        
        Args:
            html_content (str): The HTML content to parse
            
        Returns:
            List[Dict[str, Any]]: List of parsed question data
        """
        # Detect the teacher category
        self.teacher_category = self._detect_teacher_category(html_content)
        
        soup = BeautifulSoup(html_content, "html.parser")
        
        # Try to find exam title or header
        exam_title = None
        header_elements = soup.select("h1, h2, h3, .header, .title, .exam-title")
        for elem in header_elements:
            text = self.clean_text(elem.get_text())
            if any(keyword in text for keyword in ["RRB", "Railway", "Result", "Score", "Exam"]):
                exam_title = text
                break
        
        # Get question block selectors from config
        selectors = self.config.get("selectors", {})
        question_selectors = selectors.get("question_blocks", ["div.question-pnl"])
        
        # Try to find question blocks using configured selectors
        question_blocks = []
        for selector in question_selectors:
            blocks = soup.select(selector)
            if blocks:
                question_blocks = blocks
                break
        
        # If no question blocks found, try a more generic approach
        if not question_blocks:
            # Look for divs containing the word "question"
            candidates = soup.select("div")
            question_blocks = [
                c for c in candidates 
                if "question" in c.get_text().lower() and 
                   any(option_text in c.get_text().lower() for option_text in ["option", "answer", "choice"])
            ]
        
        results = []

        # Try to detect sections from HTML structure
        sections = []
        section_selectors = selectors.get("sections", ["div.section", "div.section-title", "h3.section"])
        
        for selector in section_selectors:
            section_elements = soup.select(selector)
            for section_elem in section_elements:
                section_name = self.clean_text(section_elem.get_text())
                if section_name:
                    sections.append(section_name)
        
        # If no sections detected, use default sections from our config
        if not sections:
            sections = self.config.get("sections", ["General Knowledge", "Pedagogy", "Subject Knowledge"])
        
        # Ensure we have at least one section
        if not sections:
            sections = ["General"]
            
        # Distribute questions to sections
        questions_per_section = len(question_blocks) // len(sections) if len(sections) > 0 else len(question_blocks)
        if questions_per_section == 0 and len(question_blocks) > 0:
            questions_per_section = 1
        
        for qi, qb in enumerate(question_blocks, start=1):
            # Extract question information
            q_num, q_text = self.extract_question_info(qb, qi)
            
            # Find options and correct answer
            options, correct_answer = self.find_correct_answer(qb)
            
            # Find chosen option
            chosen_option = self.find_chosen_option(qb)
            
            # Determine question status
            status = "not_answered"
            is_correct = False
            
            if chosen_option == "--" or chosen_option is None or chosen_option == "":
                status = "not_answered"
            elif chosen_option == correct_answer:
                status = "correct"
                is_correct = True
            else:
                status = "incorrect"
            
            # Calculate marks based on the marking scheme
            marks = self.calculate_marks(status)
            
            # Determine section based on question index
            section_index = (qi - 1) // questions_per_section if sections else 0
            section_index = min(section_index, len(sections) - 1)
            section = sections[section_index] if sections and section_index < len(sections) else "General"
            
            # Build the record
            record = {
                "q_num": q_num,
                "question": q_text,
                "options": [{"label": o["label"], "text": o["text"]} for o in options],
                "correct_answer": correct_answer,
                "chosen_option": chosen_option,
                "status": status,
                "is_correct": is_correct,
                "marks": marks,
                "section": section,
                "category": self.teacher_category
            }
            results.append(record)
        
        # Attach metadata to the results
        for result in results:
            result["exam_type"] = self._get_adapter_name()
            
        return results
        
    def process_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process parsed results to generate summary statistics with Railway exam specific details.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            
        Returns:
            Dict[str, Any]: Summary statistics including total marks, correct count, etc.
        """
        # Get the standard summary from the parent class
        summary = super().process_results(results)
        
        # Add RRB Railway Teacher exam specific details
        summary["exam_type"] = self._get_adapter_name()
        summary["category"] = self.teacher_category
        
        # Process section-wise performance
        sections = set(r.get("section") for r in results if r.get("section"))
        section_summary = {}
        
        for section in sections:
            section_questions = [r for r in results if r.get("section") == section]
            if section_questions:
                correct_count = sum(1 for r in section_questions if r.get("status") == "correct")
                incorrect_count = sum(1 for r in section_questions if r.get("status") == "incorrect")
                not_answered_count = sum(1 for r in section_questions if r.get("status") == "not_answered")
                total_score = sum(r.get("marks", 0) for r in section_questions)
                total_count = len(section_questions)
                
                section_summary[section] = {
                    "total_questions": total_count,
                    "correct_count": correct_count,
                    "incorrect_count": incorrect_count,
                    "not_answered_count": not_answered_count,
                    "total_score": total_score,
                    "correct_percentage": (correct_count / total_count * 100) if total_count > 0 else 0
                }
        
        summary["section_summary"] = section_summary
        
        # Add RRB marking scheme
        summary["marking_scheme"] = self.marking_scheme
        
        return summary