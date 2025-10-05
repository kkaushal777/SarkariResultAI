import re
import csv
import json
from bs4 import BeautifulSoup

# --- Helpers ---
def clean_text(s):
    if not s:
        return ""
    # Collapse whitespace and strip
    return re.sub(r"\s+", " ", s).strip()

# --- Extract question information ---
def extract_question_info(question_block, index):
    """Extract question number and text from a question block"""
    # Question number - from the sample format
    q_num_cell = question_block.select_one("td.bold[valign='top']")
    q_num = q_num_cell.get_text().strip() if q_num_cell else f"Q.{index}"
    
    # Question text
    q_text_cell = question_block.select_one("td.bold[valign='top'][style*='text-align: left']")
    q_text = clean_text(q_text_cell.get_text()) if q_text_cell else ""
    
    if not q_text:  # Fallback
        q_text = clean_text(question_block.get_text(" "))
    
    return q_num, q_text

# --- Extract options and find correct answer ---
def find_correct_answer(question_block):
    """Extract options and identify the correct answer from a question block"""
    option_labels = ["A", "B", "C", "D"]
    options = []
    
    # Find all option cells (rightAns or wrngAns)
    option_cells = question_block.select("td.rightAns, td.wrngAns")
    
    correct_answer = None
    
    for i, cell in enumerate(option_cells):
        is_correct = "rightAns" in cell.get("class", [])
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

# --- Find chosen answer ---
def find_chosen_option(question_block):
    """Find the option chosen by the user from a question block"""
    
    # First try to find the menu-tbl table
    menu_table = question_block.select_one("table.menu-tbl")
    if menu_table:
        # Look for the cell containing "Chosen Option :"
        chosen_row = menu_table.find("td", text=lambda t: "Chosen Option" in t if t else False)
        if chosen_row and chosen_row.find_next_sibling("td"):
            return clean_text(chosen_row.find_next_sibling("td").get_text())
    
    # Fallback - try to find any cell with "Chosen Option"
    chosen_cells = question_block.find_all("td", text=lambda t: "Chosen Option" in t if t else False)
    for cell in chosen_cells:
        next_cell = cell.find_next_sibling("td")
        if next_cell:
            return clean_text(next_cell.get_text())
    
    # Last resort - try to extract from any text containing "Chosen Option: X"
    text = question_block.get_text()
    match = re.search(r'Chosen Option\s*:\s*([A-D])', text)
    if match:
        return match.group(1)
    
    return None

# --- Core parser ---
def parse_exam_html(html):
    soup = BeautifulSoup(html, "html.parser")

    # Based on the provided sample, questions are in div.question-pnl blocks
    question_blocks = soup.select("div.question-pnl")
    
    # Fallback to other common selectors if specific one not found
    if not question_blocks:
        question_blocks = soup.select("div.question, div.quesSec, li.question, div.assessmentQuestion")
        if not question_blocks:
            # Secondary fallback for generic containers
            candidates = soup.select("div, li")
            question_blocks = [c for c in candidates if c.select("input[type=radio], input[type=checkbox]")]

    results = []

    for qi, qb in enumerate(question_blocks, start=1):
        # Extract question information
        q_num, q_text = extract_question_info(qb, qi)
        
        # Find options and correct answer
        options, correct_answer = find_correct_answer(qb)
        
        # Find chosen option
        chosen_option = find_chosen_option(qb)
        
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
        marks = 0
        if status == "correct":
            marks = 1  # +1 for correct answer
        elif status == "incorrect":
            marks = -1/3  # -1/3 for wrong answer
        # not_answered remains 0
        
        # Build the record
        record = {
            "q_num": q_num,
            "question": q_text,
            "options": [{"label": o["label"], "text": o["text"]} for o in options],
            "correct_answer": correct_answer,
            "chosen_option": chosen_option,
            "status": status,
            "is_correct": is_correct,
            "marks": marks
        }
        results.append(record)

    return results

# --- I/O helpers ---
def save_csv(rows, path="output.csv"):
    keys = ["q_num", "question", "chosen_option", "correct_answer", "status", "is_correct", "marks"]
    with open(path, "w", newline='', encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in keys})

def save_json(rows, path="output.json"):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rows, f, ensure_ascii=False, indent=2)

# --- Example usage ---
if __name__ == "__main__":
    import requests
    import sys
    
    # Accept URL from command line or use default
    if len(sys.argv) > 1:
        file = sys.argv[1]
    else:
        file = "https://rrb.digialm.com//per/g22/pub/33015/touchstone/AssessmentQPHTMLMode1//33015O25121/33015O25121S8D9422/17577591689849837/237244260319636_33015O25121S8D9422E1.html"
    
    print(f"Fetching content from: {file}")
    
    try:
        # Handle both URLs and local files
        if file.startswith(('http://', 'https://')):
            response = requests.get(file)
            html = response.text
        else:
            with open(file, 'r', encoding='utf-8') as f:
                html = f.read()
        
        # Test with sample HTML if provided as command line argument
        if len(sys.argv) > 2 and sys.argv[2] == '--test':
            html = sys.argv[3] if len(sys.argv) > 3 else '''
            <div class="question-pnl">...</div>
            '''
        
        # Parse and save results
        rows = parse_exam_html(html)
        save_json(rows, "answers.json")
        
        # Print summary
        correct_count = sum(1 for r in rows if r.get("status") == "correct")
        incorrect_count = sum(1 for r in rows if r.get("status") == "incorrect")
        not_answered_count = sum(1 for r in rows if r.get("status") == "not_answered")
        total_marks = sum(r.get("marks", 0) for r in rows)
        
        print(f"Parsed {len(rows)} questions.")
        print(f"Correct answers: {correct_count} / {len(rows)} ({correct_count/len(rows)*100:.1f}%)")
        print(f"Incorrect answers: {incorrect_count} / {len(rows)} ({incorrect_count/len(rows)*100:.1f}%)")
        print(f"Not answered: {not_answered_count} / {len(rows)} ({not_answered_count/len(rows)*100:.1f}%)")
        print(f"Total Marks: {total_marks:.2f}")
        print(f"Results saved to answers.json")
        
    except Exception as e:
        print(f"Error: {e}")
        print("If providing HTML directly, use: python tgtanswer.py --test '<html>...</html>'")
        sys.exit(1)