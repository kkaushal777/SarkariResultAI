/**
 * Sarkari Features - Additional JavaScript functionality for Sarkari Naukari Result Checker
 * This file adds modern features while maintaining the government website aesthetic
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize all features
    initMarquee();
    initShareButtons();
    initNotifications();
    initLastUpdatedTime();
    initImportantLinks();
    initPrintFunctionality();
});

/**
 * Creates and initializes a marquee with important announcements
 * Common in government websites
 */
function initMarquee() {
    // Check if we should show the marquee (don't show on results page)
    if (document.querySelector('.results-page')) {
        return;
    }

    const announcements = [
        "UPSC EPFO Social Security Assistant Recruitment 2025 - Apply Now",
        "SSC CGL Tier II Admit Card 2025 - Download Now",
        "Railway BLW Apprentice Online Form 2025 - Last Date: 15 Oct",
        "IBPS PO Mains Result 2025 - Check Now",
        "New exam adapters added for SSC CGL and SSC CHSL exams"
    ];

    const marqueeContainer = document.createElement('div');
    marqueeContainer.className = 'govt-marquee';
    marqueeContainer.style.backgroundColor = '#f8f9fa';
    marqueeContainer.style.padding = '8px 0';
    marqueeContainer.style.overflow = 'hidden';
    marqueeContainer.style.position = 'relative';
    marqueeContainer.style.borderBottom = '1px solid #dee2e6';
    marqueeContainer.style.marginBottom = '1rem';
    
    const marqueeLabel = document.createElement('span');
    // marqueeLabel.textContent = 'LATEST UPDATES:';
    marqueeLabel.style.backgroundColor = '#004d99';
    marqueeLabel.style.color = 'white';
    marqueeLabel.style.padding = '4px 12px';
    marqueeLabel.style.marginRight = '15px';
    marqueeLabel.style.fontWeight = 'bold';
    marqueeLabel.style.fontSize = '0.9rem';
    marqueeLabel.style.position = 'absolute';
    marqueeLabel.style.left = '0';
    marqueeLabel.style.top = '0';
    marqueeLabel.style.bottom = '0';
    marqueeLabel.style.display = 'flex';
    marqueeLabel.style.alignItems = 'center';
    marqueeLabel.style.zIndex = '1';
    
    const marqueeContent = document.createElement('div');
    marqueeContent.className = 'marquee-content';
    marqueeContent.style.animation = 'marquee 30s linear infinite';
    marqueeContent.style.whiteSpace = 'nowrap';
    marqueeContent.style.paddingLeft = '150px'; // Space for the label
    
    // Create announcement items
    announcements.forEach((announcement, index) => {
        const announcementSpan = document.createElement('span');
        announcementSpan.innerHTML = `<i class="fas fa-bell" style="color: #ff6633; margin-right: 5px;"></i> ${announcement}`;
        announcementSpan.style.padding = '0 20px';
        marqueeContent.appendChild(announcementSpan);
        
        // Add separator except for last item
        if (index < announcements.length - 1) {
            const separator = document.createElement('span');
            separator.innerHTML = '<i class="fas fa-circle" style="font-size: 5px; vertical-align: middle; margin: 0 15px; color: #adb5bd;"></i>';
            marqueeContent.appendChild(separator);
        }
    });
    
    // Add style for marquee animation
    const styleSheet = document.createElement('style');
    styleSheet.textContent = `
        @keyframes marquee {
            0% { transform: translateX(0); }
            100% { transform: translateX(-100%); }
        }
    `;
    document.head.appendChild(styleSheet);
    
    // Assemble and add to page
    marqueeContainer.appendChild(marqueeLabel);
    marqueeContainer.appendChild(marqueeContent);
    
    // Insert after header
    const header = document.querySelector('header');
    if (header && header.nextSibling) {
        header.parentNode.insertBefore(marqueeContainer, header.nextSibling);
    }
}

/**
 * Adds social sharing functionality
 * Common on modern government sites
 */
