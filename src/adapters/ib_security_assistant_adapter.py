"""
IB Security Assistant Exam Adapter

This module implements a specific adapter for IB Security Assistant exams.
"""

import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup, Tag
from src.core.base_exam_adapter import BaseExamAdapter
from src.config.exam_config import ExamConfig


class IBSecurityAssistantAdapter(BaseExamAdapter):
    """
    Adapter for processing IB Security Assistant exam results.
    This adapter handles the specific HTML structure of IB Security Assistant exam result pages.
    """
    
    def __init__(self, marking_scheme: Dict[str, float] = None):
        """
        Initialize with default marking scheme for IB Security Assistant Exams
        """
        # Load configuration for this exam type
        config = ExamConfig.get_exam_config("ib_security_assistant")
        
        # Default marking scheme for IB Security Assistant
        default_marking_scheme = config.get("marking_scheme", {
            "correct": 1,
            "incorrect": -0.25,  # Typical negative marking
            "not_answered": 0
        })
        
        super().__init__(marking_scheme or default_marking_scheme)
        self.config = config
        
        # Track additional info
        self.exam_year = None
        self.tier = "I"  # Default to Tier I
    
    def _get_adapter_name(self) -> str:
        """
        Return the name of this adapter.
        
        Returns:
            str: The adapter name
        """
        year_info = f" {self.exam_year}" if self.exam_year else ""
        return f"IB Security Assistant{year_info} Tier {self.tier} Exam"
    
    def _detect_exam_details(self, html_content: str) -> None:
        """
        Detect the exam year and tier from the HTML content
        
        Args:
            html_content (str): The HTML content to analyze
        """
        # Detect year
        year_match = re.search(r'20\d{2}', html_content)
        if year_match:
            self.exam_year = year_match.group(0)
        
        # Detect tier
        tier_match = re.search(r'Tier\s+([IV]+)', html_content, re.IGNORECASE)
        if tier_match:
            self.tier = tier_match.group(1)
    
    def is_compatible(self, html_content: str) -> bool:
        """
        Check if the HTML content is compatible with this adapter.
        
        Args:
            html_content (str): The HTML content to check
            
        Returns:
            bool: True if this adapter can parse the HTML content, False otherwise
        """
        # Check for specific keywords related to IB exams
        keywords = self.config.get("keywords", [])
        
        # Look for specific keywords in the content
        has_keywords = any(keyword in html_content for keyword in keywords)
        
        # Check for specific IB markers
        ib_markers = (
            "IB" in html_content or
            "Intelligence Bureau" in html_content or
            "Security Assistant" in html_content or
            "MHA" in html_content or
            "Ministry of Home Affairs" in html_content
        )
        
        # Simple check: has keywords or IB markers
        # IB exams don't have very consistent HTML structure, so we're being lenient
        return has_keywords or ib_markers
    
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
            tuple: (question_number, question_text, language)
        """
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        q_num_selectors = selectors.get("question_number", [".qNo", ".questionNo", ".ques-no"])
        q_text_selectors = selectors.get("question_text", [".qText", ".questionText", ".ques-text"])
        
        # Try to find question number
        q_num = f"Q.{index}"  # Default fallback
        for selector in q_num_selectors:
            q_num_elem = question_block.select_one(selector)
            if q_num_elem:
                q_num_text = self.clean_text(q_num_elem.get_text())
                if q_num_text:
                    q_num = q_num_text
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
            # Get text and try to extract question part
            text = question_block.get_text()
            
            # Find the position of the first option
            option_pattern = re.compile(r'(Option [A-D]|[A-D]\)|[A-D]\.)')
            option_matches = list(option_pattern.finditer(text))
            
            if option_matches:
                first_option_pos = option_matches[0].start()
                q_text = self.clean_text(text[:first_option_pos])
            else:
                q_text = self.clean_text(text)
        
        # Try to detect language (Hindi/English) - IB exams often have bilingual questions
        language = "English"  # Default
        
        # Check for Hindi characters in the question text
        hindi_pattern = re.compile(r'[\u0900-\u097F]')
        if hindi_pattern.search(q_text):
            language = "Hindi"
        
        # If the question block has both Hindi and English sections
        hindi_elem = question_block.select_one(".hindi, .hindi-text, [lang='hi']")
        english_elem = question_block.select_one(".english, .english-text, [lang='en']")
        
        if hindi_elem and english_elem:
            # If both languages are present, default to English but store both
            q_text_hindi = self.clean_text(hindi_elem.get_text())
            q_text_english = self.clean_text(english_elem.get_text())
            
            # Use English as primary and store Hindi as secondary
            q_text = q_text_english or q_text
            language = "Bilingual"
        
        return q_num, q_text, language
    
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
        option_selectors = selectors.get("options", [".option", ".opt", ".choice"])
        
        # Try to find option elements
        option_elements = []
        for selector in option_selectors:
            elements = question_block.select(selector)
            if elements and len(elements) > 0:
                option_elements = elements[:4]  # Take up to 4 options
                break
        
        correct_answer = None
        
        # Process options if found
        for i, element in enumerate(option_elements):
            if i >= len(option_labels):
                break
                
            label = option_labels[i]
            
            # Check if option is correct
            is_correct = (
                "correct" in element.get("class", []) or 
                element.select_one(".correct, .right-ans, .correct-option")
            )
            
            if is_correct:
                correct_answer = label
            
            # Get option text
            option_text = self.clean_text(element.get_text())
            
            # If option text starts with label, remove it
            option_match = re.match(rf'{label}\s*[\.|\)]\s*(.*)', option_text)
            if option_match:
                option_text = option_match.group(1)
            
            # Check for bilingual options
            hindi_elem = element.select_one(".hindi, .hindi-text, [lang='hi']")
            english_elem = element.select_one(".english, .english-text, [lang='en']")
            
            option_text_hindi = ""
            if hindi_elem:
                option_text_hindi = self.clean_text(hindi_elem.get_text())
            
            options.append({
                "label": label,
                "text": option_text,
                "text_hindi": option_text_hindi if option_text_hindi else None,
                "is_correct": is_correct
            })
        
        # If no options found with the primary approach, try alternative methods
        if not options:
            # Try to extract options from text with regex
            text = question_block.get_text()
            option_pattern = re.compile(r'([A-D])\s*[\.|)\s*](.*?)(?=(?:[A-D]\s*[\.|)]|$|Correct|Answer|Selected))', re.DOTALL)
            option_matches = option_pattern.findall(text)
            
            for label, opt_text in option_matches:
                if label in option_labels:
                    options.append({
                        "label": label,
                        "text": self.clean_text(opt_text),
                        "text_hindi": None,
                        "is_correct": False  # Will update later if found
                    })
        
        # If still no options found, create default placeholders
        if not options:
            for label in option_labels:
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "text_hindi": None,
                    "is_correct": False
                })
        
        # Try to find correct answer in the text if not found in options
        if not correct_answer:
            text = question_block.get_text()
            
            correct_patterns = [
                re.compile(r'Correct\s+(?:Answer|Option)\s*:\s*([A-D])', re.IGNORECASE),
                re.compile(r'Answer\s*:\s*([A-D])', re.IGNORECASE)
            ]
            
            for pattern in correct_patterns:
                match = pattern.search(text)
                if match:
                    correct_answer = match.group(1)
                    # Update is_correct flag
                    for option in options:
                        if option["label"] == correct_answer:
                            option["is_correct"] = True
                    break
        
        # If still no correct answer found, default to first option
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
        # Try to find elements with "selected" or "chosen" class
        chosen_elem = question_block.select_one(".selected, .chosen, .your-answer")
        if chosen_elem:
            chosen_text = self.clean_text(chosen_elem.get_text())
            if chosen_text in ["A", "B", "C", "D"]:
                return chosen_text
        
        # Check options to see if any are marked as selected
        option_elements = question_block.select(".option, .opt, .choice")
        for elem in option_elements:
            if ("selected" in elem.get("class", []) or 
                "chosen" in elem.get("class", []) or
                elem.select_one(".selected, .chosen, .your-answer")):
                
                # Try to find which option this is
                option_text = self.clean_text(elem.get_text())
                for label in ["A", "B", "C", "D"]:
                    if option_text.startswith(label):
                        return label
        
        # Try to find chosen option in the text
        text = question_block.get_text()
        
        chosen_patterns = [
            re.compile(r'(?:Chosen|Selected|Your)\s+(?:Option|Answer)\s*:\s*([A-D]|--)', re.IGNORECASE),
            re.compile(r'Selected\s*:\s*([A-D]|--)', re.IGNORECASE)
        ]
        
        for pattern in chosen_patterns:
            match = pattern.search(text)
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
        option_selectors = selectors.get("options", [".option", ".opt", ".choice"])
        
        # Try to find option elements
        option_elements = []
        for selector in option_selectors:
            elements = question_block.select(selector)
            if elements and len(elements) > 0:
                option_elements = elements[:4]  # Take up to 4 options
                break
        
        correct_answer = None
        chosen_option = None
        
        # Process options if found
        for i, element in enumerate(option_elements):
            if i >= len(option_labels):
                break
                
            label = option_labels[i]
            
            # Check if option is correct
            is_correct = (
                "correct" in element.get("class", []) or 
                element.select_one(".correct, .right-ans, .correct-option")
            )
            
            if is_correct:
                correct_answer = label
            
            # Check if option is selected/chosen
            is_chosen = (
                "selected" in element.get("class", []) or 
                "chosen" in element.get("class", []) or
                element.select_one(".selected, .chosen, .your-answer")
            )
            
            if is_chosen:
                chosen_option = label
            
            # Get option text
            option_text = self.clean_text(element.get_text())
            
            # If option text starts with label, remove it
            option_match = re.match(rf'{label}\s*[\.|\)]\s*(.*)', option_text)
            if option_match:
                option_text = option_match.group(1)
            
            # Check for bilingual options
            hindi_elem = element.select_one(".hindi, .hindi-text, [lang='hi']")
            english_elem = element.select_one(".english, .english-text, [lang='en']")
            
            option_text_hindi = ""
            if hindi_elem:
                option_text_hindi = self.clean_text(hindi_elem.get_text())
            
            options.append({
                "label": label,
                "text": option_text,
                "text_hindi": option_text_hindi if option_text_hindi else None,
                "is_correct": is_correct
            })
        
        # If no options found with the primary approach, try alternative methods
        if not options:
            # Try to extract options from text with regex
            text = question_block.get_text()
            option_pattern = re.compile(r'([A-D])\s*[\.|)\s*](.*?)(?=(?:[A-D]\s*[\.|)]|$|Correct|Answer|Selected))', re.DOTALL)
            option_matches = option_pattern.findall(text)
            
            for label, opt_text in option_matches:
                if label in option_labels:
                    options.append({
                        "label": label,
                        "text": self.clean_text(opt_text),
                        "text_hindi": None,
                        "is_correct": False  # Will update later if found
                    })
        
        # If still no options found, create default placeholders
        if not options:
            for label in option_labels:
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "text_hindi": None,
                    "is_correct": False
                })
        
        # Try to find correct answer in the text if not found in options
        if not correct_answer:
            text = question_block.get_text()
            
            correct_patterns = [
                re.compile(r'Correct\s+(?:Answer|Option)\s*:\s*([A-D])', re.IGNORECASE),
                re.compile(r'Answer\s*:\s*([A-D])', re.IGNORECASE)
            ]
            
            for pattern in correct_patterns:
                match = pattern.search(text)
                if match:
                    correct_answer = match.group(1)
                    # Update is_correct flag
                    for option in options:
                        if option["label"] == correct_answer:
                            option["is_correct"] = True
                    break
        
        # Try to find chosen option in the text if not found in options
        if not chosen_option:
            text = question_block.get_text()
            
            chosen_patterns = [
                re.compile(r'(?:Chosen|Selected|Your)\s+(?:Option|Answer)\s*:\s*([A-D]|--)', re.IGNORECASE),
                re.compile(r'Selected\s*:\s*([A-D]|--)', re.IGNORECASE)
            ]
            
            for pattern in chosen_patterns:
                match = pattern.search(text)
                if match:
                    chosen_option = match.group(1)
                    break
        
        # If still no correct answer found, default to first option
        if not correct_answer and options:
            correct_answer = options[0]["label"]
            options[0]["is_correct"] = True
            
        return options, correct_answer, chosen_option
    
    def determine_section(self, question_block: Tag, index: int) -> str:
        """
        Determine the section for a question based on the block or index.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question
            index (int): The index of the question
            
        Returns:
            str: The section name
        """
        # Try to extract section directly from the question block
        section_elem = question_block.select_one(".section, .subject, .topic")
        if section_elem:
            section_text = self.clean_text(section_elem.get_text())
            if section_text:
                return section_text
        
        # Get default sections from config
        sections = self.config.get("sections", [
            "General Awareness",
            "Quantitative Aptitude",
            "English Language & Comprehension",
            "Logical/Analytical/Numerical Ability & Reasoning"
        ])
        
        # Distribute questions across sections based on index
        questions_per_section = 25  # Typical in IB exams
        section_index = (index - 1) // questions_per_section
        
        if section_index < len(sections):
            return sections[section_index]
        else:
            return "General"
    
    def parse_exam_html(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse the HTML content of an IB Security Assistant exam result page.
        
        Args:
            html_content (str): The HTML content to parse
            
        Returns:
            List[Dict[str, Any]]: List of parsed question data
        """
        # Detect exam details
        self._detect_exam_details(html_content)
        
        soup = BeautifulSoup(html_content, "html.parser")
        
        # Get question block selectors from config
        selectors = self.config.get("selectors", {})
        question_selectors = selectors.get("question_blocks", [".question", ".question-div", "div.ques"])
        
        # Try to find question blocks using configured selectors
        question_blocks = []
        for selector in question_selectors:
            blocks = soup.select(selector)
            if blocks:
                question_blocks = blocks
                break
        
        # If no question blocks found, try a more generic approach
        if not question_blocks:
            # Look for divs containing question patterns
            candidates = soup.select("div, table")
            question_blocks = [
                c for c in candidates 
                if (re.search(r'Q\.?\s*\d+', c.get_text()) or "Question" in c.get_text()) and 
                   any(option_text in c.get_text().lower() for option_text in ["option", "answer", "choice"])
            ]
        
        results = []
        
        for qi, qb in enumerate(question_blocks, start=1):
            # Extract question information
            q_num, q_text, language = self.extract_question_info(qb, qi)
            
            # Find options and correct answer
            options, correct_answer = self.find_correct_answer(qb)
            
            # Find chosen option
            chosen_option = self.find_chosen_option(qb)
            
            # Determine section
            section = self.determine_section(qb, qi)
            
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
                "options": [{"label": o["label"], "text": o["text"], "text_hindi": o.get("text_hindi")} for o in options],
                "correct_answer": correct_answer,
                "chosen_option": chosen_option,
                "status": status,
                "is_correct": is_correct,
                "marks": marks,
                "section": section,
                "language": language,
                "tier": self.tier,
                "year": self.exam_year
            }
            results.append(record)
        
        # Attach metadata to the results
        for result in results:
            result["exam_type"] = self._get_adapter_name()
            
        return results
        
    def process_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process parsed results to generate summary statistics with IB specific details.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            
        Returns:
            Dict[str, Any]: Summary statistics including total marks, correct count, etc.
        """
        # Get the standard summary from the parent class
        summary = super().process_results(results)
        
        # Add IB Security Assistant specific details
        summary["exam_type"] = self._get_adapter_name()
        summary["year"] = self.exam_year
        summary["tier"] = self.tier
        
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
        
        # Add language analysis - IB exams are often bilingual
        languages = set(r.get("language") for r in results if r.get("language"))
        language_summary = {}
        
        for lang in languages:
            lang_questions = [r for r in results if r.get("language") == lang]
            if lang_questions:
                correct_count = sum(1 for r in lang_questions if r.get("status") == "correct")
                total_count = len(lang_questions)
                
                language_summary[lang] = {
                    "total_questions": total_count,
                    "correct_count": correct_count,
                    "correct_percentage": (correct_count / total_count * 100) if total_count > 0 else 0
                }
        
        summary["language_summary"] = language_summary
        
        # Add cutoffs from config
        cutoffs = self.config.get("cutoffs", {})
        if cutoffs:
            summary["cutoffs"] = cutoffs
            
            # Check if total score meets overall cutoff
            overall_cutoff = cutoffs.get("overall")
            if overall_cutoff is not None:
                summary["meets_overall_cutoff"] = summary["total_score"] >= overall_cutoff
        
        # Add IB specific remarks based on performance
        if summary.get("total_score") and summary.get("total_questions"):
            score_percentage = (summary["total_score"] / summary["total_questions"]) * 100
            
            if score_percentage >= 85:
                summary["performance_level"] = "Excellent"
            elif score_percentage >= 70:
                summary["performance_level"] = "Very Good"
            elif score_percentage >= 60:
                summary["performance_level"] = "Good"
            elif score_percentage >= 50:
                summary["performance_level"] = "Average"
            else:
                summary["performance_level"] = "Below Average"
        
        return summary