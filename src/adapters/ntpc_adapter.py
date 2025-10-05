"""
RRB NTPC UG Exam Adapter

This module implements a specific adapter for RRB NTPC UG exams.
"""

import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup, Tag
from src.core.base_exam_adapter import BaseExamAdapter
from src.config.exam_config import ExamConfig


class RRBNTPCAdapter(BaseExamAdapter):
    """
    Adapter for processing RRB NTPC UG exam results.
    This adapter handles the specific HTML structure of NTPC exam result pages.
    """
    
    def __init__(self, marking_scheme: Dict[str, float] = None):
        """
        Initialize with default marking scheme for RRB NTPC Exams
        """
        # Load configuration for this exam type
        config = ExamConfig.get_exam_config("ntpc_ug")
        
        # Default marking scheme for NTPC Exams - may vary by exam
        default_marking_scheme = config.get("marking_scheme", {
            "correct": 1,
            "incorrect": -1/3,
            "not_answered": 0
        })
        
        super().__init__(marking_scheme or default_marking_scheme)
        self.config = config
        
        # Track phase information (Phase 1, Phase 2, etc.)
        self.phase = "General"
        self.difficulty_level = "General"
    
    def _get_adapter_name(self) -> str:
        """
        Return the name of this adapter.
        
        Returns:
            str: The adapter name
        """
        phase_info = f" {self.phase}" if self.phase != "General" else ""
        return f"RRB NTPC UG{phase_info} Exam"
    
    def _detect_phase_info(self, html_content: str) -> None:
        """
        Detect the exam phase and difficulty level from the HTML content
        
        Args:
            html_content (str): The HTML content to analyze
        """
        # Detect phase
        phase_match = re.search(r'(Phase\s+[I|V|X|\d]+|CBT\s+[I|V|X|\d]+|Stage\s+[I|V|X|\d]+)', html_content, re.IGNORECASE)
        if phase_match:
            self.phase = phase_match.group(1)
        
        # Detect difficulty level
        if "advanced" in html_content.lower():
            self.difficulty_level = "Advanced"
        elif "intermediate" in html_content.lower():
            self.difficulty_level = "Intermediate"
        elif "basic" in html_content.lower():
            self.difficulty_level = "Basic"
        else:
            self.difficulty_level = "General"
    
    def is_compatible(self, html_content: str) -> bool:
        """
        Check if the HTML content is compatible with this adapter.
        
        Args:
            html_content (str): The HTML content to check
            
        Returns:
            bool: True if this adapter can parse the HTML content, False otherwise
        """
        # Check for specific keywords related to RRB NTPC exams
        keywords = self.config.get("keywords", [])
        
        # Look for specific keywords in the content
        has_keywords = any(keyword in html_content for keyword in keywords)
        
        # Also check for structural elements
        soup = BeautifulSoup(html_content, "html.parser")
        
        selectors = self.config.get("selectors", {})
        question_selectors = selectors.get("question_blocks", ["div.question-block", "table.question-table"])
        
        # Check for question blocks
        has_question_blocks = any(bool(soup.select(selector)) for selector in question_selectors)
        
        # Either keywords match AND has expected structure, or structure is very specific
        # For NTPC, we're a bit more lenient since the structure can vary
        return has_keywords or has_question_blocks
    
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
        # Try to find question number and text using various selectors
        selectors = self.config.get("selectors", {})
        q_num_selectors = selectors.get("question_number", [".question-no", ".q-no", "td.bold:first-child"])
        q_text_selectors = selectors.get("question_text", [".question-text", ".q-text", "td.text-left"])
        
        # Try to find question number
        q_num = f"Q.{index}"  # Default fallback
        for selector in q_num_selectors:
            q_num_elem = question_block.select_one(selector)
            if q_num_elem:
                q_num = self.clean_text(q_num_elem.get_text())
                if not q_num:
                    q_num = f"Q.{index}"
                break
        
        # Try to find question text
        q_text = ""
        for selector in q_text_selectors:
            q_text_elem = question_block.select_one(selector)
            if q_text_elem:
                q_text = self.clean_text(q_text_elem.get_text())
                break
        
        # If still no question text, try to extract from the block directly
        if not q_text:
            # Remove option texts from the question block text
            full_text = question_block.get_text(" ")
            # Try to extract just the question text (before options)
            option_pattern = re.compile(r'(Option [A-D]|[A-D]\s*\)|[A-D]\.)')
            option_matches = list(option_pattern.finditer(full_text))
            
            if option_matches:
                first_option_pos = option_matches[0].start()
                q_text = self.clean_text(full_text[:first_option_pos])
            else:
                q_text = self.clean_text(full_text)
        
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
        
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        option_selectors = selectors.get("options", [".option", ".opt", "td.option"])
        correct_selectors = selectors.get("correct_answer", [".correct", ".right-ans", ".correct-indicator"])
        
        # Try to find option blocks
        option_blocks = []
        for selector in option_selectors:
            blocks = question_block.select(selector)
            if blocks and len(blocks) > 0:
                option_blocks = blocks[:4]  # Take up to 4 options
                break
        
        correct_answer = None
        
        # Process each option block if found
        for i, block in enumerate(option_blocks):
            if i >= len(option_labels):
                break
                
            label = option_labels[i]
            
            # Try to determine if this is the correct answer
            is_correct = any(bool(block.select_one(selector)) for selector in correct_selectors)
            if is_correct:
                correct_answer = label
            
            # Get option text
            option_text = self.clean_text(block.get_text())
            
            # If option text starts with the label (A., B., etc.), remove it
            option_match = re.match(rf'{label}\.\s*(.*)', option_text)
            if option_match:
                option_text = option_match.group(1)
            
            options.append({
                "label": label,
                "text": option_text,
                "is_correct": is_correct
            })
        
        # If no options found using the primary method, try alternative approaches
        if not options:
            # Look for option patterns in the full text
            text = question_block.get_text()
            
            # Try to match options in format "A. Option text"
            option_matches = re.findall(r'([A-D])\.\s*([^\n.]*?)(?=(?:[A-D]\.|$))', text)
            
            if option_matches:
                for label, opt_text in option_matches:
                    if label in option_labels:
                        options.append({
                            "label": label,
                            "text": self.clean_text(opt_text),
                            "is_correct": False  # Will update later if found
                        })
        
        # If still no options, create default placeholders
        if not options:
            for label in option_labels:
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "is_correct": False
                })
        
        # If correct answer wasn't found in the options, try to find it in the text
        if not correct_answer:
            text = question_block.get_text()
            correct_matches = [
                re.search(r'(?:Correct\s+Answer|Answer)\s*:\s*([A-D])', text),
                re.search(r'(?:Correct\s+Option|Option)\s*:\s*([A-D])', text)
            ]
            
            for match in correct_matches:
                if match:
                    correct_answer = match.group(1)
                    # Update is_correct flag
                    for option in options:
                        if option["label"] == correct_answer:
                            option["is_correct"] = True
                    break
        
        # Default to the first option being correct if still not found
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
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        chosen_selectors = selectors.get("chosen_option", [".selected", ".your-ans", ".chosen-indicator"])
        
        # Try to find chosen option using selectors
        for selector in chosen_selectors:
            chosen_elem = question_block.select_one(selector)
            if chosen_elem:
                # If it's a specific element with the chosen option
                chosen_text = self.clean_text(chosen_elem.get_text())
                if chosen_text in ["A", "B", "C", "D"]:
                    return chosen_text
        
        # Try to find options with "selected" or "chosen" class
        option_elements = question_block.select("[class*=option], [class*=choice]")
        for elem in option_elements:
            if ("selected" in elem.get("class", []) or 
                "chosen" in elem.get("class", []) or
                elem.select_one(".selected, .chosen")):
                
                # Try to determine which option this is
                option_text = self.clean_text(elem.get_text())
                if option_text.startswith("A"):
                    return "A"
                elif option_text.startswith("B"):
                    return "B"
                elif option_text.startswith("C"):
                    return "C"
                elif option_text.startswith("D"):
                    return "D"
        
        # Try to find chosen option in the text
        text = question_block.get_text()
        
        chosen_patterns = [
            re.search(r'(?:Chosen\s+Option|Selected)\s*:\s*([A-D]|--)', text),
            re.search(r'(?:Your\s+Answer|Marked)\s*:\s*([A-D]|--)', text)
        ]
        
        for match in chosen_patterns:
            if match:
                chosen_option = match.group(1)
                return chosen_option
                
        return None
    
    def find_options_and_answers(self, question_block: Tag) -> tuple:
        """
        Extract options, identify the correct answer and chosen option from a question block.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question and options
            
        Returns:
            tuple: (options, correct_answer, chosen_option)
        """
        option_labels = ["A", "B", "C", "D"]
        options = []
        
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        option_selectors = selectors.get("options", [".option", ".opt", "td.option"])
        correct_selectors = selectors.get("correct_answer", [".correct", ".right-ans", ".correct-indicator"])
        chosen_selectors = selectors.get("chosen_option", [".selected", ".your-ans", ".chosen-indicator"])
        
        # Try to find option blocks
        option_blocks = []
        for selector in option_selectors:
            blocks = question_block.select(selector)
            if blocks and len(blocks) > 0:
                option_blocks = blocks[:4]  # Take up to 4 options
                break
        
        correct_answer = None
        chosen_option = None
        
        # Process each option block if found
        for i, block in enumerate(option_blocks):
            if i >= len(option_labels):
                break
                
            label = option_labels[i]
            
            # Try to determine if this is the correct answer
            is_correct = any(bool(block.select_one(selector)) for selector in correct_selectors)
            if is_correct:
                correct_answer = label
            
            # Try to determine if this is the chosen option
            is_chosen = any(bool(block.select_one(selector)) for selector in chosen_selectors)
            if is_chosen:
                chosen_option = label
            
            # Get option text
            option_text = self.clean_text(block.get_text())
            
            # If option text starts with the label (A., B., etc.), remove it
            option_match = re.match(rf'{label}\.\s*(.*)', option_text)
            if option_match:
                option_text = option_match.group(1)
            
            options.append({
                "label": label,
                "text": option_text,
                "is_correct": is_correct
            })
        
        # If no options found using the primary method, try alternative approaches
        if not options:
            # Look for option patterns in the full text
            text = question_block.get_text()
            
            # Try to match options in format "A. Option text"
            option_matches = re.findall(r'([A-D])\.\s*([^\n.]*?)(?=(?:[A-D]\.|$))', text)
            
            if option_matches:
                for label, opt_text in option_matches:
                    if label in option_labels:
                        options.append({
                            "label": label,
                            "text": self.clean_text(opt_text),
                            "is_correct": False  # Will update later if found
                        })
        
        # If still no options, create default placeholders
        if not options:
            for label in option_labels:
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "is_correct": False
                })
        
        # If correct answer wasn't found in the options, try to find it in the text
        if not correct_answer:
            text = question_block.get_text()
            correct_matches = [
                re.search(r'(?:Correct\s+Answer|Answer)\s*:\s*([A-D])', text),
                re.search(r'(?:Correct\s+Option|Option)\s*:\s*([A-D])', text)
            ]
            
            for match in correct_matches:
                if match:
                    correct_answer = match.group(1)
                    # Update is_correct flag
                    for option in options:
                        if option["label"] == correct_answer:
                            option["is_correct"] = True
                    break
        
        # If chosen option wasn't found, try to find it in the text
        if not chosen_option:
            text = question_block.get_text()
            chosen_matches = [
                re.search(r'(?:Chosen\s+Option|Selected)\s*:\s*([A-D]|--)', text),
                re.search(r'(?:Your\s+Answer|Marked)\s*:\s*([A-D]|--)', text)
            ]
            
            for match in chosen_matches:
                if match:
                    chosen_option = match.group(1)
                    break
        
        # Default to the first option being correct if still not found
        if not correct_answer and options:
            correct_answer = options[0]["label"]
            options[0]["is_correct"] = True
        
        return options, correct_answer, chosen_option
    
    def extract_section(self, question_block: Tag, index: int) -> str:
        """
        Try to extract section information from a question block or determine from index.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag to search for section info
            index (int): The question index
            
        Returns:
            str: Section name
        """
        # First try to find section info in the question block
        section_elem = question_block.select_one(".section, .topic, .category")
        if section_elem:
            section = self.clean_text(section_elem.get_text())
            if section:
                return section
        
        # If not found, use the default sections from config based on index
        sections = self.config.get("sections", [
            "General Awareness", 
            "Mathematics", 
            "General Intelligence & Reasoning",
            "General Science"
        ])
        
        # Distribute questions across sections
        questions_per_section = 25  # Typical distribution in NTPC exams
        section_index = (index - 1) // questions_per_section
        
        if section_index < len(sections):
            return sections[section_index]
        else:
            return "General"
    
    def parse_exam_html(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse the HTML content of a RRB NTPC UG exam result page.
        
        Args:
            html_content (str): The HTML content to parse
            
        Returns:
            List[Dict[str, Any]]: List of parsed question data
        """
        # Detect phase info
        self._detect_phase_info(html_content)
        
        soup = BeautifulSoup(html_content, "html.parser")
        
        # Get question block selectors from config
        selectors = self.config.get("selectors", {})
        question_selectors = selectors.get("question_blocks", ["div.question-block", "table.question-table"])
        
        # Try to find question blocks using configured selectors
        question_blocks = []
        for selector in question_selectors:
            blocks = soup.select(selector)
            if blocks:
                question_blocks = blocks
                break
        
        # If no question blocks found, try a more generic approach
        if not question_blocks:
            # Look for divs containing question-like content
            candidates = soup.select("div, table")
            question_blocks = [
                c for c in candidates 
                if ("question" in c.get_text().lower() or "Q." in c.get_text()) and 
                   any(option_text in c.get_text().lower() for option_text in ["option", "answer", "choice"])
            ]
        
        results = []
        
        for qi, qb in enumerate(question_blocks, start=1):
            # Extract question information
            q_num, q_text = self.extract_question_info(qb, qi)
            
            # Find options and correct answer
            options, correct_answer = self.find_correct_answer(qb)
            
            # Find chosen option
            chosen_option = self.find_chosen_option(qb)
            
            # Determine section
            section = self.extract_section(qb, qi)
            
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
                "phase": self.phase,
                "difficulty_level": self.difficulty_level
            }
            results.append(record)
        
        # Attach metadata to the results
        for result in results:
            result["exam_type"] = self._get_adapter_name()
            
        return results
        
    def process_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process parsed results to generate summary statistics with RRB NTPC specific details.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            
        Returns:
            Dict[str, Any]: Summary statistics including total marks, correct count, etc.
        """
        # Get the standard summary from the parent class
        summary = super().process_results(results)
        
        # Add RRB NTPC UG exam specific details
        summary["exam_type"] = self._get_adapter_name()
        summary["phase"] = self.phase
        summary["difficulty_level"] = self.difficulty_level
        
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
        
        # Add RRB NTPC specific details
        cutoffs = self.config.get("cutoffs", {})
        if cutoffs:
            summary["cutoffs"] = cutoffs
        
        # Add marking scheme
        summary["marking_scheme"] = self.marking_scheme
        
        return summary