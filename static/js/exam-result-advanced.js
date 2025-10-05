/**
 * Exam Result Advanced Features
 * 
 * This file extends the sarkari-features.js file with advanced functionality specifically
 * for the exam result processing features of the application.
 */

document.addEventListener('DOMContentLoaded', function() {
    console.log('Exam Result Advanced Features loaded');
    
    // Initialize advanced features
    initializeAdvancedSearch();
    initializeQuestionFilters();
    initializeExportOptions();
    initializeResultAnalytics();
    initializeComparisonTools();
});

/**
 * Advanced search functionality with filters for question types, subjects, etc.
 */
function initializeAdvancedSearch() {
    // Check if we're on a page with search functionality
    const searchForm = document.querySelector('form.search-form');
    if (!searchForm) return;

    // Create advanced search toggle button
    const advancedSearchBtn = document.createElement('button');
    advancedSearchBtn.type = 'button';
    advancedSearchBtn.className = 'btn btn-outline-secondary mt-2';
    advancedSearchBtn.textContent = 'Advanced Search Options';
    
    // Create advanced search container
    const advancedSearchContainer = document.createElement('div');
    advancedSearchContainer.className = 'advanced-search-container mt-3 p-3 border rounded';
    advancedSearchContainer.style.display = 'none';
    
    // Add filter options
    advancedSearchContainer.innerHTML = `
        <div class="row">
            <div class="col-md-4">
                <label for="questionType">Question Type:</label>
                <select class="form-control" id="questionType" name="questionType">
                    <option value="">All Types</option>
                    <option value="mcq">Multiple Choice</option>
                    <option value="descriptive">Descriptive</option>
                    <option value="numerical">Numerical</option>
                </select>
            </div>
            <div class="col-md-4">
                <label for="subject">Subject:</label>
                <select class="form-control" id="subject" name="subject">
                    <option value="">All Subjects</option>
                    <option value="mathematics">Mathematics</option>
                    <option value="science">Science</option>
                    <option value="history">History</option>
                    <option value="geography">Geography</option>
                    <option value="reasoning">Reasoning</option>
                    <option value="general-knowledge">General Knowledge</option>
                </select>
            </div>
            <div class="col-md-4">
                <label for="difficulty">Difficulty Level:</label>
                <select class="form-control" id="difficulty" name="difficulty">
                    <option value="">All Levels</option>
                    <option value="easy">Easy</option>
                    <option value="medium">Medium</option>
                    <option value="hard">Hard</option>
                </select>
            </div>
        </div>
        <div class="row mt-2">
            <div class="col-md-6">
                <label for="dateFrom">Date From:</label>
                <input type="date" class="form-control" id="dateFrom" name="dateFrom">
            </div>
            <div class="col-md-6">
                <label for="dateTo">Date To:</label>
                <input type="date" class="form-control" id="dateTo" name="dateTo">
            </div>
        </div>
        <div class="row mt-2">
            <div class="col-md-12">
                <label for="resultStatus">Result Status:</label>
                <select class="form-control" id="resultStatus" name="resultStatus">
                    <option value="">All</option>
                    <option value="pass">Pass</option>
                    <option value="fail">Fail</option>
                    <option value="awaited">Awaited</option>
                </select>
            </div>
        </div>
    `;
    
    // Toggle advanced search display
    advancedSearchBtn.addEventListener('click', function() {
        if (advancedSearchContainer.style.display === 'none') {
            advancedSearchContainer.style.display = 'block';
            advancedSearchBtn.textContent = 'Hide Advanced Search';
        } else {
            advancedSearchContainer.style.display = 'none';
            advancedSearchBtn.textContent = 'Advanced Search Options';
        }
    });
    
    // Insert into DOM
    searchForm.appendChild(advancedSearchBtn);
    searchForm.appendChild(advancedSearchContainer);
}

/**
 * Question filters for results page
 */
