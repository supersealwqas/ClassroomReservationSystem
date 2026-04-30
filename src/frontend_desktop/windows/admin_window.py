from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QComboBox, QDialog, QFormLayout, QLineEdit,
    QDialogButtonBox, QMessageBox,
)
from PyQt5.QtCore import Qt

from ..api_client import ApiClient
from ..workers import ApiWorker
from ..widgets.reservation_table import ReservationTable
from ..widgets.message_box import show_error, show_info, confirm


class AddUserDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("添加账号")
        self.setMinimumWidth(350)
        layout = QFormLayout(self)

        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("学号/职工号")
        layout.addRow("用户名:", self.username_input)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        layout.addRow("密码:", self.password_input)

        self.role_combo = QComboBox()
        self.role_combo.addItem("学生", "student")
        self.role_combo.addItem("教师", "teacher")
        self.role_combo.addItem("管理员", "admin")
        layout.addRow("角色:", self.role_combo)

        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("真实姓名")
        layout.addRow("姓名:", self.name_input)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self) -> dict | None:
        if self.exec_() != QDialog.Accepted:
            return None
        username = self.username_input.text().strip()
        password = self.password_input.text()
        name = self.name_input.text().strip()
        if not username or not password or not name:
            show_error(self, "请填写所有字段")
            return None
        return {
            "username": username,
            "password": password,
            "role": self.role_combo.currentData(),
            "name": name,
        }


ROLE_NAMES = {"student": "学生", "teacher": "教师", "admin": "管理员"}


class EditLabDialog(QDialog):
    def __init__(self, lab_name: str, current_capacity: int, current_desc: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"编辑 {lab_name}")
        self.setMinimumWidth(350)
        layout = QFormLayout(self)

        self.capacity_input = QLineEdit()
        self.capacity_input.setPlaceholderText(str(current_capacity))
        layout.addRow("容量（人数）:", self.capacity_input)

        self.desc_input = QLineEdit()
        self.desc_input.setText(current_desc)
        self.desc_input.setPlaceholderText("输入说明")
        layout.addRow("说明:", self.desc_input)

        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addRow(buttons)

    def get_data(self) -> tuple[int, str | None] | None:
        if self.exec_() != QDialog.Accepted:
            return None
        text = self.capacity_input.text().strip()
        try:
            val = int(text)
            if val < 1:
                raise ValueError
        except ValueError:
            show_error(self, "容量必须是大于0的整数")
            return None
        desc = self.desc_input.text().strip() or None
        return val, desc


