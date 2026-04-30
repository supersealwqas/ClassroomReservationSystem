import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QFont
from PyQt5.QtCore import Qt

from .api_client import ApiClient
from .styles import STYLESHEET
from .windows.login_window import LoginWindow
from .windows.student_window import StudentWindow
from .windows.teacher_window import TeacherWindow
from .windows.admin_window import AdminWindow


def main():
    # Enable high DPI scaling (must be set before QApplication is created)
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("机房预约系统")

    # Set default font
    font = QFont("Microsoft YaHei", 10)
    font.setStyleStrategy(QFont.PreferAntialias)
    app.setFont(font)

    # Apply global stylesheet
    app.setStyleSheet(STYLESHEET)

    api = ApiClient()

    while True:
        login = LoginWindow(api)
        if login.exec_() != LoginWindow.Accepted:
            break

        role = api.role
        if role == "student":
            window = StudentWindow(api)
        elif role == "teacher":
            window = TeacherWindow(api)
        elif role == "admin":
            window = AdminWindow(api)
        else:
            from .widgets.message_box import show_error
            show_error(None, f"未知角色: {role}")
            break

        window.showMaximized()
        app.exec_()

        # After window closes, reset token and show login again
        api.token = None


if __name__ == "__main__":
    main()