function initializeQuestionFilters() {
    // Check if we're on the results page
    const resultsContainer = document.querySelector('.results-container');
    if (!resultsContainer) return;

    // Create filter container
    const filterContainer = document.createElement('div');
    filterContainer.className = 'filter-container mb-4 p-3 bg-light border rounded';
    filterContainer.innerHTML = `
        <h4>Filter Results</h4>
        <div class="row">
            <div class="col-md-3">
                <div class="form-check">
                    <input class="form-check-input filter-checkbox" type="checkbox" value="correct" id="filterCorrect" checked>
                    <label class="form-check-label" for="filterCorrect">
                        Correct Answers
                    </label>
                </div>
            </div>
            <div class="col-md-3">
                <div class="form-check">
                    <input class="form-check-input filter-checkbox" type="checkbox" value="incorrect" id="filterIncorrect" checked>
                    <label class="form-check-label" for="filterIncorrect">
                        Incorrect Answers
                    </label>
                </div>
            </div>
            <div class="col-md-3">
                <div class="form-check">
                    <input class="form-check-input filter-checkbox" type="checkbox" value="skipped" id="filterSkipped" checked>
                    <label class="form-check-label" for="filterSkipped">
                        Skipped Questions
                    </label>
                </div>
            </div>
            <div class="col-md-3">
                <div class="form-check">
                    <input class="form-check-input filter-checkbox" type="checkbox" value="bookmarked" id="filterBookmarked">
                    <label class="form-check-label" for="filterBookmarked">
                        Bookmarked Only
                    </label>
                </div>
            </div>
        </div>
        <div class="row mt-2">
            <div class="col-md-12">
                <div class="form-group">
                    <label for="questionTextSearch">Search in Questions:</label>
                    <input type="text" class="form-control" id="questionTextSearch" placeholder="Enter keywords...">
                </div>
            </div>
        </div>
    `;
    
    // Add filter functionality
    const filterCheckboxes = filterContainer.querySelectorAll('.filter-checkbox');
    filterCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', applyFilters);
    });
    
    const searchInput = filterContainer.querySelector('#questionTextSearch');
    searchInput.addEventListener('keyup', applyFilters);
    
    // Insert at the top of results container
    resultsContainer.insertBefore(filterContainer, resultsContainer.firstChild);
    
    // Implement bookmark functionality for questions
    implementBookmarkFeature();
}

/**
 * Apply the selected filters to the question results
 */
function applyFilters() {
    const showCorrect = document.getElementById('filterCorrect').checked;
    const showIncorrect = document.getElementById('filterIncorrect').checked;
    const showSkipped = document.getElementById('filterSkipped').checked;
    const showBookmarkedOnly = document.getElementById('filterBookmarked').checked;
    const searchText = document.getElementById('questionTextSearch').value.toLowerCase();
    
    const questions = document.querySelectorAll('.question-item');
    
    questions.forEach(question => {
        const isCorrect = question.classList.contains('correct-answer');
        const isIncorrect = question.classList.contains('incorrect-answer');
        const isSkipped = question.classList.contains('skipped-question');
        const isBookmarked = question.classList.contains('bookmarked');
        
        // Search text filter
        const questionText = question.textContent.toLowerCase();
        const matchesSearch = searchText === '' || questionText.includes(searchText);
        
        let shouldShow = false;
        
        if (showBookmarkedOnly) {
            shouldShow = isBookmarked && matchesSearch;
        } else {
            if (isCorrect && showCorrect && matchesSearch) shouldShow = true;
            if (isIncorrect && showIncorrect && matchesSearch) shouldShow = true;
            if (isSkipped && showSkipped && matchesSearch) shouldShow = true;
        }
        
        question.style.display = shouldShow ? 'block' : 'none';
    });
    
    // Update result counts after filtering
    updateFilteredResultCounts();
}

/**
 * Update counts of filtered results
 */
function updateFilteredResultCounts() {
    const visibleQuestions = document.querySelectorAll('.question-item[style="display: block;"]');
    const totalQuestions = document.querySelectorAll('.question-item').length;
    
    const filterSummary = document.querySelector('.filter-summary');
    if (filterSummary) {
        filterSummary.innerHTML = `Showing ${visibleQuestions.length} of ${totalQuestions} questions`;
    } else {
        const summary = document.createElement('div');
        summary.className = 'filter-summary text-muted mt-2';
        summary.innerHTML = `Showing ${visibleQuestions.length} of ${totalQuestions} questions`;
        
        const filterContainer = document.querySelector('.filter-container');
        if (filterContainer) {
            filterContainer.appendChild(summary);
        }
    }
}

/**
 * Implement the bookmark feature for questions
 */
function implementBookmarkFeature() {
    const questions = document.querySelectorAll('.question-item');
    
    questions.forEach(question => {
        // Create bookmark button
        const bookmarkBtn = document.createElement('button');
        bookmarkBtn.className = 'btn btn-sm btn-outline-warning bookmark-btn ml-2';
        bookmarkBtn.innerHTML = '<i class="far fa-bookmark"></i> Bookmark';
        
        // Check if already bookmarked (saved in localStorage)
        const questionId = question.getAttribute('data-question-id') || question.id;
        const bookmarks = JSON.parse(localStorage.getItem('bookmarkedQuestions') || '[]');
        
        if (bookmarks.includes(questionId)) {
            question.classList.add('bookmarked');
            bookmarkBtn.innerHTML = '<i class="fas fa-bookmark"></i> Bookmarked';
            bookmarkBtn.classList.add('active');
        }
        
        // Toggle bookmark status
        bookmarkBtn.addEventListener('click', function() {
            const bookmarks = JSON.parse(localStorage.getItem('bookmarkedQuestions') || '[]');
            
            if (bookmarks.includes(questionId)) {
                // Remove bookmark
                const index = bookmarks.indexOf(questionId);
                bookmarks.splice(index, 1);
                question.classList.remove('bookmarked');
                bookmarkBtn.innerHTML = '<i class="far fa-bookmark"></i> Bookmark';
                bookmarkBtn.classList.remove('active');
            } else {
                // Add bookmark
                bookmarks.push(questionId);
                question.classList.add('bookmarked');
                bookmarkBtn.innerHTML = '<i class="fas fa-bookmark"></i> Bookmarked';
                bookmarkBtn.classList.add('active');
            }
            
            localStorage.setItem('bookmarkedQuestions', JSON.stringify(bookmarks));
            
            // Re-apply filters if bookmark filter is active
            if (document.getElementById('filterBookmarked').checked) {
                applyFilters();
            }
        });
        
        // Add bookmark button to question
        const actionArea = question.querySelector('.question-actions') || question;
        actionArea.appendChild(bookmarkBtn);
    });
}

