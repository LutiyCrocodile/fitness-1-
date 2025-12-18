from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, 
                             QMessageBox, QDateEdit, QFrame, QGridLayout, QScrollArea)
from PyQt6.QtCore import Qt, pyqtSignal, QDate
from PyQt6.QtGui import QFont
from datetime import date

class DirectorWindow(QMainWindow):
    closed = pyqtSignal()
    
    def __init__(self, user, db):
        super().__init__()
        self.user = user
        self.db = db
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Директор - Панель управления')
        self.setMinimumSize(1000, 650)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header = QWidget()
        header.setFixedHeight(60)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        title_label = QLabel('Панель директора')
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
        
        self.tabs.addTab(self.create_overview_tab(), 'Обзор')
        self.tabs.addTab(self.create_clients_tab(), 'Клиенты')
        self.tabs.addTab(self.create_staff_tab(), 'Персонал')
        self.tabs.addTab(self.create_reports_tab(), 'Финансы')
        
        main_layout.addWidget(self.tabs)
        
        central_widget.setLayout(main_layout)
        
        self.apply_styles()
        
    def create_overview_tab(self):
        widget = QWidget()
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        stats_grid = QGridLayout()
        stats_grid.setSpacing(10)
        
        active_clients_count = self.db.get_active_clients_count()
        active_frame = self.create_stat_card('Активные клиенты', str(active_clients_count))
        stats_grid.addWidget(active_frame, 0, 0)
        
        monthly_revenue = self.db.get_total_revenue(date.today().replace(day=1), date.today())
        revenue_frame = self.create_stat_card('Выручка (месяц)', f'{monthly_revenue:.0f} ₽')
        stats_grid.addWidget(revenue_frame, 0, 1)
        
        total_clients = len(self.db.get_all_clients())
        clients_frame = self.create_stat_card('Всего клиентов', str(total_clients))
        stats_grid.addWidget(clients_frame, 0, 2)
        
        main_layout.addLayout(stats_grid)
        
        info_label = QLabel('Быстрый доступ к ключевым показателям')
        info_label.setFont(QFont('Segoe UI', 9))
        info_label.setStyleSheet('color: #666666;')
        main_layout.addWidget(info_label)
        
        refresh_btn = QPushButton('Обновить данные')
        refresh_btn.setFixedSize(140, 32)
        refresh_btn.clicked.connect(self.refresh_overview)
        main_layout.addWidget(refresh_btn)
        
        main_layout.addStretch()
        
        widget.setLayout(main_layout)
        return widget
    
    def create_stat_card(self, title, value):
        frame = QFrame()
        frame.setObjectName('statCard')
        layout = QVBoxLayout()
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(5)
        
        title_label = QLabel(title)
        title_label.setFont(QFont('Segoe UI', 9))
        title_label.setStyleSheet('color: #666666;')
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setFont(QFont('Segoe UI', 18, QFont.Weight.Bold))
        layout.addWidget(value_label)
        
        frame.setLayout(layout)
        return frame
        
    def refresh_overview(self):
        self.tabs.setCurrentIndex(0)
        self.tabs.removeTab(0)
        self.tabs.insertTab(0, self.create_overview_tab(), 'Обзор')
        self.tabs.setCurrentIndex(0)
        
    def create_reports_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Финансовый отчет')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        date_layout = QHBoxLayout()
        date_layout.setSpacing(8)
        
        date_layout.addWidget(QLabel('Период:'))
        self.report_start_date = QDateEdit()
        self.report_start_date.setDate(QDate.currentDate().addMonths(-1))
        self.report_start_date.setCalendarPopup(True)
        self.report_start_date.setFixedWidth(120)
        date_layout.addWidget(self.report_start_date)
        
        date_layout.addWidget(QLabel('—'))
        self.report_end_date = QDateEdit()
        self.report_end_date.setDate(QDate.currentDate())
        self.report_end_date.setCalendarPopup(True)
        self.report_end_date.setFixedWidth(120)
        date_layout.addWidget(self.report_end_date)
        
        generate_button = QPushButton('Показать')
        generate_button.setFixedSize(100, 30)
        generate_button.clicked.connect(self.generate_report)
        date_layout.addWidget(generate_button)
        
        date_layout.addStretch()
        
        layout.addLayout(date_layout)
        
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(3)
        self.report_table.setHorizontalHeaderLabels(['Тип абонемента', 'Продано', 'Сумма'])
        self.report_table.horizontalHeader().setStretchLastSection(True)
        self.report_table.verticalHeader().setDefaultSectionSize(28)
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
        
    def create_clients_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        header_layout = QHBoxLayout()
        
        title = QLabel('Клиенты')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_clients)
        header_layout.addWidget(refresh_button)
        
        delete_button = QPushButton('✕ Удалить')
        delete_button.setFixedSize(90, 30)
        delete_button.clicked.connect(self.delete_client)
        header_layout.addWidget(delete_button)
        
        layout.addLayout(header_layout)
        
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(6)
        self.clients_table.setHorizontalHeaderLabels(['ID', 'ФИО', 'Телефон', 'Email', 'Регистрация', 'Абонемент'])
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
            status = str(client[5]) if client[5] else 'Нет'
            self.clients_table.setItem(row, 5, QTableWidgetItem(status))
            
    def create_staff_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        header_layout = QHBoxLayout()
        
        title = QLabel('Персонал')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_staff)
        header_layout.addWidget(refresh_button)
        
        layout.addLayout(header_layout)
        
        self.staff_table = QTableWidget()
        self.staff_table.setColumnCount(4)
        self.staff_table.setHorizontalHeaderLabels(['ID', 'ФИО', 'Должность', 'Контакты'])
        self.staff_table.setColumnHidden(0, True)
        self.staff_table.horizontalHeader().setStretchLastSection(True)
        self.staff_table.horizontalHeader().setSectionResizeMode(1, self.staff_table.horizontalHeader().ResizeMode.Stretch)
        self.staff_table.verticalHeader().setDefaultSectionSize(26)
        self.staff_table.setAlternatingRowColors(True)
        self.load_staff()
        layout.addWidget(self.staff_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_staff(self):
        query = "SELECT userID, fio, userType, phone, email FROM Users WHERE userType != 'Клиент' ORDER BY userType, fio"
        self.db.cursor.execute(query)
        staff = self.db.cursor.fetchall()
        
        self.staff_table.setRowCount(len(staff))
        
        for row, employee in enumerate(staff):
            self.staff_table.setItem(row, 0, QTableWidgetItem(str(employee[0])))
            self.staff_table.setItem(row, 1, QTableWidgetItem(str(employee[1])))
            self.staff_table.setItem(row, 2, QTableWidgetItem(str(employee[2])))
            contacts = f'{employee[3]}, {employee[4]}'
            self.staff_table.setItem(row, 3, QTableWidgetItem(contacts))
    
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
            QFrame#statCard {
                background-color: #FFFFFF;
                border-radius: 8px;
                border: 1px solid #DEE2E6;
                padding: 12px;
            }
            QDateEdit {
                background-color: #FFFFFF;
                border: 1px solid #CED4DA;
                border-radius: 4px;
                padding: 6px;
                color: #495057;
                font-size: 10px;
            }
            QDateEdit:focus {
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
