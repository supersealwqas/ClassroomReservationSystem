function route() {
    if (!isLoggedIn()) {
        renderLoginPage();
        return;
    }

    const user = getCurrentUser();
    switch (user.role) {
        case 'student':
            renderStudentDashboard();
            break;
        case 'teacher':
            renderTeacherDashboard();
            break;
        case 'admin':
            renderAdminDashboard();
            break;
        default:
            showToast('未知角色: ' + user.role, 'error');
            logout();
    }
}

// Initialize
document.addEventListener('DOMContentLoaded', route);