/**
 * Export options for saving results in different formats
 */
function initializeExportOptions() {
    // Check if we're on the results page
    const resultsContainer = document.querySelector('.results-container');
    if (!resultsContainer) return;

    // Create export options container
    const exportContainer = document.createElement('div');
    exportContainer.className = 'export-container mb-4 text-right';
    exportContainer.innerHTML = `
        <div class="btn-group">
            <button type="button" class="btn btn-success dropdown-toggle" data-toggle="dropdown" aria-haspopup="true" aria-expanded="false">
                Export Results
            </button>
            <div class="dropdown-menu dropdown-menu-right">
                <a class="dropdown-item export-option" data-format="pdf" href="#">Export as PDF</a>
                <a class="dropdown-item export-option" data-format="excel" href="#">Export as Excel</a>
                <a class="dropdown-item export-option" data-format="csv" href="#">Export as CSV</a>
                <a class="dropdown-item export-option" data-format="json" href="#">Export as JSON</a>
                <div class="dropdown-divider"></div>
                <a class="dropdown-item export-option" data-format="print" href="#">Print Results</a>
            </div>
        </div>
    `;
    
    // Add export functionality
    const exportOptions = exportContainer.querySelectorAll('.export-option');
    exportOptions.forEach(option => {
        option.addEventListener('click', function(e) {
            e.preventDefault();
            const format = this.getAttribute('data-format');
            exportResults(format);
        });
    });
    
    // Insert at the top right of results container
    const filterContainer = resultsContainer.querySelector('.filter-container');
    if (filterContainer) {
        // Create a wrapper to contain both filter and export
        const actionWrapper = document.createElement('div');
        actionWrapper.className = 'action-wrapper d-flex justify-content-between align-items-start mb-4';
        
        // Move filter container into wrapper
        resultsContainer.insertBefore(actionWrapper, filterContainer);
        actionWrapper.appendChild(filterContainer);
        actionWrapper.appendChild(exportContainer);
        
        // Update styles for this layout
        filterContainer.className = 'filter-container p-3 bg-light border rounded flex-grow-1 mr-3';
        filterContainer.style.marginBottom = '0';
    } else {
        resultsContainer.insertBefore(exportContainer, resultsContainer.firstChild);
    }
}

/**
 * Export results in different formats
 */
function exportResults(format) {
    // Get visible questions (respecting filters)
    const visibleQuestions = Array.from(document.querySelectorAll('.question-item')).filter(q => 
        q.style.display !== 'none'
    );
    
    // Prepare data for export
    const exportData = visibleQuestions.map(q => {
        return {
            id: q.getAttribute('data-question-id') || q.id,
            question: q.querySelector('.question-text') ? q.querySelector('.question-text').textContent.trim() : '',
            userAnswer: q.querySelector('.user-answer') ? q.querySelector('.user-answer').textContent.trim() : '',
            correctAnswer: q.querySelector('.correct-answer-text') ? q.querySelector('.correct-answer-text').textContent.trim() : '',
            isCorrect: q.classList.contains('correct-answer'),
            isSkipped: q.classList.contains('skipped-question'),
            subject: q.getAttribute('data-subject') || '',
            type: q.getAttribute('data-type') || '',
            marks: q.getAttribute('data-marks') || '1'
        };
    });
    
    switch(format) {
        case 'pdf':
            alert('Generating PDF export...');
            // In a real implementation, we would use a library like jsPDF
            console.log('PDF export data:', exportData);
            break;
        
        case 'excel':
            alert('Generating Excel export...');
            // In a real implementation, we would use a library like SheetJS
            console.log('Excel export data:', exportData);
            break;
            
        case 'csv':
            // Simple CSV export
            let csvContent = 'data:text/csv;charset=utf-8,';
            
            // Headers
            csvContent += 'ID,Question,User Answer,Correct Answer,Is Correct,Is Skipped,Subject,Type,Marks\n';
            
            // Data rows
            exportData.forEach(item => {
                csvContent += `"${item.id}","${item.question.replace(/"/g, '""')}","${item.userAnswer.replace(/"/g, '""')}",`;
                csvContent += `"${item.correctAnswer.replace(/"/g, '""')}","${item.isCorrect}","${item.isSkipped}",`;
                csvContent += `"${item.subject}","${item.type}","${item.marks}"\n`;
            });
            
            // Create download link
            const encodedUri = encodeURI(csvContent);
            const link = document.createElement('a');
            link.setAttribute('href', encodedUri);
            link.setAttribute('download', 'exam_results.csv');
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            break;
            
        case 'json':
            // JSON export
            const jsonContent = JSON.stringify(exportData, null, 2);
            const jsonBlob = new Blob([jsonContent], { type: 'application/json' });
            const jsonUrl = URL.createObjectURL(jsonBlob);
            
            const jsonLink = document.createElement('a');
            jsonLink.setAttribute('href', jsonUrl);
            jsonLink.setAttribute('download', 'exam_results.json');
            document.body.appendChild(jsonLink);
            jsonLink.click();
            document.body.removeChild(jsonLink);
            URL.revokeObjectURL(jsonUrl);
            break;
            
        case 'print':
            window.print();
            break;
            
        default:
            console.error('Unknown export format:', format);
    }
}

