import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton, QMessageBox
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from database_manager import DatabaseManager
from client_window import ClientWindow
from admin_window import AdminWindow
from trainer_window import TrainerWindow
from director_window import DirectorWindow

class LoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = DatabaseManager()
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Фитнес-клуб - Авторизация')
        self.setFixedSize(500, 450)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(50, 50, 50, 50)
        
        title_label = QLabel('ФИТНЕС-КЛУБ')
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont('Segoe UI', 24, QFont.Weight.Bold))
        layout.addWidget(title_label)
        
        subtitle_label = QLabel('Вход в систему')
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle_label.setFont(QFont('Segoe UI', 12))
        layout.addWidget(subtitle_label)
        
        layout.addSpacing(30)
        
        login_label = QLabel('Логин:')
        login_label.setFont(QFont('Segoe UI', 11))
        layout.addWidget(login_label)
        
        self.login_input = QLineEdit()
        self.login_input.setFont(QFont('Segoe UI', 11))
        self.login_input.setPlaceholderText('Введите логин')
        self.login_input.setMinimumHeight(40)
        layout.addWidget(self.login_input)
        
        password_label = QLabel('Пароль:')
        password_label.setFont(QFont('Segoe UI', 11))
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setFont(QFont('Segoe UI', 11))
        self.password_input.setPlaceholderText('Введите пароль')
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setMinimumHeight(40)
        self.password_input.returnPressed.connect(self.login)
        layout.addWidget(self.password_input)
        
        layout.addSpacing(20)
        
        self.login_button = QPushButton('Войти')
        self.login_button.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        self.login_button.setMinimumHeight(50)
        self.login_button.clicked.connect(self.login)
        layout.addWidget(self.login_button)
        
        layout.addStretch()
        
        central_widget.setLayout(layout)
        
        self.apply_styles()
        
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #FFFFFF;
            }
            QWidget {
                background-color: #FFFFFF;
            }
            QLabel {
                color: #000000;
            }
            QLineEdit {
                background-color: #FFFFFF;
                border: 2px solid #D4C8B3;
                border-radius: 10px;
                padding: 10px 15px;
                color: #000000;
                font-size: 12px;
            }
            QLineEdit:focus {
                border: 2px solid #67BA80;
                background-color: #FFFFFF;
            }
            QLineEdit::placeholder {
                color: #999999;
            }
            QPushButton {
                background-color: #67BA80;
                color: #FFFFFF;
                border: none;
                border-radius: 10px;
                padding: 12px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #5AA970;
            }
            QPushButton:pressed {
                background-color: #4D9860;
            }
        """)
        
    def login(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()
        
        if not login or not password:
            QMessageBox.warning(self, 'Ошибка', 'Заполните все поля')
            return
        
        if not self.db.connect():
            QMessageBox.critical(self, 'Ошибка', 'Не удалось подключиться к базе данных')
            return
        
        user = self.db.authenticate(login, password)
        
        if user:
            self.open_main_window(user)
        else:
            QMessageBox.warning(self, 'Ошибка', 'Неверный логин или пароль')
            
    def open_main_window(self, user):
        self.hide()
        
        if user['userType'] == 'Клиент':
            self.main_window = ClientWindow(user, self.db)
        elif user['userType'] == 'Администратор':
            self.main_window = AdminWindow(user, self.db)
        elif user['userType'] == 'Тренер':
            self.main_window = TrainerWindow(user, self.db)
        elif user['userType'] == 'Директор':
            self.main_window = DirectorWindow(user, self.db)
        
        self.main_window.show()
        self.main_window.closed.connect(self.show_login)
        
    def show_login(self):
        self.login_input.clear()
        self.password_input.clear()
        self.show()
        
    def closeEvent(self, event):
        if self.db.connection:
            self.db.disconnect()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setFont(QFont('Segoe UI', 10))
    window = LoginWindow()
    window.show()
    sys.exit(app.exec())
