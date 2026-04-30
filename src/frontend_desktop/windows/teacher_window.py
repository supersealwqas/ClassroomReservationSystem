from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTabWidget, QStatusBar,
)

from ..api_client import ApiClient
from ..workers import ApiWorker
from ..widgets.reservation_table import ReservationTable
from ..widgets.message_box import show_error, show_info, confirm, get_text_input


class TeacherWindow(QMainWindow):
    def __init__(self, api: ApiClient, parent=None):
        super().__init__(parent)
        self.api = api
        self._workers = []
        self.setWindowTitle(f"机房预约系统 - 教师端 ({api.name})")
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

        # Pending tab
        pending_widget = QWidget()
        pending_layout = QVBoxLayout(pending_widget)
        pending_layout.setContentsMargins(16, 16, 16, 16)
        pending_layout.setSpacing(12)
        pending_header = QHBoxLayout()
        pending_title = QLabel("待审核预约")
        pending_title.setProperty("cssClass", "subtitle")
        pending_header.addWidget(pending_title)
        pending_header.addStretch()
        refresh_pending_btn = QPushButton("刷新")
        refresh_pending_btn.setProperty("cssClass", "outline")
        refresh_pending_btn.clicked.connect(self.load_pending)
        pending_header.addWidget(refresh_pending_btn)
        approve_btn = QPushButton("通过选中")
        approve_btn.setProperty("cssClass", "success")
        approve_btn.clicked.connect(self.approve_selected)
        pending_header.addWidget(approve_btn)
        reject_btn = QPushButton("拒绝选中")
        reject_btn.setProperty("cssClass", "danger")
        reject_btn.clicked.connect(self.reject_selected)
        pending_header.addWidget(reject_btn)
        pending_layout.addLayout(pending_header)

        self.pending_table = ReservationTable(show_student=True)
        pending_layout.addWidget(self.pending_table)
        self.tabs.addTab(pending_widget, "  待审核  ")

        # History tab
        history_widget = QWidget()
        history_layout = QVBoxLayout(history_widget)
        history_layout.setContentsMargins(16, 16, 16, 16)
        history_layout.setSpacing(12)
        history_header = QHBoxLayout()
        history_title = QLabel("所有预约记录")
        history_title.setProperty("cssClass", "subtitle")
        history_header.addWidget(history_title)
        history_header.addStretch()
        refresh_history_btn = QPushButton("刷新")
        refresh_history_btn.setProperty("cssClass", "outline")
        refresh_history_btn.clicked.connect(self.load_history)
        history_header.addWidget(refresh_history_btn)
        history_layout.addLayout(history_header)

        self.history_table = ReservationTable(show_student=True)
        history_layout.addWidget(self.history_table)
        self.tabs.addTab(history_widget, "  全部记录  ")

        layout.addWidget(self.tabs)

        logout_btn = QPushButton("退出登录")
        logout_btn.setProperty("cssClass", "outline")
        logout_btn.clicked.connect(self.close)
        self.statusBar().addPermanentWidget(logout_btn)
        self.statusBar().showMessage(f"当前用户: {self.api.name} (教师)")

    def load_data(self):
        self.load_pending()
        self.load_history()

    def load_pending(self):
        self._run_api(self.api.get_reservations, status="pending",
                       on_success=self._on_pending_loaded,
                       on_error=lambda e: show_error(self, f"加载失败: {e}"))

    def _on_pending_loaded(self, data):
        self.pending_table.load_data(data["reservations"])

    def load_history(self):
        self._run_api(self.api.get_reservations,
                       on_success=self._on_history_loaded,
                       on_error=lambda e: show_error(self, f"加载失败: {e}"))

    def _on_history_loaded(self, data):
        self.history_table.load_data(data["reservations"])

    def approve_selected(self):
        res_id = self.pending_table.get_selected_id()
        if res_id is None:
            show_info(self, "请先选择一条预约记录")
            return
        comment = get_text_input(self, "审核通过", "备注（可选）:")
        self._run_api(self.api.approve_reservation, res_id, comment if comment else None,
                       on_success=lambda _: (show_info(self, "已通过"),
                                             self.load_pending(), self.load_history()),
                       on_error=lambda e: show_error(self, f"操作失败: {e}"))

    def reject_selected(self):
        res_id = self.pending_table.get_selected_id()
        if res_id is None:
            show_info(self, "请先选择一条预约记录")
            return
        comment = get_text_input(self, "审核拒绝", "拒绝原因（可选）:")
        self._run_api(self.api.reject_reservation, res_id, comment if comment else None,
                       on_success=lambda _: (show_info(self, "已拒绝"),
                                             self.load_pending(), self.load_history()),
                       on_error=lambda e: show_error(self, f"操作失败: {e}"))