/**
 * Initialize result analytics with charts and statistics
 */
function initializeResultAnalytics() {
    // Check if we're on the results page
    const resultsContainer = document.querySelector('.results-container');
    if (!resultsContainer) return;
    
    // Create analytics container
    const analyticsContainer = document.createElement('div');
    analyticsContainer.className = 'analytics-container mt-4 mb-4 p-3 border rounded';
    analyticsContainer.innerHTML = `
        <h4>Result Analytics</h4>
        <div class="row">
            <div class="col-md-4">
                <div class="analytics-card p-3 mb-3 bg-light border rounded">
                    <h5>Performance Summary</h5>
                    <div class="summary-stats">
                        <div class="progress mb-3" style="height: 24px;">
                            <div class="progress-bar bg-success" role="progressbar" id="correctAnswersBar" style="width: 0%;" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">0%</div>
                            <div class="progress-bar bg-danger" role="progressbar" id="incorrectAnswersBar" style="width: 0%;" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">0%</div>
                            <div class="progress-bar bg-warning" role="progressbar" id="skippedAnswersBar" style="width: 0%;" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">0%</div>
                        </div>
                        <div class="d-flex justify-content-between text-center mb-2">
                            <div>
                                <div class="h4 mb-0" id="correctCount">0</div>
                                <div class="small text-muted">Correct</div>
                            </div>
                            <div>
                                <div class="h4 mb-0" id="incorrectCount">0</div>
                                <div class="small text-muted">Incorrect</div>
                            </div>
                            <div>
                                <div class="h4 mb-0" id="skippedCount">0</div>
                                <div class="small text-muted">Skipped</div>
                            </div>
                            <div>
                                <div class="h4 mb-0" id="totalScore">0</div>
                                <div class="small text-muted">Score</div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="analytics-card p-3 mb-3 bg-light border rounded">
                    <h5>Subject-wise Performance</h5>
                    <div id="subjectWiseChart" style="height: 200px; display: flex; align-items: center; justify-content: center;">
                        <div class="text-muted">Subject data visualization will appear here</div>
                    </div>
                </div>
            </div>
            <div class="col-md-4">
                <div class="analytics-card p-3 mb-3 bg-light border rounded">
                    <h5>Difficulty Analysis</h5>
                    <div id="difficultyChart" style="height: 200px; display: flex; align-items: center; justify-content: center;">
                        <div class="text-muted">Difficulty distribution visualization will appear here</div>
                    </div>
                </div>
            </div>
        </div>
        <div class="row">
            <div class="col-md-12">
                <div class="analytics-card p-3 bg-light border rounded">
                    <h5>Improvement Areas</h5>
                    <div id="improvementAreas" class="p-2">
                        <p>Analysis of your performance will appear here, highlighting areas where you can improve.</p>
                    </div>
                </div>
            </div>
        </div>
    `;
    
    // Insert analytics container after the results
    const questionsList = resultsContainer.querySelector('.questions-list') || resultsContainer.lastChild;
    resultsContainer.insertBefore(analyticsContainer, questionsList.nextSibling);
    
    // Calculate and update statistics
    calculateAndDisplayStatistics();
}

/**
 * Calculate and display result statistics
 */
