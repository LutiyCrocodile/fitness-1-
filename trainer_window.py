from PyQt6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTableWidget, QTableWidgetItem, QTabWidget, 
                             QMessageBox, QDialog, QLineEdit, QDateEdit, QTextEdit, 
                             QDoubleSpinBox, QTimeEdit, QSpinBox)
from PyQt6.QtCore import Qt, pyqtSignal, QDate, QTime
from PyQt6.QtGui import QFont
from datetime import date

class TrainerWindow(QMainWindow):
    closed = pyqtSignal()
    
    def __init__(self, user, db):
        super().__init__()
        self.user = user
        self.db = db
        self.trainer_id = user['userID']
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Фитнес-клуб - Панель тренера')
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
        
        title_label = QLabel('Панель тренера')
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
        
        self.tabs.addTab(self.create_schedule_tab(), 'Расписание')
        self.tabs.addTab(self.create_personal_trainings_tab(), 'Персональные тренировки')
        self.tabs.addTab(self.create_clients_tab(), 'Клиенты')
        
        main_layout.addWidget(self.tabs)
        
        central_widget.setLayout(main_layout)
        
        self.apply_styles()
        
    def create_schedule_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Мое расписание групповых занятий')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        add_class_button = QPushButton('+ Добавить занятие')
        add_class_button.setFixedSize(140, 30)
        add_class_button.clicked.connect(self.add_group_class)
        buttons_layout.addWidget(add_class_button)
        
        edit_class_button = QPushButton('Редактировать')
        edit_class_button.setFixedSize(120, 30)
        edit_class_button.clicked.connect(self.edit_group_class)
        buttons_layout.addWidget(edit_class_button)
        
        delete_class_button = QPushButton('Удалить')
        delete_class_button.setFixedSize(100, 30)
        delete_class_button.clicked.connect(self.delete_group_class)
        buttons_layout.addWidget(delete_class_button)
        
        buttons_layout.addStretch()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_schedule)
        buttons_layout.addWidget(refresh_button)
        
        participants_button = QPushButton('Участники')
        participants_button.setFixedSize(100, 30)
        participants_button.clicked.connect(self.show_participants)
        buttons_layout.addWidget(participants_button)
        
        layout.addLayout(buttons_layout)
        
        self.schedule_table = QTableWidget()
        self.schedule_table.setColumnCount(7)
        self.schedule_table.setHorizontalHeaderLabels(['ID', 'Название', 'Дата', 'Время', 'Зал', 'Участников', 'Статус'])
        self.schedule_table.setColumnHidden(0, True)
        self.schedule_table.horizontalHeader().setStretchLastSection(True)
        self.schedule_table.verticalHeader().setDefaultSectionSize(26)
        self.schedule_table.setAlternatingRowColors(True)
        self.load_schedule()
        layout.addWidget(self.schedule_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_schedule(self):
        schedule = self.db.get_trainer_schedule(self.trainer_id, date.today())
        self.schedule_table.setRowCount(len(schedule))
        
        for row, item in enumerate(schedule):
            self.schedule_table.setItem(row, 0, QTableWidgetItem(str(item[0])))
            self.schedule_table.setItem(row, 1, QTableWidgetItem(str(item[1])))
            self.schedule_table.setItem(row, 2, QTableWidgetItem(str(item[2])))
            self.schedule_table.setItem(row, 3, QTableWidgetItem(f'{item[3]} - {item[4]}'))
            self.schedule_table.setItem(row, 4, QTableWidgetItem(str(item[5])))
            self.schedule_table.setItem(row, 5, QTableWidgetItem(f'{item[6]}/{item[7]}'))
            status = 'Запланировано' if item[6] < item[7] else 'Группа заполнена'
            self.schedule_table.setItem(row, 6, QTableWidgetItem(status))
            
    def show_participants(self):
        selected_row = self.schedule_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите занятие')
            return
            
        class_id = int(self.schedule_table.item(selected_row, 0).text())
        class_name = self.schedule_table.item(selected_row, 1).text()
        
        dialog = ParticipantsDialog(self.db, class_id, class_name, self)
        dialog.exec()
        
    def create_personal_trainings_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Персональные тренировки')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        refresh_button = QPushButton('↻ Обновить')
        refresh_button.setFixedSize(100, 30)
        refresh_button.clicked.connect(self.load_personal_trainings)
        buttons_layout.addWidget(refresh_button)
        
        buttons_layout.addStretch()
        
        edit_button = QPushButton('Редактировать')
        edit_button.setFixedSize(130, 30)
        edit_button.clicked.connect(self.edit_training_log)
        buttons_layout.addWidget(edit_button)
        
        layout.addLayout(buttons_layout)
        
        self.trainings_table = QTableWidget()
        self.trainings_table.setColumnCount(8)
        self.trainings_table.setHorizontalHeaderLabels(['ID', 'Клиент', 'Дата', 'Время', 'Упражнения', 'Заметки', 'Прогресс', 'ID'])
        self.trainings_table.setColumnHidden(0, True)
        self.trainings_table.setColumnHidden(7, True)
        self.trainings_table.horizontalHeader().setStretchLastSection(True)
        self.trainings_table.verticalHeader().setDefaultSectionSize(26)
        self.trainings_table.setAlternatingRowColors(True)
        self.load_personal_trainings()
        layout.addWidget(self.trainings_table)
        
        widget.setLayout(layout)
        return widget
        
    def load_personal_trainings(self):
        trainings = self.db.get_trainer_personal_trainings(self.trainer_id, date.today())
        self.trainings_table.setRowCount(len(trainings))
        
        for row, training in enumerate(trainings):
            self.trainings_table.setItem(row, 0, QTableWidgetItem(str(training[0])))
            self.trainings_table.setItem(row, 1, QTableWidgetItem(str(training[1])))
            self.trainings_table.setItem(row, 2, QTableWidgetItem(str(training[2])))
            self.trainings_table.setItem(row, 3, QTableWidgetItem(f'{training[3]} - {training[4]}'))
            self.trainings_table.setItem(row, 4, QTableWidgetItem(str(training[5]) if training[5] else ''))
            self.trainings_table.setItem(row, 5, QTableWidgetItem(str(training[6]) if training[6] else ''))
            self.trainings_table.setItem(row, 6, QTableWidgetItem(str(training[7]) if training[7] else ''))
            self.trainings_table.setItem(row, 7, QTableWidgetItem(str(training[0])))
            
    def edit_training_log(self):
        selected_row = self.trainings_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите тренировку')
            return
            
        training_id = int(self.trainings_table.item(selected_row, 7).text())
        client_name = self.trainings_table.item(selected_row, 1).text()
        exercises = self.trainings_table.item(selected_row, 4).text()
        notes = self.trainings_table.item(selected_row, 5).text()
        progress = self.trainings_table.item(selected_row, 6).text()
        
        dialog = EditTrainingLogDialog(training_id, client_name, exercises, notes, progress, self.db, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.load_personal_trainings()
            
    def create_clients_tab(self):
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(8)
        
        title = QLabel('Информация о клиентах')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        buttons_layout = QHBoxLayout()
        
        view_button = QPushButton('Просмотр информации')
        view_button.setFixedSize(160, 30)
        view_button.clicked.connect(self.view_client_info)
        buttons_layout.addWidget(view_button)
        
        buttons_layout.addStretch()
        
        add_measurement_button = QPushButton('Добавить замер')
        add_measurement_button.setFixedSize(130, 30)
        add_measurement_button.clicked.connect(self.add_measurement)
        buttons_layout.addWidget(add_measurement_button)
        
        layout.addLayout(buttons_layout)
        
        self.clients_table = QTableWidget()
        self.clients_table.setColumnCount(7)
        self.clients_table.setHorizontalHeaderLabels(['ID', 'ФИО', 'Телефон', 'Email', 'Дата регистрации', 'Статус', 'Окончание'])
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
            
    def view_client_info(self):
        selected_row = self.clients_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите клиента')
            return
            
        client_id = int(self.clients_table.item(selected_row, 0).text())
        
        dialog = ClientInfoDialog(self.db, client_id, self)
        dialog.exec()
        
    def add_measurement(self):
        selected_row = self.clients_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите клиента')
            return
            
        client_id = int(self.clients_table.item(selected_row, 0).text())
        client_name = self.clients_table.item(selected_row, 1).text()
        
        dialog = AddMeasurementDialog(self.db, client_id, client_name, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, 'Успех', 'Замеры добавлены')
    
    def add_group_class(self):
        dialog = AddGroupClassDialog(self.db, self.trainer_id, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, 'Успех', 'Групповое занятие добавлено')
            self.load_schedule()
    
    def edit_group_class(self):
        selected_row = self.schedule_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите занятие')
            return
        
        class_id = int(self.schedule_table.item(selected_row, 0).text())
        class_name = self.schedule_table.item(selected_row, 1).text()
        class_date = self.schedule_table.item(selected_row, 2).text()
        time_range = self.schedule_table.item(selected_row, 3).text()
        hall = self.schedule_table.item(selected_row, 4).text()
        participants = self.schedule_table.item(selected_row, 5).text()
        
        dialog = EditGroupClassDialog(self.db, class_id, class_name, class_date, time_range, hall, participants, self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            QMessageBox.information(self, 'Успех', 'Групповое занятие обновлено')
            self.load_schedule()
    
    def delete_group_class(self):
        selected_row = self.schedule_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите занятие')
            return
        
        class_id = int(self.schedule_table.item(selected_row, 0).text())
        class_name = self.schedule_table.item(selected_row, 1).text()
        
        reply = QMessageBox.question(self, 'Подтверждение', 
                                     f'Вы уверены, что хотите удалить занятие "{class_name}"?',
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            if self.db.delete_group_class(class_id):
                QMessageBox.information(self, 'Успех', 'Групповое занятие удалено')
                self.load_schedule()
            else:
                QMessageBox.warning(self, 'Ошибка', 'Не удалось удалить занятие')
            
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
            QLineEdit, QDateEdit, QTextEdit, QDoubleSpinBox {
                background-color: #FFFFFF;
                border: 1px solid #CED4DA;
                border-radius: 4px;
                padding: 6px;
                color: #495057;
                font-size: 10px;
            }
            QLineEdit:focus, QDateEdit:focus, QTextEdit:focus {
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

class ParticipantsDialog(QDialog):
    def __init__(self, db, class_id, class_name, parent=None):
        super().__init__(parent)
        self.db = db
        self.class_id = class_id
        self.class_name = class_name
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle(f'Участники: {self.class_name}')
        self.setFixedSize(700, 500)
        
        layout = QVBoxLayout()
        
        title = QLabel(f'Участники занятия: {self.class_name}')
        title.setFont(QFont('Segoe UI', 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        mark_button = QPushButton('Отметить посещение')
        mark_button.setFixedSize(180, 40)
        mark_button.clicked.connect(self.mark_attendance)
        layout.addWidget(mark_button)
        
        self.participants_table = QTableWidget()
        self.participants_table.setColumnCount(4)
        self.participants_table.setHorizontalHeaderLabels(['ID', 'ФИО', 'Телефон', 'Присутствовал'])
        self.participants_table.setColumnHidden(0, True)
        self.participants_table.horizontalHeader().setStretchLastSection(True)
        self.load_participants()
        layout.addWidget(self.participants_table)
        
        close_button = QPushButton('Закрыть')
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        self.setLayout(layout)
        
    def load_participants(self):
        participants = self.db.get_class_participants(self.class_id)
        self.participants_table.setRowCount(len(participants))
        
        for row, participant in enumerate(participants):
            self.participants_table.setItem(row, 0, QTableWidgetItem(str(participant[0])))
            self.participants_table.setItem(row, 1, QTableWidgetItem(str(participant[1])))
            self.participants_table.setItem(row, 2, QTableWidgetItem(str(participant[2])))
            self.participants_table.setItem(row, 3, QTableWidgetItem('Да' if participant[3] else 'Нет'))
            
    def mark_attendance(self):
        selected_row = self.participants_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, 'Ошибка', 'Выберите участника')
            return
            
        enrollment_id = int(self.participants_table.item(selected_row, 0).text())
        current_status = self.participants_table.item(selected_row, 3).text() == 'Да'
        
        new_status = not current_status
        
        if self.db.mark_attendance(enrollment_id, new_status):
            QMessageBox.information(self, 'Успех', 'Посещение отмечено')
            self.load_participants()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось отметить посещение')

class EditTrainingLogDialog(QDialog):
    def __init__(self, training_id, client_name, exercises, notes, progress, db, parent=None):
        super().__init__(parent)
        self.training_id = training_id
        self.client_name = client_name
        self.db = db
        self.init_ui(exercises, notes, progress)
        
    def init_ui(self, exercises, notes, progress):
        self.setWindowTitle(f'Журнал тренировки: {self.client_name}')
        self.setFixedSize(600, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        title = QLabel(f'Клиент: {self.client_name}')
        title.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        layout.addWidget(QLabel('Упражнения:'))
        self.exercises_input = QTextEdit()
        self.exercises_input.setPlainText(exercises)
        layout.addWidget(self.exercises_input)
        
        layout.addWidget(QLabel('Заметки:'))
        self.notes_input = QTextEdit()
        self.notes_input.setPlainText(notes)
        layout.addWidget(self.notes_input)
        
        layout.addWidget(QLabel('Показатели прогресса:'))
        self.progress_input = QTextEdit()
        self.progress_input.setPlainText(progress)
        self.progress_input.setMaximumHeight(80)
        layout.addWidget(self.progress_input)
        
        buttons_layout = QHBoxLayout()
        
        save_button = QPushButton('Сохранить')
        save_button.clicked.connect(self.save)
        buttons_layout.addWidget(save_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def save(self):
        exercises = self.exercises_input.toPlainText()
        notes = self.notes_input.toPlainText()
        progress = self.progress_input.toPlainText()
        
        if self.db.update_training_log(self.training_id, exercises, notes, progress):
            QMessageBox.information(self, 'Успех', 'Журнал обновлен')
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось обновить журнал')

class ClientInfoDialog(QDialog):
    def __init__(self, db, client_id, parent=None):
        super().__init__(parent)
        self.db = db
        self.client_id = client_id
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Информация о клиенте')
        self.setFixedSize(600, 500)
        
        layout = QVBoxLayout()
        
        client_info = self.db.get_client_info(self.client_id)
        
        if client_info:
            info_text = f"""ФИО: {client_info[0]}
Телефон: {client_info[1]}
Email: {client_info[2]}
Дата рождения: {client_info[3]}

Цели: {client_info[4] if client_info[4] else 'Не указаны'}

Ограничения: {client_info[5] if client_info[5] else 'Нет'}

Текущий вес: {client_info[6] if client_info[6] else 'Не указан'} кг
Рост: {client_info[7] if client_info[7] else 'Не указан'} см"""
            
            info_label = QLabel(info_text)
            info_label.setFont(QFont('Segoe UI', 11))
            layout.addWidget(info_label)
            
            measurements_label = QLabel('История замеров:')
            measurements_label.setFont(QFont('Segoe UI', 12, QFont.Weight.Bold))
            layout.addWidget(measurements_label)
            
            measurements_table = QTableWidget()
            measurements_table.setColumnCount(6)
            measurements_table.setHorizontalHeaderLabels(['Дата', 'Вес', 'Грудь', 'Талия', 'Бедра', 'Бицепс'])
            measurements_table.horizontalHeader().setStretchLastSection(True)
            
            measurements = self.db.get_client_measurements(self.client_id)
            measurements_table.setRowCount(len(measurements))
            
            for row, measurement in enumerate(measurements):
                measurements_table.setItem(row, 0, QTableWidgetItem(str(measurement[0])))
                measurements_table.setItem(row, 1, QTableWidgetItem(str(measurement[1]) if measurement[1] else ''))
                measurements_table.setItem(row, 2, QTableWidgetItem(str(measurement[2]) if measurement[2] else ''))
                measurements_table.setItem(row, 3, QTableWidgetItem(str(measurement[3]) if measurement[3] else ''))
                measurements_table.setItem(row, 4, QTableWidgetItem(str(measurement[4]) if measurement[4] else ''))
                measurements_table.setItem(row, 5, QTableWidgetItem(str(measurement[5]) if measurement[5] else ''))
                
            layout.addWidget(measurements_table)
        else:
            layout.addWidget(QLabel('Информация о клиенте не найдена'))
        
        close_button = QPushButton('Закрыть')
        close_button.clicked.connect(self.accept)
        layout.addWidget(close_button)
        
        self.setLayout(layout)

class AddMeasurementDialog(QDialog):
    def __init__(self, db, client_id, client_name, parent=None):
        super().__init__(parent)
        self.db = db
        self.client_id = client_id
        self.client_name = client_name
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle(f'Добавить замеры: {self.client_name}')
        self.setFixedSize(400, 500)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        layout.addWidget(QLabel('Дата замера:'))
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        layout.addWidget(self.date_input)
        
        layout.addWidget(QLabel('Вес (кг):'))
        self.weight_input = QDoubleSpinBox()
        self.weight_input.setRange(0, 300)
        self.weight_input.setDecimals(1)
        layout.addWidget(self.weight_input)
        
        layout.addWidget(QLabel('Грудь (см):'))
        self.chest_input = QDoubleSpinBox()
        self.chest_input.setRange(0, 200)
        self.chest_input.setDecimals(1)
        layout.addWidget(self.chest_input)
        
        layout.addWidget(QLabel('Талия (см):'))
        self.waist_input = QDoubleSpinBox()
        self.waist_input.setRange(0, 200)
        self.waist_input.setDecimals(1)
        layout.addWidget(self.waist_input)
        
        layout.addWidget(QLabel('Бедра (см):'))
        self.hips_input = QDoubleSpinBox()
        self.hips_input.setRange(0, 200)
        self.hips_input.setDecimals(1)
        layout.addWidget(self.hips_input)
        
        layout.addWidget(QLabel('Бицепс (см):'))
        self.biceps_input = QDoubleSpinBox()
        self.biceps_input.setRange(0, 100)
        self.biceps_input.setDecimals(1)
        layout.addWidget(self.biceps_input)
        
        layout.addWidget(QLabel('Заметки:'))
        self.notes_input = QTextEdit()
        self.notes_input.setMaximumHeight(80)
        layout.addWidget(self.notes_input)
        
        buttons_layout = QHBoxLayout()
        
        save_button = QPushButton('Сохранить')
        save_button.clicked.connect(self.save)
        buttons_layout.addWidget(save_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def save(self):
        measurement_date = self.date_input.date().toPyDate()
        weight = self.weight_input.value() if self.weight_input.value() > 0 else None
        chest = self.chest_input.value() if self.chest_input.value() > 0 else None
        waist = self.waist_input.value() if self.waist_input.value() > 0 else None
        hips = self.hips_input.value() if self.hips_input.value() > 0 else None
        biceps = self.biceps_input.value() if self.biceps_input.value() > 0 else None
        notes = self.notes_input.toPlainText()
        
        if self.db.add_measurement(self.client_id, measurement_date, weight, chest, waist, hips, biceps, notes):
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось добавить замеры')

class AddGroupClassDialog(QDialog):
    def __init__(self, db, trainer_id, parent=None):
        super().__init__(parent)
        self.db = db
        self.trainer_id = trainer_id
        self.init_ui()
        
    def init_ui(self):
        self.setWindowTitle('Добавить групповое занятие')
        self.setFixedSize(450, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        layout.addWidget(QLabel('Название занятия:'))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText('Например: Йога, Пилатес, Кроссфит')
        layout.addWidget(self.name_input)
        
        layout.addWidget(QLabel('Дата:'))
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        layout.addWidget(self.date_input)
        
        time_layout = QHBoxLayout()
        time_layout.addWidget(QLabel('Время начала:'))
        self.start_time_input = QTimeEdit()
        self.start_time_input.setTime(QTime(9, 0))
        time_layout.addWidget(self.start_time_input)
        
        time_layout.addWidget(QLabel('Время окончания:'))
        self.end_time_input = QTimeEdit()
        self.end_time_input.setTime(QTime(10, 0))
        time_layout.addWidget(self.end_time_input)
        layout.addLayout(time_layout)
        
        layout.addWidget(QLabel('Зал:'))
        self.hall_input = QLineEdit()
        self.hall_input.setPlaceholderText('Например: Зал №1, Студия йоги')
        layout.addWidget(self.hall_input)
        
        layout.addWidget(QLabel('Максимум участников:'))
        self.max_participants_input = QSpinBox()
        self.max_participants_input.setRange(1, 100)
        self.max_participants_input.setValue(15)
        layout.addWidget(self.max_participants_input)
        
        buttons_layout = QHBoxLayout()
        
        save_button = QPushButton('Сохранить')
        save_button.clicked.connect(self.save)
        buttons_layout.addWidget(save_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def save(self):
        class_name = self.name_input.text().strip()
        if not class_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите название занятия')
            return
        
        hall = self.hall_input.text().strip()
        if not hall:
            QMessageBox.warning(self, 'Ошибка', 'Введите название зала')
            return
        
        class_date = self.date_input.date().toPyDate()
        start_time = self.start_time_input.time().toPyTime()
        end_time = self.end_time_input.time().toPyTime()
        max_participants = self.max_participants_input.value()
        
        if end_time <= start_time:
            QMessageBox.warning(self, 'Ошибка', 'Время окончания должно быть позже времени начала')
            return
        
        if self.db.add_group_class(class_name, self.trainer_id, class_date, start_time, end_time, hall, max_participants):
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось добавить групповое занятие')

class EditGroupClassDialog(QDialog):
    def __init__(self, db, class_id, class_name, class_date, time_range, hall, participants, parent=None):
        super().__init__(parent)
        self.db = db
        self.class_id = class_id
        self.init_ui(class_name, class_date, time_range, hall, participants)
        
    def init_ui(self, class_name, class_date, time_range, hall, participants):
        self.setWindowTitle('Редактировать групповое занятие')
        self.setFixedSize(450, 400)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        
        layout.addWidget(QLabel('Название занятия:'))
        self.name_input = QLineEdit()
        self.name_input.setText(class_name)
        layout.addWidget(self.name_input)
        
        layout.addWidget(QLabel('Дата:'))
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.fromString(class_date, 'yyyy-MM-dd'))
        self.date_input.setCalendarPopup(True)
        layout.addWidget(self.date_input)
        
        times = time_range.split(' - ')
        start_time_str = times[0] if len(times) > 0 else '09:00:00'
        end_time_str = times[1] if len(times) > 1 else '10:00:00'
        
        time_layout = QHBoxLayout()
        time_layout.addWidget(QLabel('Время начала:'))
        self.start_time_input = QTimeEdit()
        self.start_time_input.setTime(QTime.fromString(start_time_str, 'HH:mm:ss'))
        time_layout.addWidget(self.start_time_input)
        
        time_layout.addWidget(QLabel('Время окончания:'))
        self.end_time_input = QTimeEdit()
        self.end_time_input.setTime(QTime.fromString(end_time_str, 'HH:mm:ss'))
        time_layout.addWidget(self.end_time_input)
        layout.addLayout(time_layout)
        
        layout.addWidget(QLabel('Зал:'))
        self.hall_input = QLineEdit()
        self.hall_input.setText(hall)
        layout.addWidget(self.hall_input)
        
        max_part = participants.split('/')[1] if '/' in participants else '15'
        layout.addWidget(QLabel('Максимум участников:'))
        self.max_participants_input = QSpinBox()
        self.max_participants_input.setRange(1, 100)
        self.max_participants_input.setValue(int(max_part))
        layout.addWidget(self.max_participants_input)
        
        buttons_layout = QHBoxLayout()
        
        save_button = QPushButton('Сохранить')
        save_button.clicked.connect(self.save)
        buttons_layout.addWidget(save_button)
        
        cancel_button = QPushButton('Отмена')
        cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(cancel_button)
        
        layout.addLayout(buttons_layout)
        
        self.setLayout(layout)
        
    def save(self):
        class_name = self.name_input.text().strip()
        if not class_name:
            QMessageBox.warning(self, 'Ошибка', 'Введите название занятия')
            return
        
        hall = self.hall_input.text().strip()
        if not hall:
            QMessageBox.warning(self, 'Ошибка', 'Введите название зала')
            return
        
        class_date = self.date_input.date().toPyDate()
        start_time = self.start_time_input.time().toPyTime()
        end_time = self.end_time_input.time().toPyTime()
        max_participants = self.max_participants_input.value()
        
        if end_time <= start_time:
            QMessageBox.warning(self, 'Ошибка', 'Время окончания должно быть позже времени начала')
            return
        
        if self.db.update_group_class(self.class_id, class_name, class_date, start_time, end_time, hall, max_participants):
            self.accept()
        else:
            QMessageBox.warning(self, 'Ошибка', 'Не удалось обновить групповое занятие')