function initShareButtons() {
    // Create share buttons container
    const shareContainer = document.createElement('div');
    shareContainer.className = 'share-buttons';
    shareContainer.style.position = 'fixed';
    shareContainer.style.left = '0';
    shareContainer.style.top = '50%';
    shareContainer.style.transform = 'translateY(-50%)';
    shareContainer.style.backgroundColor = 'white';
    shareContainer.style.boxShadow = '0 1px 4px rgba(0,0,0,0.2)';
    shareContainer.style.borderRadius = '0 4px 4px 0';
    shareContainer.style.padding = '5px';
    shareContainer.style.zIndex = '99';
    
    // Create share buttons
    const shareButtons = [
        { icon: 'fa-facebook-f', color: '#3b5998', title: 'Share on Facebook' },
        { icon: 'fa-twitter', color: '#1da1f2', title: 'Share on Twitter' },
        { icon: 'fa-linkedin-in', color: '#0077b5', title: 'Share on LinkedIn' },
        { icon: 'fa-whatsapp', color: '#25d366', title: 'Share on WhatsApp' },
        { icon: 'fa-telegram-plane', color: '#0088cc', title: 'Share on Telegram' }
    ];
    
    shareButtons.forEach(btn => {
        const button = document.createElement('a');
        button.href = '#';
        button.title = btn.title;
        button.className = 'share-btn';
        button.style.display = 'block';
        button.style.width = '36px';
        button.style.height = '36px';
        button.style.borderRadius = '50%';
        button.style.backgroundColor = btn.color;
        button.style.color = 'white';
        button.style.textAlign = 'center';
        button.style.lineHeight = '36px';
        button.style.margin = '8px 0';
        button.style.transition = 'all 0.3s ease';
        button.innerHTML = `<i class="fab ${btn.icon}"></i>`;
        
        button.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.2)';
        });
        
        button.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
        
        button.addEventListener('click', function(e) {
            e.preventDefault();
            const url = encodeURIComponent(window.location.href);
            const title = encodeURIComponent(document.title);
            
            let shareUrl;
            switch (btn.icon) {
                case 'fa-facebook-f':
                    shareUrl = `https://www.facebook.com/sharer/sharer.php?u=${url}`;
                    break;
                case 'fa-twitter':
                    shareUrl = `https://twitter.com/intent/tweet?url=${url}&text=${title}`;
                    break;
                case 'fa-linkedin-in':
                    shareUrl = `https://www.linkedin.com/sharing/share-offsite/?url=${url}`;
                    break;
                case 'fa-whatsapp':
                    shareUrl = `https://api.whatsapp.com/send?text=${title} ${url}`;
                    break;
                case 'fa-telegram-plane':
                    shareUrl = `https://t.me/share/url?url=${url}&text=${title}`;
                    break;
            }
            
            if (shareUrl) {
                window.open(shareUrl, '_blank', 'width=600,height=400');
            }
        });
        
        shareContainer.appendChild(button);
    });
    
    // Add print button
    const printButton = document.createElement('a');
    printButton.href = '#';
    printButton.title = 'Print this page';
    printButton.className = 'print-btn';
    printButton.style.display = 'block';
    printButton.style.width = '36px';
    printButton.style.height = '36px';
    printButton.style.borderRadius = '50%';
    printButton.style.backgroundColor = '#6c757d';
    printButton.style.color = 'white';
    printButton.style.textAlign = 'center';
    printButton.style.lineHeight = '36px';
    printButton.style.margin = '8px 0';
    printButton.style.transition = 'all 0.3s ease';
    printButton.innerHTML = '<i class="fas fa-print"></i>';
    
    printButton.addEventListener('mouseenter', function() {
        this.style.transform = 'scale(1.2)';
    });
    
    printButton.addEventListener('mouseleave', function() {
        this.style.transform = 'scale(1)';
    });
    
    printButton.addEventListener('click', function(e) {
        e.preventDefault();
        window.print();
    });
    
    shareContainer.appendChild(document.createElement('hr'));
    shareContainer.appendChild(printButton);
    
    document.body.appendChild(shareContainer);
}

/**
 * Adds push notification functionality
 * Common in modern government sites for important updates
 */