function calculateAndDisplayStatistics() {
    const questions = document.querySelectorAll('.question-item');
    
    let correctCount = 0;
    let incorrectCount = 0;
    let skippedCount = 0;
    let totalScore = 0;
    
    const subjectData = {};
    const difficultyData = {
        easy: { correct: 0, incorrect: 0, skipped: 0, total: 0 },
        medium: { correct: 0, incorrect: 0, skipped: 0, total: 0 },
        hard: { correct: 0, incorrect: 0, skipped: 0, total: 0 }
    };
    
    // Process each question
    questions.forEach(question => {
        const isCorrect = question.classList.contains('correct-answer');
        const isIncorrect = question.classList.contains('incorrect-answer');
        const isSkipped = question.classList.contains('skipped-question');
        const subject = question.getAttribute('data-subject') || 'Unknown';
        const difficulty = question.getAttribute('data-difficulty') || 'medium';
        const marks = parseInt(question.getAttribute('data-marks') || '1');
        
        // Update counts
        if (isCorrect) {
            correctCount++;
            totalScore += marks;
        } else if (isIncorrect) {
            incorrectCount++;
        } else if (isSkipped) {
            skippedCount++;
        }
        
        // Update subject data
        if (!subjectData[subject]) {
            subjectData[subject] = { correct: 0, incorrect: 0, skipped: 0, total: 0 };
        }
        
        if (isCorrect) {
            subjectData[subject].correct++;
            difficultyData[difficulty].correct++;
        } else if (isIncorrect) {
            subjectData[subject].incorrect++;
            difficultyData[difficulty].incorrect++;
        } else if (isSkipped) {
            subjectData[subject].skipped++;
            difficultyData[difficulty].skipped++;
        }
        
        subjectData[subject].total++;
        difficultyData[difficulty].total++;
    });
    
    // Update the UI with statistics
    const totalQuestions = correctCount + incorrectCount + skippedCount;
    
    if (totalQuestions > 0) {
        const correctPercent = Math.round((correctCount / totalQuestions) * 100);
        const incorrectPercent = Math.round((incorrectCount / totalQuestions) * 100);
        const skippedPercent = Math.round((skippedCount / totalQuestions) * 100);
        
        // Update progress bars
        document.getElementById('correctAnswersBar').style.width = `${correctPercent}%`;
        document.getElementById('correctAnswersBar').textContent = `${correctPercent}%`;
        document.getElementById('correctAnswersBar').setAttribute('aria-valuenow', correctPercent);
        
        document.getElementById('incorrectAnswersBar').style.width = `${incorrectPercent}%`;
        document.getElementById('incorrectAnswersBar').textContent = `${incorrectPercent}%`;
        document.getElementById('incorrectAnswersBar').setAttribute('aria-valuenow', incorrectPercent);
        
        document.getElementById('skippedAnswersBar').style.width = `${skippedPercent}%`;
        document.getElementById('skippedAnswersBar').textContent = `${skippedPercent}%`;
        document.getElementById('skippedAnswersBar').setAttribute('aria-valuenow', skippedPercent);
        
        // Update counts
        document.getElementById('correctCount').textContent = correctCount;
        document.getElementById('incorrectCount').textContent = incorrectCount;
        document.getElementById('skippedCount').textContent = skippedCount;
        document.getElementById('totalScore').textContent = totalScore;
        
        // Generate improvement areas text
        const improvementAreasElem = document.getElementById('improvementAreas');
        if (improvementAreasElem) {
            let improvementHTML = '';
            
            // Find subjects with low performance
            const subjectsNeedingImprovement = [];
            for (const subject in subjectData) {
                const data = subjectData[subject];
                if (data.total > 0) {
                    const correctRate = (data.correct / data.total) * 100;
                    if (correctRate < 60) {
                        subjectsNeedingImprovement.push({
                            name: subject,
                            rate: correctRate
                        });
                    }
                }
            }
            
            subjectsNeedingImprovement.sort((a, b) => a.rate - b.rate);
            
            if (subjectsNeedingImprovement.length > 0) {
                improvementHTML += '<h6>Subjects to Focus On:</h6>';
                improvementHTML += '<ul>';
                subjectsNeedingImprovement.forEach(subject => {
                    improvementHTML += `<li><strong>${subject.name}</strong>: ${Math.round(subject.rate)}% correct - needs improvement</li>`;
                });
                improvementHTML += '</ul>';
            }
            
            // Check difficulty performance
            if (difficultyData.hard.total > 0 && (difficultyData.hard.correct / difficultyData.hard.total) < 0.5) {
                improvementHTML += '<p>You might need more practice with difficult questions.</p>';
            }
            
            if (skippedCount > totalQuestions * 0.2) {
                improvementHTML += '<p>You skipped a significant number of questions. Work on time management or building confidence in answering questions.</p>';
            }
            
            // Overall performance assessment
            const overallPerformance = (correctCount / totalQuestions) * 100;
            if (overallPerformance >= 80) {
                improvementHTML += '<p>Overall performance: <span class="text-success">Excellent</span>. Keep up the good work!</p>';
            } else if (overallPerformance >= 60) {
                improvementHTML += '<p>Overall performance: <span class="text-primary">Good</span>. Focus on improving your weaker areas.</p>';
            } else if (overallPerformance >= 40) {
                improvementHTML += '<p>Overall performance: <span class="text-warning">Average</span>. Consider more thorough preparation.</p>';
            } else {
                improvementHTML += '<p>Overall performance: <span class="text-danger">Needs improvement</span>. Consider revisiting fundamental concepts.</p>';
            }
            
            improvementAreasElem.innerHTML = improvementHTML;
        }
    }
}

