// This file implements a client-side version of the exam result parser
// It's designed to work on GitHub Pages without server-side processing

class ExamResultParser {
    constructor() {
        this.results = [];
    }

    cleanText(s) {
        if (!s) return "";
        // Collapse whitespace and strip
        return s.replace(/\s+/g, " ").trim();
    }

    extractQuestionInfo(questionBlock, index) {
        // Question number - from the sample format
        const qNumCell = questionBlock.querySelector("td.bold[valign='top']");
        const qNum = qNumCell ? qNumCell.textContent.trim() : `Q.${index}`;
        
        // Question text
        const qTextCell = questionBlock.querySelector("td.bold[valign='top'][style*='text-align: left']");
        const qText = qTextCell ? this.cleanText(qTextCell.textContent) : "";
        
        return [qNum, qText || this.cleanText(questionBlock.textContent)];
    }

    findCorrectAnswer(questionBlock) {
        const optionLabels = ["A", "B", "C", "D"];
        const options = [];
        
        // Find all option cells (rightAns or wrngAns)
        const optionCells = questionBlock.querySelectorAll("td.rightAns, td.wrngAns");
        
        let correctAnswer = null;
        
        for (let i = 0; i < optionCells.length; i++) {
            const cell = optionCells[i];
            const isCorrect = cell.classList.contains("rightAns");
            let optionText = this.cleanText(cell.textContent);
            
            // Extract just the text part (after A., B., etc.)
            const optionMatch = optionText.match(/[A-D]\.\s*(.*)/);
            if (optionMatch) {
                optionText = optionMatch[1];
            }
            
            if (isCorrect) {
                correctAnswer = optionLabels[i];
            }
            
            options.push({
                label: optionLabels[i],
                text: optionText,
                is_correct: isCorrect
            });
        }
        
        return [options, correctAnswer];
    }

    findChosenOption(questionBlock) {
        // First try to find the menu-tbl table
        const menuTable = questionBlock.querySelector("table.menu-tbl");
        if (menuTable) {
            // Look for the cell containing "Chosen Option :"
            const chosenCells = Array.from(menuTable.querySelectorAll("td")).filter(
                cell => cell.textContent && cell.textContent.includes("Chosen Option")
            );
            
            if (chosenCells.length > 0) {
                const nextCell = chosenCells[0].nextElementSibling;
                if (nextCell) {
                    return this.cleanText(nextCell.textContent);
                }
            }
        }
        
        // Fallback - try to find any cell with "Chosen Option"
        const chosenCells = Array.from(questionBlock.querySelectorAll("td")).filter(
            cell => cell.textContent && cell.textContent.includes("Chosen Option")
        );
        
        for (const cell of chosenCells) {
            const nextCell = cell.nextElementSibling;
            if (nextCell) {
                return this.cleanText(nextCell.textContent);
            }
        }
        
        // Last resort - try to extract from any text containing "Chosen Option: X"
        const text = questionBlock.textContent;
        const match = /Chosen Option\s*:\s*([A-D])/.exec(text);
        if (match) {
            return match[1];
        }
        
        return null;
    }

    parseExamHtml(html) {
        const parser = new DOMParser();
        const doc = parser.parseFromString(html, "text/html");
        
        // Based on the provided sample, questions are in div.question-pnl blocks
        let questionBlocks = doc.querySelectorAll("div.question-pnl");
        
        // Fallback to other common selectors if specific one not found
        if (!questionBlocks.length) {
            questionBlocks = doc.querySelectorAll("div.question, div.quesSec, li.question, div.assessmentQuestion");
            
            if (!questionBlocks.length) {
                // Secondary fallback for generic containers
                const candidates = doc.querySelectorAll("div, li");
                questionBlocks = Array.from(candidates).filter(c => 
                    c.querySelectorAll("input[type=radio], input[type=checkbox]").length > 0
                );
            }
        }
        
        this.results = [];

        for (let qi = 0; qi < questionBlocks.length; qi++) {
            const qb = questionBlocks[qi];
            
            // Extract question information
            const [qNum, qText] = this.extractQuestionInfo(qb, qi + 1);
            
            // Find options and correct answer
            const [options, correctAnswer] = this.findCorrectAnswer(qb);
            
            // Find chosen option
            const chosenOption = this.findChosenOption(qb);
            
            // Determine question status
            let status = "not_answered";
            let isCorrect = false;
            
            if (chosenOption === "--" || chosenOption === null || chosenOption === "") {
                status = "not_answered";
            } else if (chosenOption === correctAnswer) {
                status = "correct";
                isCorrect = true;
            } else {
                status = "incorrect";
            }
            
            // Build the record
            const record = {
                q_num: qNum,
                question: qText,
                options: options.map(o => ({
                    label: o.label,
                    text: o.text
                })),
                correct_answer: correctAnswer,
                chosen_option: chosenOption,
                status: status,
                is_correct: isCorrect
            };
            
            this.results.push(record);
        }

        return this.results;
    }

    getStatistics() {
        const totalQuestions = this.results.length;
        const correctCount = this.results.filter(r => r.status === "correct").length;
        const incorrectCount = this.results.filter(r => r.status === "incorrect").length;
        const notAnsweredCount = this.results.filter(r => r.status === "not_answered").length;
        
        return {
            totalQuestions,
            correctCount,
            incorrectCount,
            notAnsweredCount,
            correctPercentage: totalQuestions ? (correctCount / totalQuestions * 100).toFixed(1) : 0,
            incorrectPercentage: totalQuestions ? (incorrectCount / totalQuestions * 100).toFixed(1) : 0,
            notAnsweredPercentage: totalQuestions ? (notAnsweredCount / totalQuestions * 100).toFixed(1) : 0
        };
    }

    exportToCSV() {
        const headers = ["Question Number", "Question", "Chosen Option", "Correct Answer", "Status", "Is Correct"];
        
        let csvContent = headers.join(",") + "\n";
        
        for (const result of this.results) {
            const row = [
                `"${result.q_num}"`,
                `"${result.question.replace(/"/g, '""')}"`,
                `"${result.chosen_option || ''}"`,
                `"${result.correct_answer || ''}"`,
                `"${result.status}"`,
                result.is_correct
            ];
            
            csvContent += row.join(",") + "\n";
        }
        
        const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
        const link = document.createElement("a");
        
        const url = URL.createObjectURL(blob);
        link.setAttribute("href", url);
        link.setAttribute("download", `exam_results_${Date.now()}.csv`);
        link.style.display = "none";
        
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }

    exportToJSON() {
        const jsonContent = JSON.stringify(this.results, null, 2);
        const blob = new Blob([jsonContent], { type: "application/json;charset=utf-8;" });
        const link = document.createElement("a");
        
        const url = URL.createObjectURL(blob);
        link.setAttribute("href", url);
        link.setAttribute("download", `exam_results_${Date.now()}.json`);
        link.style.display = "none";
        
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
    }
}