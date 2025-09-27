// Keyboard navigation enhancements
document.addEventListener('DOMContentLoaded', () => {
    // Add skip link for keyboard users
    const skipLink = document.createElement('a');
    skipLink.href = '#activities-container';
    skipLink.className = 'skip-link sr-only sr-only-focusable';
    skipLink.textContent = 'Skip to main content';
    document.body.insertBefore(skipLink, document.body.firstChild);

    // Trap focus in modals if they exist
    const trapFocus = (element) => {
        const focusableElements = element.querySelectorAll(
            'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        );
        const firstFocusable = focusableElements[0];
        const lastFocusable = focusableElements[focusableElements.length - 1];

        element.addEventListener('keydown', (e) => {
            if (e.key !== 'Tab') return;

            if (e.shiftKey) {
                if (document.activeElement === firstFocusable) {
                    lastFocusable.focus();
                    e.preventDefault();
                }
            } else {
                if (document.activeElement === lastFocusable) {
                    firstFocusable.focus();
                    e.preventDefault();
                }
            }
        });
    };

    // Handle Esc key for closable elements
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            // Close any open modals, dropdowns, etc.
            const message = document.getElementById('message');
            if (!message.classList.contains('hidden')) {
                message.classList.add('hidden');
            }
        }
    });

    // Make delete buttons keyboard accessible
    document.querySelectorAll('.delete-btn').forEach(button => {
        button.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                button.click();
            }
        });
    });

    // Enhance form submission feedback
    const form = document.getElementById('signup-form');
    form.addEventListener('submit', () => {
        // Announce form submission to screen readers
        const status = document.createElement('div');
        status.setAttribute('role', 'status');
        status.className = 'sr-only';
        status.textContent = 'Submitting form...';
        form.appendChild(status);

        // Remove the announcement after submission
        setTimeout(() => status.remove(), 1000);
    });
});