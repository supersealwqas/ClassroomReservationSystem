from datetime import date, timedelta

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QDateEdit, QRadioButton, QPushButton, QGroupBox,
    QStatusBar, QButtonGroup,
)
from PyQt5.QtCore import Qt, QDate

from ..api_client import ApiClient
from ..workers import ApiWorker
from ..widgets.reservation_table import ReservationTable
from ..widgets.message_box import show_error, show_info, confirm


class StudentWindow(QMainWindow):
    def __init__(self, api: ApiClient, parent=None):
        super().__init__(parent)
        self.api = api
        self._workers = []
        self.setWindowTitle(f"机房预约系统 - 学生端 ({api.name})")
        self.setMinimumSize(900, 600)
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

        # New reservation group
        reserve_group = QGroupBox("申请预约")
        reserve_layout = QHBoxLayout(reserve_group)
        reserve_layout.setSpacing(12)

        reserve_layout.addWidget(QLabel("机房:"))
        self.lab_combo = QComboBox()
        self.lab_combo.setMinimumWidth(180)
        reserve_layout.addWidget(self.lab_combo)

        reserve_layout.addWidget(QLabel("日期:"))
        self.date_edit = QDateEdit()
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setMinimumDate(QDate.currentDate())
        self.date_edit.setMaximumDate(QDate.currentDate().addDays(7))
        reserve_layout.addWidget(self.date_edit)

        reserve_layout.addWidget(QLabel("时段:"))
        self.slot_group = QButtonGroup()
        self.am_radio = QRadioButton("上午")
        self.am_radio.setChecked(True)
        self.pm_radio = QRadioButton("下午")
        self.slot_group.addButton(self.am_radio, 0)
        self.slot_group.addButton(self.pm_radio, 1)
        reserve_layout.addWidget(self.am_radio)
        reserve_layout.addWidget(self.pm_radio)

        self.submit_btn = QPushButton("提交预约")
        self.submit_btn.setProperty("cssClass", "success")
        self.submit_btn.clicked.connect(self.submit_reservation)
        reserve_layout.addWidget(self.submit_btn)

        reserve_layout.addStretch()
        layout.addWidget(reserve_group)

        # My reservations
        header_layout = QHBoxLayout()
        title = QLabel("我的预约")
        title.setProperty("cssClass", "subtitle")
        header_layout.addWidget(title)
        header_layout.addStretch()
        refresh_btn = QPushButton("刷新")
        refresh_btn.setProperty("cssClass", "outline")
        refresh_btn.clicked.connect(self.load_my_reservations)
        header_layout.addWidget(refresh_btn)
        cancel_btn = QPushButton("取消选中预约")
        cancel_btn.setProperty("cssClass", "danger")
        cancel_btn.clicked.connect(self.cancel_selected)
        header_layout.addWidget(cancel_btn)
        layout.addLayout(header_layout)

        self.table = ReservationTable(show_student=False)
        layout.addWidget(self.table)

        # Status bar
        logout_btn = QPushButton("退出登录")
        logout_btn.setProperty("cssClass", "outline")
        logout_btn.clicked.connect(self.close)
        self.statusBar().addPermanentWidget(logout_btn)
        self.statusBar().showMessage(f"当前用户: {self.api.name} (学生)")

    def load_data(self):
        self.load_labs()
        self.load_my_reservations()

    def load_labs(self):
        self._run_api(self.api.get_labs,
                       on_success=self._on_labs_loaded,
                       on_error=lambda e: show_error(self, f"加载机房失败: {e}"))

    def _on_labs_loaded(self, labs):
        self.lab_combo.clear()
        for lab in labs:
            self.lab_combo.addItem(f"{lab['name']} (容量{lab['capacity']}人)", lab["id"])

    def load_my_reservations(self):
        self._run_api(self.api.get_reservations,
                       on_success=self._on_reservations_loaded,
                       on_error=lambda e: show_error(self, f"加载预约失败: {e}"))

    def _on_reservations_loaded(self, data):
        self.table.load_data(data["reservations"])

    def submit_reservation(self):
        lab_id = self.lab_combo.currentData()
        qdate = self.date_edit.date()
        reserve_date = f"{qdate.year()}-{qdate.month():02d}-{qdate.day():02d}"
        time_slot = "AM" if self.am_radio.isChecked() else "PM"

        # Validate weekday
        d = date(qdate.year(), qdate.month(), qdate.day())
        if d.weekday() >= 5:
            show_error(self, "只能预约周一至周五")
            return

        self.submit_btn.setEnabled(False)
        self._run_api(self.api.create_reservation, lab_id, reserve_date, time_slot,
                       on_success=lambda _: (self.submit_btn.setEnabled(True),
                                             show_info(self, "预约提交成功，等待审核"),
                                             self.load_my_reservations()),
                       on_error=lambda e: (self.submit_btn.setEnabled(True),
                                           show_error(self, f"预约失败: {e}")))

    def cancel_selected(self):
        res_id = self.table.get_selected_id()
        if res_id is None:
            show_info(self, "请先选择一条预约记录")
            return
        if not confirm(self, "确定要取消这条预约吗？"):
            return
        self._run_api(self.api.cancel_reservation, res_id,
                       on_success=lambda _: (show_info(self, "预约已取消"), self.load_my_reservations()),
                       on_error=lambda e: show_error(self, f"取消失败: {e}"))