class AdminWindow(QMainWindow):
    def __init__(self, api: ApiClient, parent=None):
        super().__init__(parent)
        self.api = api
        self._workers = []
        self.setWindowTitle(f"机房预约系统 - 管理员 ({api.name})")
        self.setMinimumSize(1000, 600)
        self.setup_ui()
        self.load_data()

    def _run_api(self, func, *args, on_success=None, on_error=None, **kwargs):
        w = ApiWorker(func, *args, on_success=on_success, on_error=on_error, **kwargs)
        self._workers.append(w)
        w.finished.connect(lambda: self._workers.remove(w))
        w.start()
        return w

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(12)

        self.tabs = QTabWidget()

        # Users tab
        users_widget = QWidget()
        users_layout = QVBoxLayout(users_widget)
        users_layout.setContentsMargins(16, 16, 16, 16)
        users_layout.setSpacing(12)
        users_header = QHBoxLayout()
        title = QLabel("账号管理")
        title.setProperty("cssClass", "subtitle")
        users_header.addWidget(title)
        users_header.addStretch()
        self.role_filter = QComboBox()
        self.role_filter.addItem("全部", "")
        self.role_filter.addItem("学生", "student")
        self.role_filter.addItem("教师", "teacher")
        self.role_filter.addItem("管理员", "admin")
        self.role_filter.currentIndexChanged.connect(self.load_users)
        users_header.addWidget(self.role_filter)
        refresh_users_btn = QPushButton("刷新")
        refresh_users_btn.setProperty("cssClass", "outline")
        refresh_users_btn.clicked.connect(self.load_users)
        users_header.addWidget(refresh_users_btn)
        add_user_btn = QPushButton("添加账号")
        add_user_btn.clicked.connect(self.add_user)
        users_header.addWidget(add_user_btn)
        delete_user_btn = QPushButton("删除选中")
        delete_user_btn.setProperty("cssClass", "danger")
        delete_user_btn.clicked.connect(self.delete_selected_user)
        users_header.addWidget(delete_user_btn)
        users_layout.addLayout(users_header)

        self.users_table = QTableWidget()
        self.users_table.setColumnCount(6)
        self.users_table.setHorizontalHeaderLabels(["ID", "用户名", "姓名", "密码", "角色", "创建时间"])
        self.users_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.users_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.users_table.setAlternatingRowColors(True)
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.users_table.verticalHeader().setVisible(False)
        self.users_table.verticalHeader().setDefaultSectionSize(42)
        users_layout.addWidget(self.users_table)
        self.tabs.addTab(users_widget, "  账号管理  ")

        # Labs tab
        labs_widget = QWidget()
        labs_layout = QVBoxLayout(labs_widget)
        labs_layout.setContentsMargins(16, 16, 16, 16)
        labs_layout.setSpacing(12)
        labs_header = QHBoxLayout()
        labs_title = QLabel("机房信息")
        labs_title.setProperty("cssClass", "subtitle")
        labs_header.addWidget(labs_title)
        labs_header.addStretch()
        refresh_labs_btn = QPushButton("刷新")
        refresh_labs_btn.setProperty("cssClass", "outline")
        refresh_labs_btn.clicked.connect(self.load_labs)
        labs_header.addWidget(refresh_labs_btn)
        labs_layout.addLayout(labs_header)

        self.labs_table = QTableWidget()
        self.labs_table.setColumnCount(5)
        self.labs_table.setHorizontalHeaderLabels(["ID", "名称", "容量", "说明", "操作"])
        self.labs_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.labs_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.labs_table.setAlternatingRowColors(True)
        self.labs_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.labs_table.verticalHeader().setVisible(False)
        self.labs_table.verticalHeader().setDefaultSectionSize(42)
        labs_layout.addWidget(self.labs_table)
        self.tabs.addTab(labs_widget, "  机房信息  ")

        # Reservations tab
        reservations_widget = QWidget()
        reservations_layout = QVBoxLayout(reservations_widget)
        reservations_layout.setContentsMargins(16, 16, 16, 16)
        reservations_layout.setSpacing(12)
        reservations_header = QHBoxLayout()
        res_title = QLabel("预约记录")
        res_title.setProperty("cssClass", "subtitle")
        reservations_header.addWidget(res_title)
        reservations_header.addStretch()
        refresh_res_btn = QPushButton("刷新")
        refresh_res_btn.setProperty("cssClass", "outline")
        refresh_res_btn.clicked.connect(self.load_reservations)
        reservations_header.addWidget(refresh_res_btn)
        delete_res_btn = QPushButton("删除选中预约")
        delete_res_btn.setProperty("cssClass", "danger")
        delete_res_btn.clicked.connect(self.delete_selected_reservation)
        reservations_header.addWidget(delete_res_btn)
        clear_btn = QPushButton("清空所有预约")
        clear_btn.setProperty("cssClass", "danger")
        clear_btn.clicked.connect(self.clear_reservations)
        reservations_header.addWidget(clear_btn)
        reservations_layout.addLayout(reservations_header)

        self.reservations_table = ReservationTable(show_student=True)
        reservations_layout.addWidget(self.reservations_table)
        self.tabs.addTab(reservations_widget, "  预约管理  ")

        layout.addWidget(self.tabs)

        logout_btn = QPushButton("退出登录")
        logout_btn.setProperty("cssClass", "outline")
        logout_btn.clicked.connect(self.close)
        self.statusBar().addPermanentWidget(logout_btn)
        self.statusBar().showMessage(f"当前用户: {self.api.name} (管理员)")

    def load_data(self):
        self.load_users()
        self.load_labs()
        self.load_reservations()

    def load_users(self):
        role = self.role_filter.currentData() or None
        self._run_api(self.api.get_users, role=role,
                       on_success=self._on_users_loaded,
                       on_error=lambda e: show_error(self, f"加载用户失败: {e}"))

    def _on_users_loaded(self, data):
        users = data["users"]
        self.users_table.setRowCount(len(users))
        for row, u in enumerate(users):
            self.users_table.setItem(row, 0, QTableWidgetItem(str(u["id"])))
            self.users_table.setItem(row, 1, QTableWidgetItem(u["username"]))
            self.users_table.setItem(row, 2, QTableWidgetItem(u["name"]))
            self.users_table.setItem(row, 3, QTableWidgetItem(u.get("password", "")))
            self.users_table.setItem(row, 4, QTableWidgetItem(ROLE_NAMES.get(u["role"], u["role"])))
            self.users_table.setItem(row, 5, QTableWidgetItem(str(u["created_at"])[:19]))

    def load_labs(self):
        self._run_api(self.api.get_labs,
                       on_success=self._on_labs_loaded,
                       on_error=lambda e: show_error(self, f"加载机房失败: {e}"))

    def _on_labs_loaded(self, labs):
        self.labs_table.setRowCount(len(labs))
        for row, l in enumerate(labs):
            self.labs_table.setItem(row, 0, QTableWidgetItem(str(l["id"])))
            self.labs_table.setItem(row, 1, QTableWidgetItem(l["name"]))
            self.labs_table.setItem(row, 2, QTableWidgetItem(f"{l['capacity']}人"))
            self.labs_table.setItem(row, 3, QTableWidgetItem(l.get("description") or "-"))
            edit_btn = QPushButton("编辑")
            edit_btn.setProperty("cssClass", "small")
            edit_btn.setCursor(Qt.PointingHandCursor)
            edit_btn.clicked.connect(lambda checked, lab_id=l["id"], name=l["name"], cap=l["capacity"], desc=l.get("description") or "": self.edit_lab(lab_id, name, cap, desc))
            self.labs_table.setCellWidget(row, 4, edit_btn)

    def load_reservations(self):
        self._run_api(self.api.get_reservations,
                       on_success=self._on_reservations_loaded,
                       on_error=lambda e: show_error(self, f"加载预约失败: {e}"))

    def _on_reservations_loaded(self, data):
        self.reservations_table.load_data(data["reservations"])

    def add_user(self):
        dialog = AddUserDialog(self)
        result = dialog.get_data()
        if not result:
            return
        self._run_api(self.api.create_user, **result,
                       on_success=lambda _: (show_info(self, "账号创建成功"), self.load_users()),
                       on_error=lambda e: show_error(self, f"创建失败: {e}"))

    def delete_selected_user(self):
        rows = self.users_table.selectionModel().selectedRows()
        if not rows:
            show_info(self, "请先选择一个用户")
            return
        row = rows[0].row()
        user_id = int(self.users_table.item(row, 0).text())
        user_name = self.users_table.item(row, 2).text()
        if not confirm(self, f"确定要删除用户 \"{user_name}\" 吗？"):
            return
        self._run_api(self.api.delete_user, user_id,
                       on_success=lambda _: (show_info(self, "用户已删除"), self.load_users()),
                       on_error=lambda e: show_error(self, f"删除失败: {e}"))

    def clear_reservations(self):
        if not confirm(self, "确定要清空所有预约记录吗？此操作不可恢复！"):
            return
        self._run_api(self.api.clear_all_reservations,
                       on_success=lambda _: (show_info(self, "所有预约已清空"), self.load_reservations()),
                       on_error=lambda e: show_error(self, f"操作失败: {e}"))

    def edit_lab(self, lab_id: int, lab_name: str, current_capacity: int, current_desc: str):
        dialog = EditLabDialog(lab_name, current_capacity, current_desc, self)
        result = dialog.get_data()
        if result is None:
            return
        new_capacity, new_desc = result
        self._run_api(self.api.update_lab, lab_id, capacity=new_capacity, description=new_desc,
                       on_success=lambda _: (show_info(self, f"{lab_name} 已更新"), self.load_labs()),
                       on_error=lambda e: show_error(self, f"修改失败: {e}"))

    def delete_selected_reservation(self):
        res_id = self.reservations_table.get_selected_id()
        if res_id is None:
            show_info(self, "请先选择一条预约记录")
            return
        if not confirm(self, f"确定要删除预约记录 #{res_id} 吗？"):
            return
        self._run_api(self.api.delete_reservation, res_id,
                       on_success=lambda _: (show_info(self, "预约记录已删除"), self.load_reservations()),
                       on_error=lambda e: show_error(self, f"删除失败: {e}"))
