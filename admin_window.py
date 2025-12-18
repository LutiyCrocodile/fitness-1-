from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, 
                             QMessageBox, QDialog, QLineEdit, QDateEdit, QComboBox, QTextEdit, QDoubleSpinBox, QSpinBox)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QFont
from datetime import date

class AdminWindow(QMainWindow):
    closed = pyqtSignal()
    
    def __init__(self, user, db):
        super().__init__()
        self.user = user
        self.db = db
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Фитнес-клуб - Панель администратора')
        self.setMinimumSize(1200, 700)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header = QWidget()
        header.setFixedHeight(60)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        title_label = QLabel('Панель администратора')
        title_label.setFont(QFont('Segoe UI', 13, QFont.Weight.Bold))
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        user_label = QLabel(f'{self.user["fio"]}')
        user_label.setFont(QFont('Segoe UI', 10))
        header_layout.addWidget(user_label)
        
        logout_button = QPushButton('Выход')
        logout_button.setFixedSize(80, 30)
        logout_button.clicked.connect(self.logout)
        header_layout.addWidget(logout_button)
        
        header.setLayout(header_layout)
        main_layout.addWidget(header)
        
        self.tabs = QTabWidget()
        self.tabs.setFont(QFont('Segoe UI', 10))
        
        self.tabs.addTab(self.create_clients_tab(), 'Клиенты')
        self.tabs.addTab(self.create_memberships_tab(), 'Абонементы')
        self.tabs.addTab(self.create_reports_tab(), 'Отчеты')
        self.tabs.addTab(self.create_complaints_tab(), 'Жалобы')
        self.tabs.addTab(self.create_promotions_tab(), 'Акции')
        
        main_layout.addWidget(self.tabs)
        
        central_widget.setLayout(main_layout)
        
        self.apply_styles()
        
    def create_clients_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Регистрация клиентов')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        register_button = QPushButton('Зарегистрировать клиента')
        register_button.setFixedSize(200, 30)
        register_button.clicked.connect(self.register_client)
        buttons_layout.addWidget(register_button)
        
        buttons_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_clients)
        buttons_layout.addWidget(refresh_button)
        
        delete_button = QPushButton('Удалить клиента')
        delete_button.setFixedSize(150, 40)
        delete_button.clicked.connect(self.delete_client)
        buttons_layout.addWidget(delete_button)
        
        layout.addLayout(buttons_layout)
        
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(7)
        self.clients_table.setHorizontalHeaderLabels(['ID', 'ФИО', 'Телефон', 'Email', 'Дата регистрации', 'Статус абонемента', 'Окончание'])
        self.clients_table.setColumnHidden(0, True)
        self.clients_table.horizontalHeader().setStretchLastSection(True)
        self.clients_table.horizontalHeader().setSectionResizeMode(1, self.clients_table.horizontalHeader().ResizeMode.Stretch)
        self.clients_table.verticalHeader().setDefaultSectionSize(26)
        self.clients_table.setAlternatingRowColors(True)
        self.load_clients()
        layout.addWidget(self.clients_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_clients(self):
        clients = self.db.get_all_clients()
        self.clients_table.setRowCount(len(clients))
        
        for row, client in enumerate(clients):
            self.clients_table.setItem(row, 0, QTableWidgetItem(str(client[0])))
            self.clients_table.setItem(row, 1, QTableWidgetItem(str(client[1])))
            self.clients_table.setItem(row, 2, QTableWidgetItem(str(client[2])))
            self.clients_table.setItem(row, 3, QTableWidgetItem(str(client[3])))
            self.clients_table.setItem(row, 4, QTableWidgetItem(str(client[4])))
            self.clients_table.setItem(row, 5, QTableWidgetItem(str(client[5]) if client[5] else 'Нет абонемента'))
            self.clients_table.setItem(row, 6, QTableWidgetItem(str(client[6]) if client[6] else ''))
            
    def register_client(self):
        dialog = RegisterClientDialog(self.db, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_clients()
            
    def delete_client(self):
        selected_row = self.clients_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите клиента для удаления')
            return
        
        client_id = int(self.clients_table.item(selected_row, 0).text())
        client_name = self.clients_table.item(selected_row, 1).text()
        
        reply = QMessageBox.question(self, 'Подтверждение', 
                                     f'Вы уверены, что хотите удалить клиента "{client_name}"?\n\nВсе связанные данные (абонементы, посещения, тренировки) также будут удалены.',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_client(client_id):
                QMessageBox.information(self, 'Успех', 'Клиент успешно удален')
                self.load_clients()
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось удалить клиента')
                
    def create_memberships_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Продажа абонементов')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        sell_button = QPushButton('Продать абонемент')
        sell_button.setFixedSize(150, 30)
        sell_button.clicked.connect(self.sell_membership)
        layout.addWidget(sell_button)
        
        widget.setLayout(layout)
        return widget
        
    def sell_membership(self):
        dialog = SellMembershipDialog(self.db, self.user['userID'], self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, 'Успех', 'Абонемент успешно продан')
            
    def create_reports_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        title = QLabel('Отчеты о продажах')
        title.setFont(QFont('Segoe UI', 16, QFont.Weight.Bold))
        layout.addWidget(title)
        
        date_layout = QHBoxLayout()
        
        date_layout.addWidget(QLabel('С:'))
        self.report_start_date = QDateEdit()
        self.report_start_date.setDate(QDate.currentDate().addMonths(-1))
        self.report_start_date.setCalendarPopup(True)
        date_layout.addWidget(self.report_start_date)
        
        date_layout.addWidget(QLabel('По:'))
        self.report_end_date = QDateEdit()
        self.report_end_date.setDate(QDate.currentDate())
        self.report_end_date.setCalendarPopup(True)
        date_layout.addWidget(self.report_end_date)
        
        generate_button = QPushButton('Сформировать отчет')
        generate_button.setFixedSize(180, 40)
        generate_button.clicked.connect(self.generate_report)
        date_layout.addWidget(generate_button)
        
        date_layout.addStretch()
        
        layout.addLayout(date_layout)
        
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(3)
        self.report_table.setHorizontalHeaderLabels(['Тип абонемента', 'Количество', 'Сумма'])
        self.report_table.horizontalHeader().setStretchLastSection(True)
        self.report_table.horizontalHeader().setSectionResizeMode(1, self.report_table.horizontalHeader().ResizeMode.Stretch)
        self.report_table.verticalHeader().setDefaultSectionSize(26)
        self.report_table.setAlternatingRowColors(True)
        layout.addWidget(self.report_table)
        
        widget.setLayout(layout)
        return widget
        
    def generate_report(self):
        start_date = self.report_start_date.date().toPyDate()
        end_date = self.report_end_date.date().toPyDate()
        
        report = self.db.get_membership_sales_report(start_date, end_date)
        self.report_table.setRowCount(len(report))
        
        total_count = 0
        total_sum = 0
        
        for row, item in enumerate(report):
            self.report_table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.report_table.setItem(row, 1, QTableWidgetItem(str(item[1])))
            self.report_table.setItem(row, 2, QTableWidgetItem(f'{item[2]:.2f} руб.'))
            total_count += item[1]
            total_sum += float(item[2])
            
        self.report_table.setRowCount(len(report) + 1)
        self.report_table.setItem(len(report), 0, QTableWidgetItem('ИТОГО'))
        self.report_table.setItem(len(report), 1, QTableWidgetItem(str(total_count)))
        self.report_table.setItem(len(report), 2, QTableWidgetItem(f'{total_sum:.2f} руб.'))
        
    def create_complaints_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Жалобы и пожелания')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        process_button = QPushButton('Обработать')
        process_button.setFixedSize(120, 30)
        process_button.clicked.connect(self.process_complaint)
        buttons_layout.addWidget(process_button)
        
        buttons_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_complaints)
        buttons_layout.addWidget(refresh_button)
        
        layout.addLayout(buttons_layout)
        
        self.complaints_table = QTableWidget()
        self.complaints_table.setColumnCount(6)
        self.complaints_table.setHorizontalHeaderLabels(['ID', 'Клиент', 'Дата', 'Текст', 'Статус', 'Ответ'])
        self.complaints_table.setColumnHidden(0, True)
        self.complaints_table.horizontalHeader().setStretchLastSection(True)
        self.complaints_table.verticalHeader().setDefaultSectionSize(26)
        self.complaints_table.setAlternatingRowColors(True)
        self.load_complaints()
        layout.addWidget(self.complaints_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_complaints(self):
        complaints = self.db.get_complaints()
        self.complaints_table.setRowCount(len(complaints))
        
        for row, complaint in enumerate(complaints):
            self.complaints_table.setItem(row, 0, QTableWidgetItem(str(complaint[0])))
            self.complaints_table.setItem(row, 1, QTableWidgetItem(str(complaint[1])))
            self.complaints_table.setItem(row, 2, QTableWidgetItem(str(complaint[2])))
            self.complaints_table.setItem(row, 3, QTableWidgetItem(str(complaint[3])))
            self.complaints_table.setItem(row, 4, QTableWidgetItem(str(complaint[4])))
            self.complaints_table.setItem(row, 5, QTableWidgetItem(str(complaint[5]) if complaint[5] else ''))
            
    def process_complaint(self):
        selected_row = self.complaints_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите жалобу')
            return
            
        complaint_id = int(self.complaints_table.item(selected_row, 0).text())
        complaint_text = self.complaints_table.item(selected_row, 3).text()
        
        dialog = ProcessComplaintDialog(complaint_text, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            status, response = dialog.get_data()
            if self.db.update_complaint(complaint_id, status, self.user['userID'], response):
                QMessageBox.information(self, 'Успех', 'Жалоба обработана')
                self.load_complaints()
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось обработать жалобу')
                
    def create_promotions_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Акции и скидки')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        add_button = QPushButton('Добавить акцию')
        add_button.setFixedSize(130, 30)
        add_button.clicked.connect(self.add_promotion)
        buttons_layout.addWidget(add_button)
        
        buttons_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_promotions)
        buttons_layout.addWidget(refresh_button)
        
        layout.addLayout(buttons_layout)
        
        self.promotions_table = QTableWidget()
        self.promotions_table.setColumnCount(6)
        self.promotions_table.setHorizontalHeaderLabels(['ID', 'Название', 'Описание', 'Скидка %', 'Начало', 'Окончание'])
        self.promotions_table.setColumnHidden(0, True)
        self.promotions_table.horizontalHeader().setStretchLastSection(True)
        self.promotions_table.verticalHeader().setDefaultSectionSize(26)
        self.promotions_table.setAlternatingRowColors(True)
        self.load_promotions()
        layout.addWidget(self.promotions_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_promotions(self):
        promotions = self.db.get_promotions()
        self.promotions_table.setRowCount(len(promotions))
        
        for row, promotion in enumerate(promotions):
            self.promotions_table.setItem(row, 0, QTableWidgetItem(str(promotion[0])))
            self.promotions_table.setItem(row, 1, QTableWidgetItem(str(promotion[1])))
            self.promotions_table.setItem(row, 2, QTableWidgetItem(str(promotion[2])))
            self.promotions_table.setItem(row, 3, QTableWidgetItem(str(promotion[3])))
            self.promotions_table.setItem(row, 4, QTableWidgetItem(str(promotion[4])))
            self.promotions_table.setItem(row, 5, QTableWidgetItem(str(promotion[5])))
            
    def add_promotion(self):
        dialog = AddPromotionDialog(self.db, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_promotions()
            
    def apply_styles(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #F8F9FA;
            }
            QWidget {
                background-color: #F8F9FA;
            }
            QTabWidget::pane {
                border: 1px solid #DEE2E6;
                background-color: #FFFFFF;
                border-radius: 6px;
                top: -1px;
            }
            QTabBar::tab {
                background-color: #E9ECEF;
                color: #495057;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                font-size: 10px;
                min-width: 80px;
            }
            QTabBar::tab:selected {
                background-color: #67BA80;
                color: #FFFFFF;
                font-weight: 600;
            }
            QTabBar::tab:hover:!selected {
                background-color: #CED4DA;
            }
            QPushButton {
                background-color: #67BA80;
                color: #FFFFFF;
                border: none;
                border-radius: 5px;
                padding: 6px 12px;
                font-size: 11px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #5AA970;
            }
            QPushButton:pressed {
                background-color: #4D9860;
            }
            QTableWidget {
                background-color: #FFFFFF;
                border: 1px solid #DEE2E6;
                gridline-color: #E9ECEF;
                border-radius: 4px;
                selection-background-color: #67BA80;
                selection-color: #FFFFFF;
                font-size: 11px;
            }
            QTableWidget::item {
                padding: 6px 8px;
                color: #212529;
                background-color: #FFFFFF;
            }
            QTableWidget::item:selected {
                background-color: #67BA80;
                color: #FFFFFF;
            }
            QTableWidget::item:alternate {
                background-color: #F8F9FA;
            }
            QHeaderView::section {
                background-color: #E9ECEF;
                padding: 8px;
                border: none;
                font-weight: 600;
                color: #495057;
                font-size: 10px;
                border-bottom: 1px solid #DEE2E6;
            }
            QLineEdit, QDateEdit, QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
                background-color: #FFFFFF;
                border: 1px solid #CED4DA;
                border-radius: 4px;
                padding: 6px;
                color: #495057;
                font-size: 10px;
            }
            QLineEdit:focus, QDateEdit:focus, QComboBox:focus, QTextEdit:focus {
                border: 1px solid #67BA80;
            }
            QLabel {
                color: #212529;
                background-color: transparent;
            }
        """)
        
    def logout(self):
        self.close()
        
    def closeEvent(self, event):
        self.closed.emit()
        event.accept()

class RegisterClientDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Регистрация клиента')
        self.setFixedSize(500, 650)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        layout.addWidget(QLabel('ФИО:'))
        self.fio_input = QLineEdit()
        layout.addWidget(self.fio_input)
        
        layout.addWidget(QLabel('Телефон:'))
        self.phone_input = QLineEdit()
        layout.addWidget(self.phone_input)
        
        layout.addWidget(QLabel('Email:'))
        self.email_input = QLineEdit()
        layout.addWidget(self.email_input)
        
        layout.addWidget(QLabel('Логин:'))
        self.login_input = QLineEdit()
        layout.addWidget(self.login_input)
        
        layout.addWidget(QLabel('Пароль:'))
        self.password_input = QLineEdit()
        layout.addWidget(self.password_input)
        
        layout.addWidget(QLabel('Дата рождения:'))
        self.birth_date_input = QDateEdit()
        self.birth_date_input.setDate(QDate.currentDate().addYears(-25))
        self.birth_date_input.setCalendarPopup(True)
        layout.addWidget(self.birth_date_input)
        
        layout.addWidget(QLabel('Цели:'))
        self.goals_input = QTextEdit()
        self.goals_input.setMaximumHeight(60)
        layout.addWidget(self.goals_input)
        
        layout.addWidget(QLabel('Ограничения:'))
        self.limitations_input = QTextEdit()
        self.limitations_input.setMaximumHeight(60)
        layout.addWidget(self.limitations_input)
        
        layout.addWidget(QLabel('Вес (кг):'))
        self.weight_input = QDoubleSpinBox()
        self.weight_input.setRange(30, 300)
        self.weight_input.setValue(70)
        layout.addWidget(self.weight_input)
        
        layout.addWidget(QLabel('Рост (см):'))
        self.height_input = QDoubleSpinBox()
        self.height_input.setRange(100, 250)
        self.height_input.setValue(170)
        layout.addWidget(self.height_input)
        
        buttons_layout = QHBoxLayout()
        
        ok_button = QPushButton('Зарегистрировать')
        ok_button.clicked.connect(self.register)
        buttons_layout.addWidget(ok_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def register(self):
        fio = self.fio_input.text().strip()
        phone = self.phone_input.text().strip()
        email = self.email_input.text().strip()
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()
        birth_date = self.birth_date_input.date().toPyDate()
        goals = self.goals_input.toPlainText().strip()
        limitations = self.limitations_input.toPlainText().strip()
        weight = self.weight_input.value()
        height = self.height_input.value()
        
        if not all([fio, phone, email, login, password]):
            QMessageBox.warning(self, 'Ошибка', 'Заполните все обязательные поля')
            return
            
        client_id = self.db.register_client(fio, phone, email, login, password, birth_date, goals, limitations, weight, height)
        
        if client_id:
            QMessageBox.information(self, 'Успех', f'Клиент зарегистрирован с ID: {client_id}')
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось зарегистрировать клиента')

class SellMembershipDialog(QDialog):
    def __init__(self, db, admin_id, parent=None):
        super().__init__(parent)
        self.db = db
        self.admin_id = admin_id
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Продажа абонемента')
        self.setFixedSize(500, 550)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        layout.addWidget(QLabel('Выберите клиента:'))
        self.client_combo = QComboBox()
        self.load_clients()
        layout.addWidget(self.client_combo)
        
        layout.addWidget(QLabel('Тип абонемента:'))
        self.type_combo = QComboBox()
        self.type_combo.addItems(['Разовое посещение', '12 посещений', 'Месячный безлимит', 'Квартальный', 'Годовой VIP'])
        self.type_combo.currentTextChanged.connect(self.update_defaults)
        layout.addWidget(self.type_combo)
        
        layout.addWidget(QLabel('Дата начала:'))
        self.start_date_input = QDateEdit()
        self.start_date_input.setDate(QDate.currentDate())
        self.start_date_input.setCalendarPopup(True)
        layout.addWidget(self.start_date_input)
        
        layout.addWidget(QLabel('Дата окончания:'))
        self.end_date_input = QDateEdit()
        self.end_date_input.setDate(QDate.currentDate().addMonths(1))
        self.end_date_input.setCalendarPopup(True)
        layout.addWidget(self.end_date_input)
        
        layout.addWidget(QLabel('Количество посещений:'))
        self.visits_input = QSpinBox()
        self.visits_input.setRange(1, 999)
        self.visits_input.setValue(999)
        layout.addWidget(self.visits_input)
        
        layout.addWidget(QLabel('Зоны доступа:'))
        self.zones_input = QLineEdit()
        self.zones_input.setText('Зал, Бассейн, Групповые')
        layout.addWidget(self.zones_input)
        
        layout.addWidget(QLabel('Стоимость (руб.):'))
        self.cost_input = QDoubleSpinBox()
        self.cost_input.setRange(0, 100000)
        self.cost_input.setValue(5000)
        layout.addWidget(self.cost_input)
        
        buttons_layout = QHBoxLayout()
        
        ok_button = QPushButton('Продать')
        ok_button.clicked.connect(self.sell)
        buttons_layout.addWidget(ok_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        self.update_defaults()
    
    def load_clients(self):
        clients = self.db.get_all_clients()
        for client in clients:
            self.client_combo.addItem(f'{client[1]} (ID: {client[0]})', client[0])
        
    def update_defaults(self):
        membership_type = self.type_combo.currentText()
        
        if membership_type == 'Разовое посещение':
            self.end_date_input.setDate(QDate.currentDate())
            self.visits_input.setValue(1)
            self.cost_input.setValue(500)
        elif membership_type == '12 посещений':
            self.end_date_input.setDate(QDate.currentDate().addMonths(3))
            self.visits_input.setValue(12)
            self.cost_input.setValue(4000)
        elif membership_type == 'Месячный безлимит':
            self.end_date_input.setDate(QDate.currentDate().addMonths(1))
            self.visits_input.setValue(999)
            self.cost_input.setValue(5000)
        elif membership_type == 'Квартальный':
            self.end_date_input.setDate(QDate.currentDate().addMonths(3))
            self.visits_input.setValue(999)
            self.cost_input.setValue(12000)
        elif membership_type == 'Годовой VIP':
            self.end_date_input.setDate(QDate.currentDate().addYears(1))
            self.visits_input.setValue(999)
            self.cost_input.setValue(45000)
            self.zones_input.setText('Все зоны')
        
    def sell(self):
        if self.client_combo.count() == 0:
            QMessageBox.warning(self, 'Ошибка', 'Нет зарегистрированных клиентов')
            return
            
        client_id = self.client_combo.currentData()
        membership_type = self.type_combo.currentText()
        start_date = self.start_date_input.date().toPyDate()
        end_date = self.end_date_input.date().toPyDate()
        visits_total = self.visits_input.value()
        zones = self.zones_input.text().strip()
        cost = self.cost_input.value()
        
        if not zones:
            QMessageBox.warning(self, 'Ошибка', 'Укажите зоны доступа')
            return
            
        if self.db.sell_membership(client_id, membership_type, start_date, end_date, visits_total, zones, cost, self.admin_id):
            QMessageBox.information(self, 'Успех', 'Абонемент успешно продан')
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось продать абонемент')

class ProcessComplaintDialog(QDialog):
    def __init__(self, complaint_text, parent=None):
        super().__init__(parent)
        self.complaint_text = complaint_text
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Обработка жалобы')
        self.setFixedSize(500, 400)
        
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel('Текст жалобы:'))
        complaint_display = QTextEdit()
        complaint_display.setPlainText(self.complaint_text)
        complaint_display.setReadOnly(True)
        complaint_display.setMaximumHeight(100)
        layout.addWidget(complaint_display)
        
        layout.addWidget(QLabel('Статус:'))
        self.status_combo = QComboBox()
        self.status_combo.addItems(['Новая', 'В обработке', 'Решена'])
        layout.addWidget(self.status_combo)
        
        layout.addWidget(QLabel('Ответ:'))
        self.response_input = QTextEdit()
        layout.addWidget(self.response_input)
        
        buttons_layout = QHBoxLayout()
        
        ok_button = QPushButton('Сохранить')
        ok_button.clicked.connect(self.accept)
        buttons_layout.addWidget(ok_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def get_data(self):
        return self.status_combo.currentText(), self.response_input.toPlainText()

class AddPromotionDialog(QDialog):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Добавить акцию')
        self.setFixedSize(500, 400)
        
        layout = QVBoxLayout()
        # layout.setSpacing(10)
        
        layout.addWidget(QLabel('Название:'))
        self.name_input = QLineEdit()
        layout.addWidget(self.name_input)
        
        layout.addWidget(QLabel('Описание:'))
        self.description_input = QTextEdit()
        self.description_input.setMaximumHeight(80)
        layout.addWidget(self.description_input)
        
        layout.addWidget(QLabel('Скидка (%):'))
        self.discount_input = QDoubleSpinBox()
        self.discount_input.setRange(0, 100)
        self.discount_input.setValue(10)
        layout.addWidget(self.discount_input)
        
        layout.addWidget(QLabel('Дата начала:'))
        self.start_date_input = QDateEdit()
        self.start_date_input.setDate(QDate.currentDate())
        self.start_date_input.setCalendarPopup(True)
        layout.addWidget(self.start_date_input)
        
        layout.addWidget(QLabel('Дата окончания:'))
        self.end_date_input = QDateEdit()
        self.end_date_input.setDate(QDate.currentDate().addMonths(1))
        self.end_date_input.setCalendarPopup(True)
        layout.addWidget(self.end_date_input)
        
        buttons_layout = QHBoxLayout()
        
        ok_button = QPushButton('Добавить')
        ok_button.clicked.connect(self.add)
        buttons_layout.addWidget(ok_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def add(self):
        name = self.name_input.text().strip()
        description = self.description_input.toPlainText().strip()
        discount = self.discount_input.value()
        start_date = self.start_date_input.date().toPyDate()
        end_date = self.end_date_input.date().toPyDate()
        
        if not name:
            QMessageBox.warning(self, 'Ошибка', 'Введите название акции')
            return
            
        if self.db.add_promotion(name, description, discount, start_date, end_date):
            QMessageBox.information(self, 'Успех', 'Акция добавлена')
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось добавить акцию')