/**
 * Initialize comparison tools for comparing with previous results
 * or with averages
 */
function initializeComparisonTools() {
    // Check if we're on the results page and have previous results
    const resultsContainer = document.querySelector('.results-container');
    if (!resultsContainer) return;
    
    // Get previous results from localStorage
    const previousResults = JSON.parse(localStorage.getItem('previousExamResults') || '[]');
    
    // Only show comparison if we have previous results
    if (previousResults.length > 0) {
        // Create comparison container
        const comparisonContainer = document.createElement('div');
        comparisonContainer.className = 'comparison-container mt-4 mb-4 p-3 border rounded';
        comparisonContainer.innerHTML = `
            <h4>Compare with Previous Results</h4>
            <div class="row">
                <div class="col-md-6">
                    <div class="form-group">
                        <label for="previousExamSelect">Select Previous Exam:</label>
                        <select class="form-control" id="previousExamSelect">
                            <option value="">Select an exam to compare...</option>
                        </select>
                    </div>
                </div>
                <div class="col-md-6">
                    <div class="form-group">
                        <label for="comparisonType">Comparison Type:</label>
                        <select class="form-control" id="comparisonType">
                            <option value="overall">Overall Performance</option>
                            <option value="subject">Subject-wise</option>
                            <option value="difficulty">Difficulty Level</option>
                        </select>
                    </div>
                </div>
            </div>
            <div class="comparison-results mt-3">
                <p class="text-muted">Select a previous exam to view comparison</p>
            </div>
        `;
        
        // Add previous exams to dropdown
        const previousExamSelect = comparisonContainer.querySelector('#previousExamSelect');
        previousResults.forEach((result, index) => {
            const option = document.createElement('option');
            option.value = index;
            option.textContent = result.examName || `Exam from ${new Date(result.date).toLocaleDateString()}`;
            previousExamSelect.appendChild(option);
        });
        
        // Add event listener for comparison
        previousExamSelect.addEventListener('change', function() {
            const selectedIndex = this.value;
            if (selectedIndex !== '') {
                const comparisonType = document.getElementById('comparisonType').value;
                showComparison(parseInt(selectedIndex), comparisonType);
            }
        });
        
        document.getElementById('comparisonType').addEventListener('change', function() {
            const selectedIndex = document.getElementById('previousExamSelect').value;
            if (selectedIndex !== '') {
                showComparison(parseInt(selectedIndex), this.value);
            }
        });
        
        // Insert comparison container after the analytics
        const analyticsContainer = resultsContainer.querySelector('.analytics-container');
        if (analyticsContainer) {
            resultsContainer.insertBefore(comparisonContainer, analyticsContainer.nextSibling);
        } else {
            const questionsList = resultsContainer.querySelector('.questions-list') || resultsContainer.lastChild;
            resultsContainer.insertBefore(comparisonContainer, questionsList.nextSibling);
        }
        
        // Save current result for future comparisons
        saveCurrentResultForComparison();
    }
}

/**
 * Save the current result for future comparisons
 */
function saveCurrentResultForComparison() {
    // Get current exam data
    const questions = document.querySelectorAll('.question-item');
    
    let correctCount = 0;
    let incorrectCount = 0;
    let skippedCount = 0;
    let totalScore = 0;
    
    const subjectData = {};
    const difficultyData = {
        easy: { correct: 0, incorrect: 0, skipped: 0, total: 0 },
        medium: { correct: 0, incorrect: 0, skipped: 0, total: 0 },
        hard: { correct: 0, incorrect: 0, skipped: 0, total: 0 }
    };
    
    // Process each question
    questions.forEach(question => {
        const isCorrect = question.classList.contains('correct-answer');
        const isIncorrect = question.classList.contains('incorrect-answer');
        const isSkipped = question.classList.contains('skipped-question');
        const subject = question.getAttribute('data-subject') || 'Unknown';
        const difficulty = question.getAttribute('data-difficulty') || 'medium';
        const marks = parseInt(question.getAttribute('data-marks') || '1');
        
        // Update counts
        if (isCorrect) {
            correctCount++;
            totalScore += marks;
        } else if (isIncorrect) {
            incorrectCount++;
        } else if (isSkipped) {
            skippedCount++;
        }
        
        // Update subject data
        if (!subjectData[subject]) {
            subjectData[subject] = { correct: 0, incorrect: 0, skipped: 0, total: 0 };
        }
        
        if (isCorrect) {
            subjectData[subject].correct++;
            difficultyData[difficulty].correct++;
        } else if (isIncorrect) {
            subjectData[subject].incorrect++;
            difficultyData[difficulty].incorrect++;
        } else if (isSkipped) {
            subjectData[subject].skipped++;
            difficultyData[difficulty].skipped++;
        }
        
        subjectData[subject].total++;
        difficultyData[difficulty].total++;
    });
    
    // Create result object
    const examName = document.querySelector('h1')?.textContent || 'Exam Results';
    const currentResult = {
        examName: examName,
        date: new Date().toISOString(),
        correctCount,
        incorrectCount,
        skippedCount,
        totalScore,
        totalQuestions: correctCount + incorrectCount + skippedCount,
        subjectData,
        difficultyData
    };
    
    // Get existing results
    const previousResults = JSON.parse(localStorage.getItem('previousExamResults') || '[]');
    
    // Add current result (limit to 10 most recent)
    previousResults.unshift(currentResult);
    if (previousResults.length > 10) {
        previousResults.pop();
    }
    
    // Save back to localStorage
    localStorage.setItem('previousExamResults', JSON.stringify(previousResults));
}

