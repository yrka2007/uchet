from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QMessageBox, QFrame
)
from PyQt5.QtCore import Qt


class LoginDialog(QDialog):
    def __init__(self, auth):
        super().__init__()
        self.auth = auth
        self.user = None
        self.setWindowTitle("Авторизация")
        self.setFixedSize(360, 260)

        outer = QVBoxLayout(self)
        frame = QFrame()
        frame.setFrameShape(QFrame.Box)
        frame.setLineWidth(2)
        outer.addWidget(frame)

        inner = QVBoxLayout(frame)
        inner.setContentsMargins(30, 25, 30, 25)

        title = QLabel("Авторизация")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        inner.addWidget(title)

        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("Логин")
        self.login_edit.setMinimumHeight(36)
        inner.addWidget(self.login_edit)

        self.pass_edit = QLineEdit()
        self.pass_edit.setPlaceholderText("Пароль")
        self.pass_edit.setEchoMode(QLineEdit.Password)
        self.pass_edit.setMinimumHeight(36)
        inner.addWidget(self.pass_edit)

        btn = QPushButton("Вход")
        btn.setMinimumHeight(36)
        btn.setFixedWidth(120)
        btn.clicked.connect(self.do_login)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_row.addWidget(btn)
        btn_row.addStretch()
        inner.addLayout(btn_row)

    def do_login(self):
        user = self.auth.login(self.login_edit.text().strip(),
                               self.pass_edit.text().strip())
        if not user:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            return
        self.user = user
        self.accept()