from PyQt5.QtWidgets import QTableWidget, QTableWidgetItem, QHeaderView
from PyQt5.QtGui import QColor, QBrush

STATUS_COLORS = {
    "pending": QColor("#fef3c7"),
    "approved": QColor("#d1fae5"),
    "rejected": QColor("#fee2e2"),
    "cancelled": QColor("#e5e7eb"),
}

STATUS_TEXT = {
    "pending": "待审核",
    "approved": "已通过",
    "rejected": "已拒绝",
    "cancelled": "已取消",
}

TIME_SLOT_TEXT = {"AM": "上午", "PM": "下午"}


class ReservationTable(QTableWidget):
    def __init__(self, show_student: bool = True, parent=None):
        self.show_student = show_student
        if show_student:
            headers = ["ID", "学生", "机房", "日期", "时段", "状态", "审核人", "备注", "提交时间"]
        else:
            headers = ["ID", "机房", "日期", "时段", "状态", "审核人", "备注", "提交时间"]
        super().__init__(0, len(headers), parent)
        self.setHorizontalHeaderLabels(headers)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.setAlternatingRowColors(True)
        self.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(42)

    def load_data(self, reservations: list[dict]):
        self.setRowCount(len(reservations))
        for row, r in enumerate(reservations):
            col = 0
            self.setItem(row, col, QTableWidgetItem(str(r["id"])))
            col += 1

            if self.show_student:
                student = r.get("student", {})
                self.setItem(row, col, QTableWidgetItem(f"{student.get('name', '')} ({student.get('username', '')})"))
                col += 1

            lab = r.get("lab", {})
            self.setItem(row, col, QTableWidgetItem(lab.get("name", "")))
            col += 1

            self.setItem(row, col, QTableWidgetItem(str(r.get("reserve_date", ""))))
            col += 1

            self.setItem(row, col, QTableWidgetItem(TIME_SLOT_TEXT.get(r.get("time_slot", ""), r.get("time_slot", ""))))
            col += 1

            status = r.get("status", "")
            status_item = QTableWidgetItem(STATUS_TEXT.get(status, status))
            if status in STATUS_COLORS:
                status_item.setBackground(QBrush(STATUS_COLORS[status]))
            self.setItem(row, col, status_item)
            col += 1

            reviewer = r.get("reviewer")
            self.setItem(row, col, QTableWidgetItem(reviewer["name"] if reviewer else "-"))
            col += 1

            self.setItem(row, col, QTableWidgetItem(r.get("review_comment") or "-"))
            col += 1

            self.setItem(row, col, QTableWidgetItem(str(r.get("created_at", ""))[:19]))

    def get_selected_id(self) -> int | None:
        rows = self.selectionModel().selectedRows()
        if not rows:
            return None
        row = rows[0].row()
        return int(self.item(row, 0).text())
