import os
import sys

# Путь к плагинам внутри вашего .venv
plugin_path = os.path.join(
    sys.prefix, "Lib", "site-packages", "PyQt5", "Qt5", "plugins", "platforms"
)
os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = plugin_path
from PyQt5.QtWidgets import QApplication, QMessageBox

from database import Database
from auth import Auth
from ui.login import LoginDialog
from ui.main_window import MainWindow


def main():
    app = QApplication(sys.argv)
    db = Database("config.ini")
    try:
        db.connect()
    except Exception as e:
        QMessageBox.critical(None, "Ошибка БД", str(e))
        sys.exit(1)

    auth = Auth(db)
    login = LoginDialog(auth)
    if login.exec_() != LoginDialog.Accepted:
        db.close()
        sys.exit(0)

    window = MainWindow(db, login.user)
    window.show()
    code = app.exec_()
    db.close()
    sys.exit(code)


if __name__ == "__main__":
    main()