from PyQt5.QtWidgets import QMessageBox, QInputDialog, QLineEdit


def show_error(parent, message: str):
    QMessageBox.critical(parent, "错误", message)


def show_info(parent, message: str):
    QMessageBox.information(parent, "提示", message)


def show_warning(parent, message: str):
    QMessageBox.warning(parent, "警告", message)


def confirm(parent, message: str) -> bool:
    reply = QMessageBox.question(
        parent, "确认", message,
        QMessageBox.Yes | QMessageBox.No,
        QMessageBox.No,
    )
    return reply == QMessageBox.Yes


def get_text_input(parent, title: str, label: str, password: bool = False) -> str | None:
    if password:
        text, ok = QInputDialog.getText(parent, title, label, QLineEdit.Password)
    else:
        text, ok = QInputDialog.getText(parent, title, label)
    return text if ok else None
