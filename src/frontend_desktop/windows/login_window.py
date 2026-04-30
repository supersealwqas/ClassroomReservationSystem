from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox, QComboBox, QFrame
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from ..api_client import ApiClient
from ..workers import ApiWorker


class LoginWindow(QDialog):
    def __init__(self, api: ApiClient, parent=None):
        super().__init__(parent)
        self.api = api
        self._workers = []
        self.setWindowTitle("机房预约系统 - 登录")
        self.setFixedSize(400, 420)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(0)
        layout.setContentsMargins(40, 36, 40, 36)

        # Icon / logo area
        icon_label = QLabel("⌂")
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("font-size: 36px; color: #2563eb; margin-bottom: 4px;")
        layout.addWidget(icon_label)

        title = QLabel("机房预约系统")
        title.setAlignment(Qt.AlignCenter)
        title.setProperty("cssClass", "title")
        title.setStyleSheet("font-size: 22px; font-weight: 700; color: #111827; margin-bottom: 4px;")
        layout.addWidget(title)

        subtitle = QLabel("Classroom Reservation System")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setProperty("cssClass", "muted")
        subtitle.setStyleSheet("font-size: 11px; color: #9ca3af; margin-bottom: 24px;")
        layout.addWidget(subtitle)

        # Form fields
        role_label = QLabel("登录身份")
        role_label.setStyleSheet("font-size: 12px; font-weight: 600; color: #374151; margin-bottom: 4px;")
        layout.addWidget(role_label)
        self.role_combo = QComboBox()
        self.role_combo.addItem("学生", "student")
        self.role_combo.addItem("教师", "teacher")
        self.role_combo.addItem("管理员", "admin")
        self.role_combo.currentIndexChanged.connect(self.on_role_changed)
        layout.addWidget(self.role_combo)
        layout.addSpacing(10)

        username_label = QLabel("用户名")
        username_label.setStyleSheet("font-size: 12px; font-weight: 600; color: #374151; margin-bottom: 4px;")
        layout.addWidget(username_label)
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("请输入学号")
        layout.addWidget(self.username_input)
        layout.addSpacing(10)

        password_label = QLabel("密码")
        password_label.setStyleSheet("font-size: 12px; font-weight: 600; color: #374151; margin-bottom: 4px;")
        layout.addWidget(password_label)
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("请输入密码")
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password_input)

        layout.addSpacing(20)

        self.login_btn = QPushButton("登 录")
        self.login_btn.setFixedHeight(40)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 15px;
                font-weight: 600;
                letter-spacing: 4px;
            }
            QPushButton:hover { background-color: #1d4ed8; }
            QPushButton:pressed { background-color: #1e40af; }
            QPushButton:disabled { background-color: #93c5fd; }
        """)
        self.login_btn.clicked.connect(self.do_login)
        layout.addWidget(self.login_btn)

        self.password_input.returnPressed.connect(self.do_login)
        self.username_input.returnPressed.connect(lambda: self.password_input.setFocus())

    def on_role_changed(self, index):
        placeholders = {0: "请输入学号", 1: "请输入职工号", 2: "请输入管理员账号"}
        self.username_input.setPlaceholderText(placeholders.get(index, "请输入用户名"))

    def do_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        self._expected_role = self.role_combo.currentData()

        if not username or not password:
            QMessageBox.warning(self, "提示", "请输入用户名和密码")
            return

        self.login_btn.setEnabled(False)
        self.login_btn.setText("登录中...")

        w = ApiWorker(self.api.login, username, password,
                       on_success=self._on_login_success,
                       on_error=self._on_login_error)
        self._workers.append(w)
        w.finished.connect(lambda: self._workers.remove(w))
        w.start()

    def _on_login_success(self, data):
        if data["role"] != self._expected_role:
            role_names = {"student": "学生", "teacher": "教师", "admin": "管理员"}
            QMessageBox.warning(self, "身份不匹配",
                f"您的账号身份是\"{role_names.get(data['role'], data['role'])}\"，请重新选择登录身份")
            self.api.token = None
            self.login_btn.setEnabled(True)
            self.login_btn.setText("登 录")
            return
        self.accept()

    def _on_login_error(self, e):
        QMessageBox.critical(self, "登录失败", str(e))
        self.login_btn.setEnabled(True)
        self.login_btn.setText("登 录")
