document.addEventListener('DOMContentLoaded', function() {
    // Tab functionality for the form
    const tabHeaders = document.querySelectorAll('.tab-header');
    const tabs = document.querySelectorAll('.tab');
    
    if (tabHeaders.length > 0) {
        tabHeaders.forEach(header => {
            header.addEventListener('click', function() {
                const tabId = this.getAttribute('data-tab');
                
                // Remove active class from all headers and tabs
                tabHeaders.forEach(h => h.classList.remove('active'));
                tabs.forEach(t => t.classList.remove('active'));
                
                // Add active class to current header and tab
                this.classList.add('active');
                document.getElementById(tabId).classList.add('active');
                
                // If URL tab is active, make the URL field required and HTML not required
                // If HTML tab is active, make HTML field required and URL not required
                const urlInput = document.getElementById('url');
                const htmlInput = document.getElementById('htmlContent');
                
                if (tabId === 'url-tab') {
                    urlInput.setAttribute('required', '');
                    htmlInput.removeAttribute('required');
                } else {
                    htmlInput.setAttribute('required', '');
                    urlInput.removeAttribute('required');
                }
            });
        });
    }
    
    // Add a loading overlay when submitting the form
    const extractForm = document.querySelector('form[action="/extract"]');
    if (extractForm) {
        extractForm.addEventListener('submit', function() {
            // Create and show a loading overlay
            const loadingDiv = document.createElement('div');
            loadingDiv.className = 'loading-overlay';
            
            // Create more government-styled loading spinner
            loadingDiv.innerHTML = `
                <img src="https://www.india.gov.in/sites/upload_files/npi/files/emblem-dark.png" 
                     alt="Government Emblem" class="emblem" 
                     onerror="this.style.display='none'">
                <div class="loading-spinner"></div>
                <p>Processing your exam result...</p>
                <p style="font-size: 0.9rem; margin-top: 10px;">Please do not close this window</p>
                <div style="margin-top: 20px; padding: 10px 20px; background-color: rgba(255,255,255,0.1); border-radius: 4px; font-size: 0.8rem;">
                    <span id="loadingMessage">Initializing exam analysis...</span>
                </div>
            `;
            
            document.body.appendChild(loadingDiv);
            
            // Simulate loading messages that change over time (common in govt sites)
            const loadingMessages = [
                "Initializing exam analysis...",
                "Loading question data...",
                "Processing your answers...",
                "Analyzing correct responses...",
                "Calculating final score...",
                "Preparing results display...",
                "Almost complete..."
            ];
            
            let messageIndex = 0;
            const messageElement = document.getElementById('loadingMessage');
            
            // Change message every 2 seconds
            const messageInterval = setInterval(() => {
                messageIndex = (messageIndex + 1) % loadingMessages.length;
                if (messageElement) {
                    messageElement.textContent = loadingMessages[messageIndex];
                }
            }, 2000);
            
            // Form will be submitted normally to the server
            // Timeout just to ensure interval is cleared if page changes
            setTimeout(() => {
                clearInterval(messageInterval);
            }, 30000);
        });
    }
    
    // Form validation and submission for contact form
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', function(e) {
            e.preventDefault();
            
            // Show government style processing message
            const submitBtn = this.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            submitBtn.disabled = true;
            submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
            
            // Simulate CAPTCHA verification and form submission with delay
            setTimeout(() => {
                // Create government-style success notification
                const notificationDiv = document.createElement('div');
                notificationDiv.style.position = 'fixed';
                notificationDiv.style.top = '20px';
                notificationDiv.style.left = '50%';
                notificationDiv.style.transform = 'translateX(-50%)';
                notificationDiv.style.backgroundColor = '#dff0d8';
                notificationDiv.style.border = '1px solid #d6e9c6';
                notificationDiv.style.color = '#3c763d';
                notificationDiv.style.padding = '15px';
                notificationDiv.style.borderRadius = '4px';
                notificationDiv.style.boxShadow = '0 2px 5px rgba(0,0,0,0.2)';
                notificationDiv.style.zIndex = '9999';
                notificationDiv.style.textAlign = 'center';
                notificationDiv.style.minWidth = '300px';
                
                // Government-style success message with reference number
                const refNumber = 'GRV' + new Date().getTime().toString().slice(-8);
                notificationDiv.innerHTML = `
                    <div style="display: flex; align-items: center;">
                        <i class="fas fa-check-circle" style="font-size: 24px; margin-right: 10px;"></i>
                        <div>
                            <div style="font-weight: bold;">Success! Your message has been submitted.</div>
                            <div style="margin-top: 5px;">Reference Number: ${refNumber}</div>
                            <div style="font-size: 12px; margin-top: 8px;">Please note this reference number for future correspondence</div>
                        </div>
                    </div>
                `;
                
                document.body.appendChild(notificationDiv);
                
                // Reset form and button
                contactForm.reset();
                submitBtn.disabled = false;
                submitBtn.innerHTML = originalText;
                
                // Remove notification after 6 seconds
                setTimeout(() => {
                    notificationDiv.style.opacity = '0';
                    notificationDiv.style.transition = 'opacity 0.5s ease';
                    setTimeout(() => document.body.removeChild(notificationDiv), 500);
                }, 6000);
            }, 2000);
        });
    }
    
    // Visitor counter - common in government websites
    const visitorCounter = document.createElement('div');
    visitorCounter.className = 'visitor-counter';
    visitorCounter.style.position = 'fixed';
    visitorCounter.style.bottom = '20px';
    visitorCounter.style.right = '20px';
    visitorCounter.style.backgroundColor = 'rgba(255, 255, 255, 0.9)';
    visitorCounter.style.border = '1px solid #ddd';
    visitorCounter.style.borderRadius = '4px';
    visitorCounter.style.padding = '8px 12px';
    visitorCounter.style.fontSize = '12px';
    visitorCounter.style.boxShadow = '0 1px 3px rgba(0,0,0,0.1)';
    visitorCounter.style.zIndex = '999';
    
    // Get visitor count from localStorage or start at a random high number
    const startCount = localStorage.getItem('visitorCount') || (Math.floor(Math.random() * 50000) + 100000);
    const todayCount = localStorage.getItem('todayCount') || (Math.floor(Math.random() * 500) + 1000);
    
    visitorCounter.innerHTML = `
        <div style="display: flex; align-items: center;">
            <img src="https://www.india.gov.in/sites/upload_files/npi/files/spotlight/emblem-dark.png" 
                 alt="" style="height: 20px; margin-right: 8px;">
            <div>
                <div><strong>Visitors:</strong> <span id="totalVisitors">${startCount}</span></div>
                <div><strong>Today:</strong> <span id="todayVisitors">${todayCount}</span></div>
            </div>
        </div>
    `;
    
    document.body.appendChild(visitorCounter);
    
    // Increment counters randomly
    setInterval(() => {
        const totalElement = document.getElementById('totalVisitors');
        const todayElement = document.getElementById('todayVisitors');
        
        if (totalElement && todayElement) {
            const totalCount = parseInt(totalElement.textContent) + 1;
            const todayCount = parseInt(todayElement.textContent) + 1;
            
            totalElement.textContent = totalCount;
            todayElement.textContent = todayCount;
            
            localStorage.setItem('visitorCount', totalCount);
            localStorage.setItem('todayCount', todayCount);
        }
    }, 30000); // Update every 30 seconds
    
    // Accordion functionality for FAQs
    const accordionItems = document.querySelectorAll('.accordion-item');
    if (accordionItems.length > 0) {
        accordionItems.forEach(item => {
            const header = item.querySelector('.accordion-header');
            
            header.addEventListener('click', function() {
                // Toggle the active class
                const isActive = item.classList.contains('active');
                
                // Close all accordions first
                accordionItems.forEach(i => i.classList.remove('active'));
                
                // If the clicked one wasn't active, make it active
                if (!isActive) {
                    item.classList.add('active');
                }
            });
        });
    }
    
    // Search and filter functionality for results
    const questionSearch = document.getElementById('questionSearch');
    const filterBtns = document.querySelectorAll('.filter-btn');
    const resultRows = document.querySelectorAll('.result-row');
    
    if (questionSearch) {
        questionSearch.addEventListener('input', filterResults);
    }
    
    if (filterBtns.length > 0) {
        filterBtns.forEach(btn => {
            btn.addEventListener('click', function() {
                // Remove active class from all buttons
                filterBtns.forEach(b => b.classList.remove('active'));
                
                // Add active class to clicked button
                this.classList.add('active');
                
                // Filter results
                filterResults();
            });
        });
    }
    
    function filterResults() {
        const searchTerm = questionSearch ? questionSearch.value.toLowerCase() : '';
        const activeFilter = document.querySelector('.filter-btn.active');
        const statusFilter = activeFilter ? activeFilter.getAttribute('data-filter') : 'all';
        
        resultRows.forEach(row => {
            const questionText = row.querySelector('.question-text').textContent.toLowerCase();
            const rowStatus = row.getAttribute('data-status');
            
            const matchesSearch = searchTerm === '' || questionText.includes(searchTerm);
            const matchesFilter = statusFilter === 'all' || rowStatus === statusFilter;
            
            if (matchesSearch && matchesFilter) {
                row.style.display = '';
            } else {
                row.style.display = 'none';
            }
        });
    }
    
    // Chart for results visualization
    const resultsChart = document.getElementById('resultsChart');
    if (resultsChart) {
        // Extract data from the page
        const summaryCards = document.querySelectorAll('.summary-card');
        let correctCount = 0;
        let incorrectCount = 0;
        let notAnsweredCount = 0;
        let totalScore = 0;
        
        summaryCards.forEach(card => {
            const value = parseFloat(card.querySelector('.summary-value').textContent);
            
            if (card.classList.contains('correct')) {
                correctCount = value;
            } else if (card.classList.contains('incorrect')) {
                incorrectCount = value;
            } else if (card.classList.contains('not-answered')) {
                notAnsweredCount = value;
            } else if (card.classList.contains('total-score')) {
                totalScore = value;
            }
        });
        
        // Calculate points for tooltip
        const correctPoints = correctCount * 1; // +1 per correct answer
        const incorrectPoints = incorrectCount * (-1/3); // -1/3 per incorrect answer
        // not answered is 0
        
        // Create the chart
        new Chart(resultsChart, {
            type: 'doughnut',
            data: {
                labels: ['Correct', 'Incorrect', 'Not Answered'],
                datasets: [{
                    data: [correctCount, incorrectCount, notAnsweredCount],
                    backgroundColor: [
                        '#34a853', // Green for correct
                        '#ea4335', // Red for incorrect
                        '#fbbc05'  // Yellow for not answered
                    ],
                    borderWidth: 1
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'bottom'
                    },
                    title: {
                        display: true,
                        text: `Exam Performance Summary (Total Score: ${totalScore.toFixed(2)})`,
                        font: {
                            size: 18
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: function(context) {
                                const label = context.label || '';
                                const value = context.raw || 0;
                                const total = context.chart.getDatasetMeta(0).total;
                                const percentage = Math.round((value / total) * 100);
                                
                                let points = 0;
                                if (label === 'Correct') {
                                    points = value * 1; // +1 per correct
                                } else if (label === 'Incorrect') {
                                    points = (value * (-1/3)).toFixed(2); // -1/3 per incorrect
                                }
                                // not answered is 0
                                
                                return `${label}: ${value} (${percentage}%) - Points: ${points}`;
                            }
                        }
                    }
                }
            }
        });
    }
    
    // No need to handle copyright year as it's now managed by Flask's context processor
    
    // Add a little animation when hovering over the download button
    const downloadBtn = document.querySelector('.btn-large');
    if (downloadBtn) {
        downloadBtn.addEventListener('mouseenter', function() {
            this.style.animation = 'none';
        });
        downloadBtn.addEventListener('mouseleave', function() {
            this.style.animation = 'gentle-bounce 2s infinite';
        });
    }
});