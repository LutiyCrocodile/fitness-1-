from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, 
                             QMessageBox, QDialog, QDateEdit, QTimeEdit, QComboBox, QTextEdit, QFrame)
from PyQt6.QtCore import Qt, pyqtSignal, QDate, QTime
from PyQt6.QtGui import QFont
from datetime import datetime, date, timedelta

class ClientWindow(QMainWindow):
    closed = pyqtSignal()
    
    def __init__(self, user, db):
        super().__init__()
        self.user = user
        self.db = db
        self.client_id = user['userID']
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Фитнес-клуб - Личный кабинет клиента')
        self.setMinimumSize(1200, 1000)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        header = QWidget()
        header.setFixedHeight(80)
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        title_label = QLabel('Личный кабинет клиента')
        title_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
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
        
        self.tabs.addTab(self.create_membership_tab(), 'Абонементы')
        self.tabs.addTab(self.create_schedule_tab(), 'Расписание')
        self.tabs.addTab(self.create_personal_training_tab(), 'Персональные тренировки')
        self.tabs.addTab(self.create_history_tab(), 'История посещений')
        self.tabs.addTab(self.create_measurements_tab(), 'Замеры')
        self.tabs.addTab(self.create_notifications_tab(), 'Уведомления')
        self.tabs.addTab(self.create_complaints_tab(), 'Обратная связь')
        
        main_layout.addWidget(self.tabs)
        
        central_widget.setLayout(main_layout)
        
        self.apply_styles()
        
    def create_membership_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Мои абонементы')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        active_membership = self.db.get_active_membership(self.client_id)
        
        if active_membership:
            info_frame = QFrame()
            info_layout = QVBoxLayout()
            info_layout.setSpacing(10)
            
            type_label = QLabel(f'Тип: {active_membership[1]}')
            type_label.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
            info_layout.addWidget(type_label)
            
            dates_label = QLabel(f'Период: {active_membership[2]} - {active_membership[3]}')
            dates_label.setFont(QFont('Segoe UI', 11))
            info_layout.addWidget(dates_label)
            
            visits_label = QLabel(f'Посещений: {active_membership[5]} из {active_membership[4]}')
            visits_label.setFont(QFont('Segoe UI', 11))
            info_layout.addWidget(visits_label)
            
            zones_label = QLabel(f'Зоны: {active_membership[6]}')
            zones_label.setFont(QFont('Segoe UI', 11))
            info_layout.addWidget(zones_label)
            
            status_label = QLabel(f'Статус: {active_membership[7]}')
            status_label.setFont(QFont('Segoe UI', 11, QFont.Weight.Bold))
            info_layout.addWidget(status_label)
            
            info_frame.setLayout(info_layout)
            layout.addWidget(info_frame)
        else:
            no_membership_label = QLabel('У вас нет активного абонемента')
            no_membership_label.setFont(QFont('Segoe UI', 12))
            layout.addWidget(no_membership_label)
        
        layout.addSpacing(20)
        
        history_label = QLabel('История абонементов')
        history_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(history_label)
        
        self.membership_table = QTableWidget()
        self.membership_table.setColumnCount(6)
        self.membership_table.setHorizontalHeaderLabels(['Тип', 'Начало', 'Конец', 'Посещений', 'Зоны', 'Статус'])
        self.membership_table.horizontalHeader().setStretchLastSection(True)
        self.membership_table.horizontalHeader().setSectionResizeMode(0, self.membership_table.horizontalHeader().ResizeMode.Stretch)
        self.membership_table.horizontalHeader().setSectionResizeMode(4, self.membership_table.horizontalHeader().ResizeMode.Stretch)
        self.membership_table.verticalHeader().setDefaultSectionSize(26)
        self.membership_table.setAlternatingRowColors(True)
        self.membership_table.setMinimumHeight(200)
        self.load_memberships()
        layout.addWidget(self.membership_table)
        
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
        
    def load_memberships(self):
        memberships = self.db.get_client_memberships(self.client_id)
        self.membership_table.setRowCount(len(memberships))
        
        for row, membership in enumerate(memberships):
            self.membership_table.setItem(row, 0, QTableWidgetItem(str(membership[1])))
            self.membership_table.setItem(row, 1, QTableWidgetItem(str(membership[2])))
            self.membership_table.setItem(row, 2, QTableWidgetItem(str(membership[3])))
            self.membership_table.setItem(row, 3, QTableWidgetItem(f'{membership[5]}/{membership[4]}'))
            self.membership_table.setItem(row, 4, QTableWidgetItem(str(membership[6])))
            self.membership_table.setItem(row, 5, QTableWidgetItem(str(membership[7])))
            
    def create_schedule_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Расписание групповых занятий')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_group_classes)
        buttons_layout.addWidget(refresh_button)
        
        buttons_layout.addStretch()
        
        enroll_button = QPushButton('Записаться')
        enroll_button.setFixedSize(100, 30)
        enroll_button.clicked.connect(self.enroll_in_class)
        buttons_layout.addWidget(enroll_button)
        
        cancel_button = QPushButton('Отменить запись')
        cancel_button.setFixedSize(130, 30)
        cancel_button.clicked.connect(self.cancel_class_enrollment)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(8)
        self.schedule_table.setHorizontalHeaderLabels(['ID', 'Название', 'Тренер', 'Дата', 'Время', 'Зал', 'Мест', 'Статус'])
        self.schedule_table.setColumnHidden(0, True)
        self.schedule_table.horizontalHeader().setStretchLastSection(True)
        self.schedule_table.horizontalHeader().setSectionResizeMode(1, self.schedule_table.horizontalHeader().ResizeMode.Stretch)
        self.schedule_table.horizontalHeader().setSectionResizeMode(2, self.schedule_table.horizontalHeader().ResizeMode.Stretch)
        self.schedule_table.verticalHeader().setDefaultSectionSize(26)
        self.schedule_table.setAlternatingRowColors(True)
        self.schedule_table.setMinimumHeight(300)
        self.load_group_classes()
        layout.addWidget(self.schedule_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_group_classes(self):
        classes = self.db.get_group_classes(date.today())
        self.schedule_table.setRowCount(len(classes))
        
        for row, cls in enumerate(classes):
            self.schedule_table.setItem(row, 0, QTableWidgetItem(str(cls[0])))
            self.schedule_table.setItem(row, 1, QTableWidgetItem(str(cls[1])))
            self.schedule_table.setItem(row, 2, QTableWidgetItem(str(cls[2])))
            self.schedule_table.setItem(row, 3, QTableWidgetItem(str(cls[3])))
            self.schedule_table.setItem(row, 4, QTableWidgetItem(f'{cls[4]} - {cls[5]}'))
            self.schedule_table.setItem(row, 5, QTableWidgetItem(str(cls[6])))
            self.schedule_table.setItem(row, 6, QTableWidgetItem(f'{cls[8]}/{cls[7]}'))
            
            self.db.cursor.execute(
                "SELECT COUNT(*) FROM ClassEnrollments WHERE classID = %s AND clientID = %s",
                (cls[0], self.client_id)
            )
            enrolled_count = self.db.cursor.fetchone()
            status = 'Записан' if (enrolled_count and enrolled_count[0] > 0) else str(cls[9])
            self.schedule_table.setItem(row, 7, QTableWidgetItem(status))
            
    def enroll_in_class(self):
        selected_row = self.schedule_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите занятие')
            return
            
        class_id = int(self.schedule_table.item(selected_row, 0).text())
        
        if self.db.enroll_in_class(class_id, self.client_id):
            QMessageBox.information(self, 'Успех', 'Вы успешно записались на занятие')
            self.load_group_classes()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось записаться на занятие. Возможно, группа заполнена.')
            
    def cancel_class_enrollment(self):
        selected_row = self.schedule_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите занятие')
            return
            
        class_id = int(self.schedule_table.item(selected_row, 0).text())
        
        if self.db.cancel_enrollment(class_id, self.client_id):
            QMessageBox.information(self, 'Успех', 'Запись отменена')
            self.load_group_classes()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось отменить запись')
            
    def create_personal_training_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Персональные тренировки')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        book_button = QPushButton('Забронировать')
        book_button.setFixedSize(130, 30)
        book_button.clicked.connect(self.book_training)
        buttons_layout.addWidget(book_button)
        
        buttons_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_personal_trainings)
        buttons_layout.addWidget(refresh_button)
        
        layout.addLayout(buttons_layout)
        
        self.personal_training_table = QTableWidget()
        self.personal_training_table.setColumnCount(7)
        self.personal_training_table.setHorizontalHeaderLabels(['Тренер', 'Дата', 'Время', 'Упражнения', 'Заметки', 'Прогресс', 'ID'])
        self.personal_training_table.setColumnHidden(6, True)
        self.personal_training_table.horizontalHeader().setStretchLastSection(True)
        self.personal_training_table.horizontalHeader().setSectionResizeMode(0, self.personal_training_table.horizontalHeader().ResizeMode.Stretch)
        self.personal_training_table.verticalHeader().setDefaultSectionSize(26)
        self.personal_training_table.setAlternatingRowColors(True)
        self.personal_training_table.setMinimumHeight(300)
        self.load_personal_trainings()
        layout.addWidget(self.personal_training_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_personal_trainings(self):
        trainings = self.db.get_client_personal_trainings(self.client_id)
        self.personal_training_table.setRowCount(len(trainings))
        
        for row, training in enumerate(trainings):
            self.personal_training_table.setItem(row, 0, QTableWidgetItem(str(training[1])))
            self.personal_training_table.setItem(row, 1, QTableWidgetItem(str(training[2])))
            self.personal_training_table.setItem(row, 2, QTableWidgetItem(f'{training[3]} - {training[4]}'))
            self.personal_training_table.setItem(row, 3, QTableWidgetItem(str(training[5]) if training[5] else ''))
            self.personal_training_table.setItem(row, 4, QTableWidgetItem(str(training[6]) if training[6] else ''))
            self.personal_training_table.setItem(row, 5, QTableWidgetItem(str(training[7]) if training[7] else ''))
            self.personal_training_table.setItem(row, 6, QTableWidgetItem(str(training[0])))
            
    def book_training(self):
        dialog = BookTrainingDialog(self.db, self.client_id, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_personal_trainings()
            
    def create_history_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('История посещений')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        self.visits_table = QTableWidget()
        self.visits_table.setColumnCount(4)
        self.visits_table.setHorizontalHeaderLabels(['Дата', 'Вход', 'Выход', 'Зона'])
        self.visits_table.horizontalHeader().setStretchLastSection(True)
        self.visits_table.horizontalHeader().setSectionResizeMode(3, self.visits_table.horizontalHeader().ResizeMode.Stretch)
        self.visits_table.verticalHeader().setDefaultSectionSize(26)
        self.visits_table.setAlternatingRowColors(True)
        self.visits_table.setMinimumHeight(300)
        self.load_visits()
        layout.addWidget(self.visits_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_visits(self):
        visits = self.db.get_client_visits(self.client_id)
        self.visits_table.setRowCount(len(visits))
        
        for row, visit in enumerate(visits):
            self.visits_table.setItem(row, 0, QTableWidgetItem(str(visit[0])))
            self.visits_table.setItem(row, 1, QTableWidgetItem(str(visit[1])))
            self.visits_table.setItem(row, 2, QTableWidgetItem(str(visit[2]) if visit[2] else ''))
            self.visits_table.setItem(row, 3, QTableWidgetItem(str(visit[3])))
            
    def create_measurements_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Антропометрические показатели')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        self.measurements_table = QTableWidget()
        self.measurements_table.setColumnCount(7)
        self.measurements_table.setHorizontalHeaderLabels(['Дата', 'Вес', 'Грудь', 'Талия', 'Бедра', 'Бицепс', 'Заметки'])
        self.measurements_table.horizontalHeader().setStretchLastSection(True)
        self.measurements_table.verticalHeader().setDefaultSectionSize(26)
        self.measurements_table.setAlternatingRowColors(True)
        self.measurements_table.setMinimumHeight(250)
        self.load_measurements()
        layout.addWidget(self.measurements_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_measurements(self):
        measurements = self.db.get_client_measurements(self.client_id)
        self.measurements_table.setRowCount(len(measurements))
        
        for row, measurement in enumerate(measurements):
            self.measurements_table.setItem(row, 0, QTableWidgetItem(str(measurement[0])))
            self.measurements_table.setItem(row, 1, QTableWidgetItem(str(measurement[1]) if measurement[1] else ''))
            self.measurements_table.setItem(row, 2, QTableWidgetItem(str(measurement[2]) if measurement[2] else ''))
            self.measurements_table.setItem(row, 3, QTableWidgetItem(str(measurement[3]) if measurement[3] else ''))
            self.measurements_table.setItem(row, 4, QTableWidgetItem(str(measurement[4]) if measurement[4] else ''))
            self.measurements_table.setItem(row, 5, QTableWidgetItem(str(measurement[5]) if measurement[5] else ''))
            self.measurements_table.setItem(row, 6, QTableWidgetItem(str(measurement[6]) if measurement[6] else ''))
            
    def create_notifications_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Уведомления')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        self.notifications_table = QTableWidget()
        self.notifications_table.setColumnCount(4)
        self.notifications_table.setHorizontalHeaderLabels(['ID', 'Сообщение', 'Дата', 'Прочитано'])
        self.notifications_table.setColumnHidden(0, True)
        self.notifications_table.horizontalHeader().setStretchLastSection(True)
        self.notifications_table.horizontalHeader().setSectionResizeMode(1, self.notifications_table.horizontalHeader().ResizeMode.Stretch)
        self.notifications_table.verticalHeader().setDefaultSectionSize(26)
        self.notifications_table.setAlternatingRowColors(True)
        self.notifications_table.setMinimumHeight(250)
        self.load_notifications()
        layout.addWidget(self.notifications_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_notifications(self):
        notifications = self.db.get_client_notifications(self.client_id)
        self.notifications_table.setRowCount(len(notifications))
        
        for row, notification in enumerate(notifications):
            self.notifications_table.setItem(row, 0, QTableWidgetItem(str(notification[0])))
            self.notifications_table.setItem(row, 1, QTableWidgetItem(str(notification[1])))
            self.notifications_table.setItem(row, 2, QTableWidgetItem(str(notification[2])))
            self.notifications_table.setItem(row, 3, QTableWidgetItem('Да' if notification[3] else 'Нет'))
            
    def create_complaints_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Обратная связь')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        submit_button = QPushButton('Отправить жалобу/пожелание')
        submit_button.setFixedSize(220, 30)
        submit_button.clicked.connect(self.submit_complaint)
        layout.addWidget(submit_button)
        
        widget.setLayout(layout)
        return widget
        
    def submit_complaint(self):
        dialog = ComplaintDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            complaint_text = dialog.get_complaint_text()
            if self.db.submit_complaint(self.client_id, complaint_text):
                QMessageBox.information(self, 'Успех', 'Ваше обращение отправлено')
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось отправить обращение')
                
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
            QFrame {
                background-color: #FFFFFF;
                border-radius: 8px;
                padding: 15px;
                border: 1px solid #DEE2E6;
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

class BookTrainingDialog(QDialog):
    def __init__(self, db, client_id, parent=None):
        super().__init__(parent)
        self.db = db
        self.client_id = client_id
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Забронировать персональную тренировку')
        self.setFixedSize(500, 450)
        
        layout = QVBoxLayout()
        layout.setSpacing(5)
        
        trainer_label = QLabel('Выберите тренера:')
        trainer_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(trainer_label)
        
        self.trainer_combo = QComboBox()
        trainers = self.db.get_trainers()
        for trainer in trainers:
            self.trainer_combo.addItem(f'{trainer[1]} ({trainer[2]})', trainer[0])
        layout.addWidget(self.trainer_combo)
        
        date_label = QLabel('Дата:')
        date_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(date_label)
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        layout.addWidget(self.date_edit)
        
        start_time_label = QLabel('Время начала:')
        start_time_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(start_time_label)
        
        self.start_time_edit = QTimeEdit()
        self.start_time_edit.setTime(QTime(10, 0))
        layout.addWidget(self.start_time_edit)
        
        end_time_label = QLabel('Время окончания:')
        end_time_label.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(end_time_label)
        
        self.end_time_edit = QTimeEdit()
        self.end_time_edit.setTime(QTime(11, 0))
        layout.addWidget(self.end_time_edit)
        
        buttons_layout = QHBoxLayout()
        
        ok_button = QPushButton('Забронировать')
        ok_button.clicked.connect(self.book)
        buttons_layout.addWidget(ok_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def book(self):
        trainer_id = self.trainer_combo.currentData()
        training_date = self.date_edit.date().toPyDate()
        start_time = self.start_time_edit.time().toPyTime()
        end_time = self.end_time_edit.time().toPyTime()
        
        if self.db.book_personal_training(self.client_id, trainer_id, training_date, start_time, end_time):
            QMessageBox.information(self, 'Успех', 'Тренировка забронирована')
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось забронировать тренировку')

class ComplaintDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Отправить обращение')
        self.setFixedSize(500, 300)
        
        layout = QVBoxLayout()
        
        label = QLabel('Опишите вашу жалобу или пожелание:')
        layout.addWidget(label)
        
        self.text_edit = QTextEdit()
        layout.addWidget(self.text_edit)
        
        buttons_layout = QHBoxLayout()
        
        ok_button = QPushButton('Отправить')
        ok_button.clicked.connect(self.accept)
        buttons_layout.addWidget(ok_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def get_complaint_text(self):
        return self.text_edit.toPlainText()