/**
 * Show comparison between current and selected previous result
 */
function showComparison(previousIndex, comparisonType) {
    const previousResults = JSON.parse(localStorage.getItem('previousExamResults') || '[]');
    if (!previousResults[previousIndex]) return;
    
    const previousResult = previousResults[previousIndex];
    const comparisonResults = document.querySelector('.comparison-results');
    
    // Get current exam statistics
    let currentCorrectCount = parseInt(document.getElementById('correctCount').textContent);
    let currentIncorrectCount = parseInt(document.getElementById('incorrectCount').textContent);
    let currentSkippedCount = parseInt(document.getElementById('skippedCount').textContent);
    let currentTotalScore = parseInt(document.getElementById('totalScore').textContent);
    let currentTotalQuestions = currentCorrectCount + currentIncorrectCount + currentSkippedCount;
    
    let comparisonHTML = '';
    
    switch (comparisonType) {
        case 'overall':
            // Calculate percentages for meaningful comparison
            const currentCorrectPercent = (currentCorrectCount / currentTotalQuestions * 100).toFixed(1);
            const previousCorrectPercent = (previousResult.correctCount / previousResult.totalQuestions * 100).toFixed(1);
            
            const currentScorePercent = (currentTotalScore / (currentTotalQuestions * 1) * 100).toFixed(1); // Assuming 1 mark per question
            const previousScorePercent = (previousResult.totalScore / (previousResult.totalQuestions * 1) * 100).toFixed(1);
            
            // Determine if current performance is better
            const isCurrentBetter = parseFloat(currentCorrectPercent) > parseFloat(previousCorrectPercent);
            
            comparisonHTML = `
                <h5>Overall Comparison</h5>
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Metric</th>
                                <th>Current Exam</th>
                                <th>Previous Exam</th>
                                <th>Difference</th>
                            </tr>
                        </thead>
                        <tbody>
                            <tr>
                                <td>Correct Answers</td>
                                <td>${currentCorrectCount} (${currentCorrectPercent}%)</td>
                                <td>${previousResult.correctCount} (${previousCorrectPercent}%)</td>
                                <td class="${isCurrentBetter ? 'text-success' : 'text-danger'}">
                                    ${(parseFloat(currentCorrectPercent) - parseFloat(previousCorrectPercent)).toFixed(1)}%
                                    ${isCurrentBetter ? '↑' : '↓'}
                                </td>
                            </tr>
                            <tr>
                                <td>Incorrect Answers</td>
                                <td>${currentIncorrectCount}</td>
                                <td>${previousResult.incorrectCount}</td>
                                <td></td>
                            </tr>
                            <tr>
                                <td>Skipped Questions</td>
                                <td>${currentSkippedCount}</td>
                                <td>${previousResult.skippedCount}</td>
                                <td></td>
                            </tr>
                            <tr>
                                <td>Total Score</td>
                                <td>${currentTotalScore} (${currentScorePercent}%)</td>
                                <td>${previousResult.totalScore} (${previousScorePercent}%)</td>
                                <td class="${parseFloat(currentScorePercent) > parseFloat(previousScorePercent) ? 'text-success' : 'text-danger'}">
                                    ${(parseFloat(currentScorePercent) - parseFloat(previousScorePercent)).toFixed(1)}%
                                    ${parseFloat(currentScorePercent) > parseFloat(previousScorePercent) ? '↑' : '↓'}
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>
                <div class="alert ${isCurrentBetter ? 'alert-success' : 'alert-warning'} mt-3">
                    <strong>${isCurrentBetter ? 'Improvement!' : 'Performance decreased'}</strong>
                    Your performance has ${isCurrentBetter ? 'improved' : 'decreased'} by 
                    ${Math.abs((parseFloat(currentCorrectPercent) - parseFloat(previousCorrectPercent)).toFixed(1))}% 
                    compared to the previous exam.
                </div>
            `;
            break;
            
        case 'subject':
            comparisonHTML = `
                <h5>Subject-wise Comparison</h5>
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Subject</th>
                                <th>Current Correct %</th>
                                <th>Previous Correct %</th>
                                <th>Difference</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            
            // Get current subject data
            const currentSubjectData = {};
            document.querySelectorAll('.question-item').forEach(question => {
                const subject = question.getAttribute('data-subject') || 'Unknown';
                const isCorrect = question.classList.contains('correct-answer');
                
                if (!currentSubjectData[subject]) {
                    currentSubjectData[subject] = { correct: 0, total: 0 };
                }
                
                if (isCorrect) {
                    currentSubjectData[subject].correct++;
                }
                currentSubjectData[subject].total++;
            });
            
            // Combine all subjects from both exams
            const allSubjects = new Set([
                ...Object.keys(currentSubjectData),
                ...Object.keys(previousResult.subjectData || {})
            ]);
            
            allSubjects.forEach(subject => {
                const currentData = currentSubjectData[subject] || { correct: 0, total: 0 };
                const previousData = (previousResult.subjectData || {})[subject] || { correct: 0, total: 0 };
                
                const currentPercent = currentData.total > 0 ? (currentData.correct / currentData.total * 100).toFixed(1) : 'N/A';
                const previousPercent = previousData.total > 0 ? (previousData.correct / previousData.total * 100).toFixed(1) : 'N/A';
                
                let difference = '';
                let differenceClass = '';
                
                if (currentPercent !== 'N/A' && previousPercent !== 'N/A') {
                    const diff = (parseFloat(currentPercent) - parseFloat(previousPercent)).toFixed(1);
                    difference = `${diff}% ${diff > 0 ? '↑' : diff < 0 ? '↓' : ''}`;
                    differenceClass = diff > 0 ? 'text-success' : diff < 0 ? 'text-danger' : '';
                } else {
                    difference = 'N/A';
                }
                
                comparisonHTML += `
                    <tr>
                        <td>${subject}</td>
                        <td>${currentPercent}%</td>
                        <td>${previousPercent}%</td>
                        <td class="${differenceClass}">${difference}</td>
                    </tr>
                `;
            });
            
            comparisonHTML += `
                        </tbody>
                    </table>
                </div>
            `;
            break;
            
        case 'difficulty':
            comparisonHTML = `
                <h5>Difficulty Level Comparison</h5>
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>Difficulty</th>
                                <th>Current Correct %</th>
                                <th>Previous Correct %</th>
                                <th>Difference</th>
                            </tr>
                        </thead>
                        <tbody>
            `;
            
            // Get current difficulty data
            const currentDifficultyData = {
                easy: { correct: 0, total: 0 },
                medium: { correct: 0, total: 0 },
                hard: { correct: 0, total: 0 }
            };
            
            document.querySelectorAll('.question-item').forEach(question => {
                const difficulty = question.getAttribute('data-difficulty') || 'medium';
                const isCorrect = question.classList.contains('correct-answer');
                
                if (isCorrect) {
                    currentDifficultyData[difficulty].correct++;
                }
                currentDifficultyData[difficulty].total++;
            });
            
            // Compare with previous difficulty data
            ['easy', 'medium', 'hard'].forEach(difficulty => {
                const currentData = currentDifficultyData[difficulty];
                const previousData = (previousResult.difficultyData || {})[difficulty] || { correct: 0, total: 0 };
                
                const currentPercent = currentData.total > 0 ? (currentData.correct / currentData.total * 100).toFixed(1) : 'N/A';
                const previousPercent = previousData.total > 0 ? (previousData.correct / previousData.total * 100).toFixed(1) : 'N/A';
                
                let difference = '';
                let differenceClass = '';
                
                if (currentPercent !== 'N/A' && previousPercent !== 'N/A') {
                    const diff = (parseFloat(currentPercent) - parseFloat(previousPercent)).toFixed(1);
                    difference = `${diff}% ${diff > 0 ? '↑' : diff < 0 ? '↓' : ''}`;
                    differenceClass = diff > 0 ? 'text-success' : diff < 0 ? 'text-danger' : '';
                } else {
                    difference = 'N/A';
                }
                
                // Capitalize the difficulty level
                const difficultyDisplay = difficulty.charAt(0).toUpperCase() + difficulty.slice(1);
                
                comparisonHTML += `
                    <tr>
                        <td>${difficultyDisplay}</td>
                        <td>${currentPercent}%</td>
                        <td>${previousPercent}%</td>
                        <td class="${differenceClass}">${difference}</td>
                    </tr>
                `;
            });
            
            comparisonHTML += `
                        </tbody>
                    </table>
                </div>
            `;
            break;
    }
    
    comparisonResults.innerHTML = comparisonHTML;
}