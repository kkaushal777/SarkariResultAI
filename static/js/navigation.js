/**
 * Navigation.js - Handles responsive navigation and accessibility
 * Part of Phase 2: Navigation & Layout Overhaul
 */

(function() {
    'use strict';

    // Hamburger menu toggle
    const navToggle = document.querySelector('.nav-toggle');
    const mainNav = document.getElementById('main-nav');
    
    if (navToggle && mainNav) {
        navToggle.addEventListener('click', function() {
            const expanded = this.getAttribute('aria-expanded') === 'true';
            this.setAttribute('aria-expanded', !expanded);
            mainNav.classList.toggle('open');
            document.body.classList.toggle('nav-open');
        });

        // Close button functionality (using ::before pseudo-element click)
        mainNav.addEventListener('click', function(event) {
            const rect = this.getBoundingClientRect();
            const closeButtonArea = {
                left: rect.right - 48,
                right: rect.right,
                top: rect.top,
                bottom: rect.top + 48
            };
            
            if (event.clientX >= closeButtonArea.left && 
                event.clientX <= closeButtonArea.right &&
                event.clientY >= closeButtonArea.top && 
                event.clientY <= closeButtonArea.bottom) {
                navToggle.setAttribute('aria-expanded', 'false');
                mainNav.classList.remove('open');
                document.body.classList.remove('nav-open');
            }
        });

        // Close nav when clicking outside
        document.addEventListener('click', function(event) {
            if (!mainNav.contains(event.target) && !navToggle.contains(event.target)) {
                navToggle.setAttribute('aria-expanded', 'false');
                mainNav.classList.remove('open');
                document.body.classList.remove('nav-open');
            }
        });

        // Close nav on Escape key
        document.addEventListener('keydown', function(event) {
            if (event.key === 'Escape' && mainNav.classList.contains('open')) {
                navToggle.setAttribute('aria-expanded', 'false');
                mainNav.classList.remove('open');
                document.body.classList.remove('nav-open');
                navToggle.focus();
            }
        });
    }

    // Handle "More" dropdown menu for mobile
    const moreDropdown = document.querySelector('.more-dropdown');
    if (moreDropdown) {
        const moreToggle = moreDropdown.querySelector('.more-toggle');
        if (moreToggle) {
            moreToggle.addEventListener('click', function(e) {
                e.preventDefault();
                // Only toggle on mobile
                if (window.innerWidth <= 768) {
                    moreDropdown.classList.toggle('open');
                }
            });
        }
    }

    // Tab navigation with keyboard support
    const tabList = document.querySelector('[role="tablist"]');
    
    if (tabList) {
        const tabs = tabList.querySelectorAll('[role="tab"]');
        const panels = document.querySelectorAll('[role="tabpanel"]');
        
        // Convert tab headers to buttons if they're still divs
        tabs.forEach((tab, index) => {
            tab.addEventListener('click', function(e) {
                e.preventDefault();
                switchTab(index);
            });

            // Keyboard navigation
            tab.addEventListener('keydown', function(e) {
                let newIndex = index;
                
                if (e.key === 'ArrowRight') {
                    newIndex = (index + 1) % tabs.length;
                    e.preventDefault();
                } else if (e.key === 'ArrowLeft') {
                    newIndex = (index - 1 + tabs.length) % tabs.length;
                    e.preventDefault();
                } else if (e.key === 'Home') {
                    newIndex = 0;
                    e.preventDefault();
                } else if (e.key === 'End') {
                    newIndex = tabs.length - 1;
                    e.preventDefault();
                }
                
                if (newIndex !== index) {
                    switchTab(newIndex);
                    tabs[newIndex].focus();
                }
            });
        });

        function switchTab(newIndex) {
            tabs.forEach((tab, i) => {
                if (i === newIndex) {
                    tab.classList.add('active');
                    tab.setAttribute('aria-selected', 'true');
                    tab.setAttribute('tabindex', '0');
                } else {
                    tab.classList.remove('active');
                    tab.setAttribute('aria-selected', 'false');
                    tab.setAttribute('tabindex', '-1');
                }
            });

            panels.forEach((panel, i) => {
                if (i === newIndex) {
                    panel.classList.add('active');
                } else {
                    panel.classList.remove('active');
                }
            });
        }
    }

    // Announcements for status messages
    window.announceStatus = function(message, priority = 'polite') {
        const statusDiv = document.getElementById('status-messages');
        if (statusDiv) {
            statusDiv.setAttribute('aria-live', priority);
            statusDiv.textContent = message;
            
            // Clear after 5 seconds
            setTimeout(() => {
                statusDiv.textContent = '';
            }, 5000);
        }
    };

    // Skip link smooth scroll
    const skipLink = document.querySelector('.skip-link');
    if (skipLink) {
        skipLink.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.setAttribute('tabindex', '-1');
                target.focus();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    }

    // Mobile action bar visibility on scroll
    let lastScrollTop = 0;
    const actionBar = document.querySelector('.mobile-action-bar');
    
    if (actionBar) {
        window.addEventListener('scroll', function() {
            const scrollTop = window.pageYOffset || document.documentElement.scrollTop;
            
            if (scrollTop > lastScrollTop && scrollTop > 200) {
                // Scrolling down & past hero
                actionBar.classList.add('visible');
            } else if (scrollTop < 100) {
                // Near top
                actionBar.classList.remove('visible');
            }
            
            lastScrollTop = scrollTop;
        }, { passive: true });
    }

})();
