from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem,
    QPushButton, QLabel, QFrame, QLineEdit, QComboBox, QFormLayout
)


class UsersWidget(QWidget):
    def __init__(self, db):
        super().__init__()
        self.db = db

        layout = QVBoxLayout(self)

        top = QFrame()
        top.setFrameShape(QFrame.Box)
        top.setLineWidth(2)
        top_layout = QVBoxLayout(top)

        lbl = QLabel("Список пользователей")
        lbl.setStyleSheet("font-weight: bold;")
        top_layout.addWidget(lbl)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["ID", "Логин", "ФИО", "Роль"])
        self.table.cellClicked.connect(self.select_user)
        top_layout.addWidget(self.table)
        layout.addWidget(top)

        bottom = QFrame()
        bottom.setFrameShape(QFrame.Box)
        bottom.setLineWidth(2)
        bottom_layout = QVBoxLayout(bottom)

        lbl2 = QLabel("Редактирование выбранного пользователя")
        lbl2.setStyleSheet("font-weight: bold;")
        bottom_layout.addWidget(lbl2)

        form = QFormLayout()
        self.full_name_edit = QLineEdit()
        self.role_combo = QComboBox()
        self.save_btn = QPushButton("Сохранить")
        self.save_btn.clicked.connect(self.save_user)

        form.addRow("ФИО:", self.full_name_edit)
        form.addRow("Роль:", self.role_combo)
        form.addRow("", self.save_btn)
        bottom_layout.addLayout(form)
        layout.addWidget(bottom)

        self.selected_id = None
        self.load_roles()
        self.load_users()

    def load_roles(self):
        self.role_combo.clear()
        for r in self.db.query("SELECT role_id, role_name FROM role ORDER BY role_id"):
            self.role_combo.addItem(r["role_name"], r["role_id"])

    def load_users(self):
        rows = self.db.query(
            """SELECT u.user_id, u.login, u.full_name, r.role_name
               FROM user_account u
               JOIN role r ON r.role_id = u.role_id
               ORDER BY u.user_id"""
        )
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(r["user_id"])))
            self.table.setItem(i, 1, QTableWidgetItem(r["login"]))
            self.table.setItem(i, 2, QTableWidgetItem(r["full_name"] or ""))
            self.table.setItem(i, 3, QTableWidgetItem(r["role_name"]))

    def select_user(self, row, col):
        self.selected_id = int(self.table.item(row, 0).text())
        self.full_name_edit.setText(self.table.item(row, 2).text())
        role_name = self.table.item(row, 3).text()
        idx = self.role_combo.findText(role_name)
        if idx >= 0:
            self.role_combo.setCurrentIndex(idx)

    def save_user(self):
        if self.selected_id is None:
            return
        self.db.execute(
            "UPDATE user_account SET full_name=%s, role_id=%s WHERE user_id=%s",
            (
                self.full_name_edit.text(),
                self.role_combo.currentData(),
                self.selected_id,
            ),
        )
        self.load_users()