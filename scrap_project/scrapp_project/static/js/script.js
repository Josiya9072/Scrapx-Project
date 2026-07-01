document.addEventListener('DOMContentLoaded', function () {
    // Sidebar Toggle Logic
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebarToggleInside = document.getElementById('sidebarToggleInside');
    const sidebar = document.querySelector('.sidebar-scrapp');

    if (sidebar) {
        // Load saved state
        const isCollapsed = localStorage.getItem('sidebarCollapsed') === 'true';
        if (isCollapsed) {
            sidebar.classList.add('collapsed');
            if (sidebarToggleInside) sidebarToggleInside.querySelector('i').classList.replace('bi-chevron-left', 'bi-chevron-right');
        }

        const handleToggle = () => {
            sidebar.classList.toggle('collapsed');
            const isNowCollapsed = sidebar.classList.contains('collapsed');
            localStorage.setItem('sidebarCollapsed', isNowCollapsed);

            if (sidebarToggleInside) {
                const icon = sidebarToggleInside.querySelector('i');
                if (isNowCollapsed) {
                    icon.classList.replace('bi-chevron-left', 'bi-chevron-right');
                } else {
                    icon.classList.replace('bi-chevron-right', 'bi-chevron-left');
                }
            }

            // On mobile, also toggle 'show' to handle visibility
            if (window.innerWidth < 992) {
                sidebar.classList.toggle('show');
            }
        };

        if (sidebarToggle) sidebarToggle.addEventListener('click', handleToggle);
        if (sidebarToggleInside) sidebarToggleInside.addEventListener('click', handleToggle);
    }

    // Add animation to cards on load
    const revealElements = document.querySelectorAll('.card, .action-card, .stat-card, .reveal-on-scroll');
    revealElements.forEach((el, index) => {
        setTimeout(() => {
            el.classList.add('animate-up');
        }, index * 100);
    });

    // Auto-dismiss alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
});