function initNotifications() {
    // Check if notification has been shown recently
    const lastNotification = localStorage.getItem('lastNotification');
    const currentTime = new Date().getTime();
    
    // Only show notification if it hasn't been shown in the last hour
    if (!lastNotification || currentTime - parseInt(lastNotification) > 60 * 60 * 1000) {
        // Create notification
        setTimeout(() => {
            const notification = document.createElement('div');
            notification.className = 'govt-notification';
            notification.style.position = 'fixed';
            notification.style.bottom = '20px';
            notification.style.right = '20px';
            notification.style.backgroundColor = 'white';
            notification.style.boxShadow = '0 4px 8px rgba(0,0,0,0.1)';
            notification.style.borderRadius = '4px';
            notification.style.padding = '15px';
            notification.style.maxWidth = '320px';
            notification.style.zIndex = '999';
            notification.style.borderLeft = '4px solid #004d99';
            notification.style.animation = 'slideIn 0.5s ease-out';
            
            // Add animation style
            const style = document.createElement('style');
            style.textContent = `
                @keyframes slideIn {
                    0% { transform: translateX(100%); opacity: 0; }
                    100% { transform: translateX(0); opacity: 1; }
                }
            `;
            document.head.appendChild(style);
            
            // Notification content
            notification.innerHTML = `
                <div style="display: flex; align-items: flex-start;">
                    <div style="background-color: #e6f0ff; border-radius: 50%; width: 40px; height: 40px; display: flex; align-items: center; justify-content: center; margin-right: 15px;">
                        <i class="fas fa-bell" style="color: #004d99;"></i>
                    </div>
                    <div>
                        <h4 style="margin: 0 0 5px; font-size: 1rem;">New Notification</h4>
                        <p style="margin: 0 0 10px; font-size: 0.9rem; color: #666;">UPSC EPFO Social Security Assistant Recruitment 2025 - Apply Now</p>
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <a href="#" style="color: #004d99; font-size: 0.8rem; font-weight: 500;">View Details</a>
                            <button class="close-notification" style="background: none; border: none; cursor: pointer; color: #aaa; font-size: 0.8rem;">Dismiss</button>
                        </div>
                    </div>
                </div>
            `;
            
            document.body.appendChild(notification);
            
            // Add close functionality
            notification.querySelector('.close-notification').addEventListener('click', function() {
                notification.style.display = 'none';
                localStorage.setItem('lastNotification', currentTime.toString());
            });
            
            // Auto-close after 10 seconds
            setTimeout(() => {
                notification.style.display = 'none';
                localStorage.setItem('lastNotification', currentTime.toString());
            }, 10000);
        }, 5000); // Show notification after 5 seconds on the page
    }
}

/**
 * Adds last updated time to the page
 * Common on government websites
 */
function initLastUpdatedTime() {
    // Feature disabled - Last updated time removed
    return;
}

/**
 * Adds important links section to the page
 * Common on government websites
 */
function initImportantLinks() {
    // Feature disabled - Important Links section removed
    return;
}

/**
 * Adds print functionality with custom styles
 * Common on government websites for form printing
 */
function initPrintFunctionality() {
    // Create print stylesheet
    const printStyle = document.createElement('style');
    printStyle.media = 'print';
    printStyle.textContent = `
        @media print {
            body {
                font-size: 12pt;
            }
            
            .share-buttons,
            .govt-notification,
            .govt-marquee,
            footer,
            .btn-primary,
            .btn-secondary,
            .btn-accent,
            .social-icons,
            nav {
                display: none !important;
            }
            
            header {
                text-align: center;
                border: none;
                box-shadow: none;
                margin-bottom: 20px;
            }
            
            .container {
                width: 100%;
                max-width: none;
                padding: 0;
                margin: 0;
            }
            
            .card {
                border: 1px solid #000;
                box-shadow: none;
                page-break-inside: avoid;
            }
            
            a {
                text-decoration: none;
                color: #000;
            }
            
            .page-header {
                background: none !important;
                color: #000 !important;
            }
            
            .page-header h1,
            .page-header p {
                color: #000 !important;
            }
            
            /* Add official stamp/watermark on print */
            @page {
                margin: 2cm;
            }
            
            @page :first {
                content: url('https://www.india.gov.in/sites/upload_files/npi/files/spotlight/emblem-dark.png');
                margin-top: 3cm;
            }
        }
    `;
    
    document.head.appendChild(printStyle);
}