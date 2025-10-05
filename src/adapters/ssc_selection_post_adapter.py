"""
SSC Selection Post Phase 13 Adapter

This module implements a specific adapter for SSC Selection Post Phase 13 exams.
"""

import re
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup, Tag
from src.core.base_exam_adapter import BaseExamAdapter
from src.config.exam_config import ExamConfig


class SSCSelectionPostAdapter(BaseExamAdapter):
    """
    Adapter for processing SSC Selection Post Phase 13 exam results.
    This adapter handles the specific HTML structure of SSC exam result pages.
    """
    
    def __init__(self, marking_scheme: Dict[str, float] = None):
        """
        Initialize with default marking scheme for SSC Selection Post Exams
        """
        # Load configuration for this exam type
        config = ExamConfig.get_exam_config("ssc_selection_post")
        
        # Default marking scheme for SSC Selection Post - may vary by section
        default_marking_scheme = config.get("marking_scheme", {
            "correct": 2,  # SSC typically gives 2 marks for correct answers
            "incorrect": -0.5,  # Typical negative marking
            "not_answered": 0
        })
        
        super().__init__(marking_scheme or default_marking_scheme)
        self.config = config
        
        # Track additional info
        self.post_category = "General"
        self.phase_number = "13"  # Default to Phase 13
        self.tier = "I"  # Default to Tier I
    
    def _get_adapter_name(self) -> str:
        """
        Return the name of this adapter.
        
        Returns:
            str: The adapter name
        """
        return f"SSC Selection Post Phase {self.phase_number} Tier {self.tier}"
    
    def _detect_exam_details(self, html_content: str) -> None:
        """
        Detect the exam phase, tier and post category from the HTML content
        
        Args:
            html_content (str): The HTML content to analyze
        """
        # Detect phase
        phase_match = re.search(r'Phase\s+(\d+|[IVXLC]+)', html_content, re.IGNORECASE)
        if phase_match:
            self.phase_number = phase_match.group(1)
        
        # Detect tier
        tier_match = re.search(r'Tier\s+([IV]+)', html_content, re.IGNORECASE)
        if tier_match:
            self.tier = tier_match.group(1)
        
        # Detect post category (Graduate, Higher Secondary, Matriculation)
        if re.search(r'Graduate|Graduation', html_content, re.IGNORECASE):
            self.post_category = "Graduate Level"
        elif re.search(r'Higher Secondary|10\+2|12th', html_content, re.IGNORECASE):
            self.post_category = "Higher Secondary Level"
        elif re.search(r'Matriculation|10th|Matric', html_content, re.IGNORECASE):
            self.post_category = "Matriculation Level"
    
    def is_compatible(self, html_content: str) -> bool:
        """
        Check if the HTML content is compatible with this adapter.
        
        Args:
            html_content (str): The HTML content to check
            
        Returns:
            bool: True if this adapter can parse the HTML content, False otherwise
        """
        # Check for specific keywords related to SSC exams
        keywords = self.config.get("keywords", [])
        
        # Look for specific keywords in the content
        has_keywords = any(keyword in html_content for keyword in keywords)
        
        # Check for structural elements specific to SSC exams
        soup = BeautifulSoup(html_content, "html.parser")
        
        selectors = self.config.get("selectors", {})
        question_selectors = selectors.get("question_blocks", [".questionBlock", ".questionDiv"])
        
        # Check for question blocks with SSC specific structure
        has_question_blocks = any(bool(soup.select(selector)) for selector in question_selectors)
        
        # Additional SSC-specific checks
        has_ssc_markers = (
            "SSC" in html_content or 
            "Staff Selection Commission" in html_content or
            "Selection Post" in html_content
        )
        
        # Either keywords match OR has specific markers AND expected structure
        return (has_keywords or has_ssc_markers) and has_question_blocks
    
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
            tuple: (question_number, question_text, question_type)
        """
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        q_num_selectors = selectors.get("question_number", [".quesNo", ".queNo", ".qNo"])
        q_text_selectors = selectors.get("question_text", [".quesText", ".queText", ".question-text"])
        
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
            # Try to extract just the question part (before options)
            text = question_block.get_text()
            
            # Find the position of the first option
            option_pattern = re.compile(r'(Option [A-D]:|[A-D]\)|\([A-D]\)|[A-D]\.)')
            option_matches = list(option_pattern.finditer(text))
            
            if option_matches:
                first_option_pos = option_matches[0].start()
                q_text = self.clean_text(text[:first_option_pos])
            else:
                q_text = self.clean_text(text)
        
        # Try to determine question type (Normal, MSQ, Comprehension)
        question_type = "Normal"
        
        # Check for multiple select indicators
        if re.search(r'multiple\s+select|select\s+multiple|more\s+than\s+one\s+option', q_text.lower()):
            question_type = "MSQ"  # Multiple Select Question
            
        # Check for comprehension indicators
        if question_block.select_one(".passage, .comprehension, .paragraph"):
            question_type = "Comprehension"
        
        return q_num, q_text, question_type
    
    def find_correct_answer(self, question_block: Tag) -> tuple:
        """
        Extract options and identify the correct answer from a question block.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question and options
            
        Returns:
            tuple: (options, correct_answer)
        """
        # Determine question type (normal or MSQ) - needed for correct parsing
        q_text = question_block.get_text().lower()
        question_type = "MSQ" if "multiple" in q_text and "select" in q_text else "Normal"
        
        option_labels = ["A", "B", "C", "D"]
        options = []
        
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        option_selectors = selectors.get("options", [".optionDiv", ".option", ".opt"])
        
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
                element.select_one(".correct, .right-ans")
            )
            
            if is_correct:
                correct_answer = label
            
            # Get option text
            option_text = self.clean_text(element.get_text())
            
            # If option text starts with label, remove it
            option_match = re.match(rf'{label}\s*[\.|\)|:]\s*(.*)', option_text)
            if option_match:
                option_text = option_match.group(1)
            
            options.append({
                "label": label,
                "text": option_text,
                "is_correct": is_correct
            })
        
        # If no options found with the primary approach, try alternative methods
        if not options:
            # Try to extract options from the text
            text = question_block.get_text()
            option_pattern = re.compile(r'([A-D])\s*[\.|\)|:]\s*([^\n]*?)(?=(?:[A-D]\s*[\.|\)|:]|$))', re.DOTALL)
            option_matches = list(option_pattern.finditer(text))
            
            for match in option_matches:
                label = match.group(1)
                option_text = self.clean_text(match.group(2))
                
                if label in option_labels:
                    is_correct = False  # Will update later if found
                    options.append({
                        "label": label,
                        "text": option_text,
                        "is_correct": is_correct
                    })
        
        # If still no options found, create default placeholders
        if not options:
            for label in option_labels:
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "is_correct": False
                })
        
        # Try to find correct answer in the text if not found in options
        if not correct_answer:
            text = question_block.get_text()
            
            # Pattern for "Correct Answer: X" or "Correct Option(s): X"
            correct_pattern = re.compile(r'Correct\s+(?:Answer|Option\(?s?\)?)\s*:\s*([A-D](?:\s*,\s*[A-D])*)', re.IGNORECASE)
            correct_match = correct_pattern.search(text)
            
            if correct_match:
                correct_answer = correct_match.group(1).strip()
                
                # For MSQ, might have multiple correct answers like "A, B"
                if question_type == "MSQ" and "," in correct_answer:
                    correct_answers = [a.strip() for a in correct_answer.split(",")]
                    # Mark all correct options
                    for option in options:
                        if option["label"] in correct_answers:
                            option["is_correct"] = True
                else:
                    # Single correct answer - update is_correct flag
                    for option in options:
                        if option["label"] == correct_answer:
                            option["is_correct"] = True
        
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
        # Look for elements with chosen or selected class
        chosen_elem = question_block.select_one(".chosen, .selected, .your-answer")
        if chosen_elem:
            # Try to extract the option label
            chosen_text = self.clean_text(chosen_elem.get_text())
            if chosen_text in ["A", "B", "C", "D"]:
                return chosen_text
                
        # Try to find any options with chosen or selected indicators
        option_elements = question_block.select(".option, .optionDiv, .opt")
        for elem in option_elements:
            if ("chosen" in elem.get("class", []) or 
                "selected" in elem.get("class", []) or
                elem.select_one(".chosen, .selected, .marked")):
                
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
        
        # Pattern for "Chosen Option: X" or "Your Answer: X"
        chosen_pattern = re.compile(r'(?:Chosen|Selected|Your)\s+(?:Option|Answer)\s*:\s*([A-D](?:\s*,\s*[A-D])*|--)', re.IGNORECASE)
        chosen_match = chosen_pattern.search(text)
        
        if chosen_match:
            chosen_option = chosen_match.group(1).strip()
            return chosen_option
            
        return None
    
    def find_options_and_answers(self, question_block: Tag, question_type: str) -> tuple:
        """
        Extract options, identify the correct answer and chosen option from a question block.
        
        Args:
            question_block (Tag): The BeautifulSoup Tag containing the question and options
            question_type (str): The type of question (Normal, MSQ, etc.)
            
        Returns:
            tuple: (options, correct_answer, chosen_option)
        """
        option_labels = ["A", "B", "C", "D"]
        options = []
        
        # Get selectors from config
        selectors = self.config.get("selectors", {})
        option_selectors = selectors.get("options", [".optionDiv", ".option", ".opt"])
        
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
                element.select_one(".correct, .right-ans")
            )
            
            if is_correct:
                correct_answer = label
            
            # Check if option is selected/chosen
            is_chosen = (
                "selected" in element.get("class", []) or 
                "chosen" in element.get("class", []) or
                element.select_one(".selected, .chosen, .marked")
            )
            
            if is_chosen:
                chosen_option = label
            
            # Get option text
            option_text = self.clean_text(element.get_text())
            
            # If option text starts with label, remove it
            option_match = re.match(rf'{label}\s*[\.|\)|:]\s*(.*)', option_text)
            if option_match:
                option_text = option_match.group(1)
            
            options.append({
                "label": label,
                "text": option_text,
                "is_correct": is_correct
            })
        
        # If no options found with the primary approach, try alternative methods
        if not options:
            # Try to extract options from the text
            text = question_block.get_text()
            option_pattern = re.compile(r'([A-D])\s*[\.|\)|:]\s*([^\n]*?)(?=(?:[A-D]\s*[\.|\)|:]|$))', re.DOTALL)
            option_matches = list(option_pattern.finditer(text))
            
            for match in option_matches:
                label = match.group(1)
                option_text = self.clean_text(match.group(2))
                
                if label in option_labels:
                    is_correct = False  # Will update later if found
                    options.append({
                        "label": label,
                        "text": option_text,
                        "is_correct": is_correct
                    })
        
        # If still no options found, create default placeholders
        if not options:
            for label in option_labels:
                options.append({
                    "label": label,
                    "text": f"Option {label}",
                    "is_correct": False
                })
        
        # Try to find correct answer in the text if not found in options
        if not correct_answer:
            text = question_block.get_text()
            
            # Pattern for "Correct Answer: X" or "Correct Option(s): X"
            correct_pattern = re.compile(r'Correct\s+(?:Answer|Option\(?s?\)?)\s*:\s*([A-D](?:\s*,\s*[A-D])*)', re.IGNORECASE)
            correct_match = correct_pattern.search(text)
            
            if correct_match:
                correct_answer = correct_match.group(1).strip()
                
                # For MSQ, might have multiple correct answers like "A, B"
                if question_type == "MSQ" and "," in correct_answer:
                    correct_answers = [a.strip() for a in correct_answer.split(",")]
                    # Mark all correct options
                    for option in options:
                        if option["label"] in correct_answers:
                            option["is_correct"] = True
                else:
                    # Single correct answer - update is_correct flag
                    for option in options:
                        if option["label"] == correct_answer:
                            option["is_correct"] = True
        
        # Try to find chosen option in the text if not found in options
        if not chosen_option:
            text = question_block.get_text()
            
            # Pattern for "Chosen Option: X" or "Your Answer: X"
            chosen_pattern = re.compile(r'(?:Chosen|Selected|Your)\s+(?:Option|Answer)\s*:\s*([A-D](?:\s*,\s*[A-D])*|--)', re.IGNORECASE)
            chosen_match = chosen_pattern.search(text)
            
            if chosen_match:
                chosen_option = chosen_match.group(1).strip()
        
        # If still no correct answer found, default to first option
        if not correct_answer and options:
            correct_answer = options[0]["label"]
            options[0]["is_correct"] = True
        
        # Handle MSQ questions - correct_answer might be a comma-separated string
        if question_type == "MSQ" and isinstance(correct_answer, str) and "," in correct_answer:
            correct_answers = [a.strip() for a in correct_answer.split(",")]
            # Update is_correct flag for all correct options
            for option in options:
                if option["label"] in correct_answers:
                    option["is_correct"] = True
        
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
            "English Language and Comprehension",
            "Quantitative Abilities",
            "General Intelligence & Reasoning",
            "General Awareness"
        ])
        
        # Distribute questions across sections based on index
        questions_per_section = 25  # Typical in SSC exams
        section_index = (index - 1) // questions_per_section
        
        if section_index < len(sections):
            return sections[section_index]
        else:
            return "General"
    
    def parse_exam_html(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Parse the HTML content of a SSC Selection Post exam result page.
        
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
        question_selectors = selectors.get("question_blocks", [".questionBlock", ".questionDiv"])
        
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
                if re.search(r'(?:Question|Q\.)\s*\d+', c.get_text()) and 
                   any(option_text in c.get_text().lower() for option_text in ["option", "answer", "choice"])
            ]
        
        results = []
        
        for qi, qb in enumerate(question_blocks, start=1):
            # Extract question information
            q_num, q_text, q_type = self.extract_question_info(qb, qi)
            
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
            # For some SSC exams, different sections have different marking schemes
            section_marking = self.config.get("section_marking", {}).get(section, self.marking_scheme)
            marks = self.calculate_marks(status, section_marking)
            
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
                "question_type": q_type,
                "post_category": self.post_category,
                "phase": self.phase_number,
                "tier": self.tier
            }
            results.append(record)
        
        # Attach metadata to the results
        for result in results:
            result["exam_type"] = self._get_adapter_name()
            
        return results
    
    def calculate_marks(self, status: str, marking_scheme: Dict[str, float] = None) -> float:
        """
        Calculate marks for a question based on its status.
        
        Args:
            status (str): Status of the question (correct, incorrect, not_answered)
            marking_scheme (Dict[str, float], optional): Specific marking scheme to use
                                                       (defaults to self.marking_scheme)
        
        Returns:
            float: The marks for the question
        """
        scheme = marking_scheme or self.marking_scheme
        return scheme.get(status, 0)
        
    def process_results(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Process parsed results to generate summary statistics with SSC specific details.
        
        Args:
            results (List[Dict[str, Any]]): The list of parsed question data
            
        Returns:
            Dict[str, Any]: Summary statistics including total marks, correct count, etc.
        """
        # Get the standard summary from the parent class
        summary = super().process_results(results)
        
        # Add SSC Selection Post specific details
        summary["exam_type"] = self._get_adapter_name()
        summary["post_category"] = self.post_category
        summary["phase"] = self.phase_number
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
                
                # Check for sectional cutoff
                section_cutoff = self.config.get("section_cutoffs", {}).get(section)
                meets_cutoff = None
                if section_cutoff is not None:
                    meets_cutoff = total_score >= section_cutoff
                
                section_summary[section] = {
                    "total_questions": total_count,
                    "correct_count": correct_count,
                    "incorrect_count": incorrect_count,
                    "not_answered_count": not_answered_count,
                    "total_score": total_score,
                    "correct_percentage": (correct_count / total_count * 100) if total_count > 0 else 0,
                    "section_cutoff": section_cutoff,
                    "meets_cutoff": meets_cutoff
                }
        
        summary["section_summary"] = section_summary
        
        # Add overall and section cutoffs from config
        cutoffs = self.config.get("cutoffs", {})
        if cutoffs:
            summary["cutoffs"] = cutoffs
        
        # Add question type analysis
        question_types = set(r.get("question_type") for r in results if r.get("question_type"))
        type_summary = {}
        
        for q_type in question_types:
            type_questions = [r for r in results if r.get("question_type") == q_type]
            if type_questions:
                correct_count = sum(1 for r in type_questions if r.get("status") == "correct")
                total_count = len(type_questions)
                
                type_summary[q_type] = {
                    "total_questions": total_count,
                    "correct_count": correct_count,
                    "correct_percentage": (correct_count / total_count * 100) if total_count > 0 else 0
                }
        
        summary["question_type_summary"] = type_summary
        
        # Add SSC specific remarks (cutoff analysis, qualifying status, etc.)
        overall_cutoff = cutoffs.get("overall")
        if overall_cutoff is not None:
            summary["meets_overall_cutoff"] = summary["total_score"] >= overall_cutoff
        
        # Check if all section cutoffs are met
        section_cutoffs_met = all(
            s.get("meets_cutoff", True) 
            for s in section_summary.values() 
            if s.get("section_cutoff") is not None
        )
        
        summary["meets_all_section_cutoffs"] = section_cutoffs_met
        
        # Overall qualification status
        if "meets_overall_cutoff" in summary and "meets_all_section_cutoffs" in summary:
            summary["qualified"] = summary["meets_overall_cutoff"] and summary["meets_all_section_cutoffs"]
        
        return summary