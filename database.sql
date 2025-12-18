DROP DATABASE IF EXISTS fitness;
CREATE DATABASE fitness CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fitness;

CREATE TABLE Users (
    userID INT PRIMARY KEY AUTO_INCREMENT,
    fio VARCHAR(255) NOT NULL,
    phone VARCHAR(20) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    login VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    userType ENUM('Директор', 'Администратор', 'Тренер', 'Клиент') NOT NULL,
    specialization VARCHAR(255),
    birthDate DATE NOT NULL,
    INDEX idx_login (login),
    INDEX idx_userType (userType)
);

CREATE TABLE Clients (
    clientID INT PRIMARY KEY,
    goals TEXT,
    limitations TEXT,
    weight DECIMAL(5,2),
    height DECIMAL(5,2),
    registrationDate DATE NOT NULL,
    FOREIGN KEY (clientID) REFERENCES Users(userID) ON DELETE CASCADE
);

CREATE TABLE Memberships (
    membershipID INT PRIMARY KEY AUTO_INCREMENT,
    clientID INT NOT NULL,
    membershipType VARCHAR(100) NOT NULL,
    startDate DATE NOT NULL,
    endDate DATE NOT NULL,
    visitsTotal INT NOT NULL,
    visitsUsed INT DEFAULT 0,
    zones VARCHAR(255) NOT NULL,
    membershipStatus ENUM('Активен', 'Завершен', 'Заблокирован') NOT NULL,
    cost DECIMAL(10,2) NOT NULL,
    adminID INT NOT NULL,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    FOREIGN KEY (adminID) REFERENCES Users(userID),
    INDEX idx_clientID (clientID),
    INDEX idx_status (membershipStatus)
);

CREATE TABLE Visits (
    visitID INT PRIMARY KEY AUTO_INCREMENT,
    clientID INT NOT NULL,
    visitDate DATE NOT NULL,
    checkInTime TIME NOT NULL,
    checkOutTime TIME,
    zone VARCHAR(100) NOT NULL,
    membershipID INT NOT NULL,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    FOREIGN KEY (membershipID) REFERENCES Memberships(membershipID),
    INDEX idx_clientID (clientID),
    INDEX idx_visitDate (visitDate)
);

CREATE TABLE GroupClasses (
    classID INT PRIMARY KEY AUTO_INCREMENT,
    className VARCHAR(255) NOT NULL,
    trainerID INT NOT NULL,
    classDate DATE NOT NULL,
    startTime TIME NOT NULL,
    endTime TIME NOT NULL,
    hall VARCHAR(100) NOT NULL,
    maxParticipants INT NOT NULL,
    enrolledParticipants INT DEFAULT 0,
    classStatus ENUM('Запланировано', 'Группа заполнена', 'Отменено', 'Завершено') NOT NULL,
    FOREIGN KEY (trainerID) REFERENCES Users(userID),
    INDEX idx_trainerID (trainerID),
    INDEX idx_classDate (classDate)
);

CREATE TABLE ClassEnrollments (
    enrollmentID INT PRIMARY KEY AUTO_INCREMENT,
    classID INT NOT NULL,
    clientID INT NOT NULL,
    enrollmentDate DATETIME NOT NULL,
    attended BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (classID) REFERENCES GroupClasses(classID) ON DELETE CASCADE,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    UNIQUE KEY unique_enrollment (classID, clientID),
    INDEX idx_classID (classID),
    INDEX idx_clientID (clientID)
);

CREATE TABLE PersonalTraining (
    trainingID INT PRIMARY KEY AUTO_INCREMENT,
    clientID INT NOT NULL,
    trainerID INT NOT NULL,
    trainingDate DATE NOT NULL,
    startTime TIME NOT NULL,
    endTime TIME NOT NULL,
    exercises TEXT,
    notes TEXT,
    progressMetrics TEXT,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    FOREIGN KEY (trainerID) REFERENCES Users(userID),
    INDEX idx_clientID (clientID),
    INDEX idx_trainerID (trainerID),
    INDEX idx_trainingDate (trainingDate)
);

CREATE TABLE Measurements (
    measurementID INT PRIMARY KEY AUTO_INCREMENT,
    clientID INT NOT NULL,
    measurementDate DATE NOT NULL,
    weight DECIMAL(5,2),
    chest DECIMAL(5,2),
    waist DECIMAL(5,2),
    hips DECIMAL(5,2),
    biceps DECIMAL(5,2),
    notes TEXT,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    INDEX idx_clientID (clientID),
    INDEX idx_measurementDate (measurementDate)
);

CREATE TABLE Complaints (
    complaintID INT PRIMARY KEY AUTO_INCREMENT,
    clientID INT NOT NULL,
    complaintDate DATETIME NOT NULL,
    complaintText TEXT NOT NULL,
    status ENUM('Новая', 'В обработке', 'Решена') DEFAULT 'Новая',
    adminID INT,
    response TEXT,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    FOREIGN KEY (adminID) REFERENCES Users(userID),
    INDEX idx_clientID (clientID),
    INDEX idx_status (status)
);

CREATE TABLE Promotions (
    promotionID INT PRIMARY KEY AUTO_INCREMENT,
    promotionName VARCHAR(255) NOT NULL,
    description TEXT,
    discountPercent DECIMAL(5,2),
    startDate DATE NOT NULL,
    endDate DATE NOT NULL,
    isActive BOOLEAN DEFAULT TRUE,
    INDEX idx_isActive (isActive)
);

CREATE TABLE Notifications (
    notificationID INT PRIMARY KEY AUTO_INCREMENT,
    clientID INT NOT NULL,
    notificationText TEXT NOT NULL,
    notificationDate DATETIME NOT NULL,
    isRead BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (clientID) REFERENCES Clients(clientID) ON DELETE CASCADE,
    INDEX idx_clientID (clientID),
    INDEX idx_isRead (isRead)
);

INSERT INTO Users (userID, fio, phone, email, login, password, userType, specialization, birthDate) VALUES
(1, 'Сидорова Марина Петровна', '89219014567', 'director@fitness.ru', 'director1', 'pass1', 'Директор', NULL, '1980-05-15'),
(2, 'Романова Анна Сергеевна', '89210125678', 'admin1@fitness.ru', 'admin1', 'pass2', 'Администратор', NULL, '1992-08-22'),
(4, 'Яковлева Елена Викторовна', '89211236789', 'admin2@fitness.ru', 'admin2', 'pass3', 'Администратор', NULL, '1988-11-10'),
(7, 'Петров Дмитрий Александрович', '89212347890', 'petrov@fitness.ru', 'trainer1', 'pass4', 'Тренер', 'Силовые тренировки', '1985-03-18'),
(9, 'Смирнова Ольга Игоревна', '89213458901', 'smirnova@fitness.ru', 'trainer2', 'pass5', 'Тренер', 'Йога, Пилатес', '1990-07-25'),
(11, 'Козлов Сергей Николаевич', '89214569012', 'kozlov@fitness.ru', 'trainer3', 'pass6', 'Тренер', 'Плавание', '1987-12-05'),
(16, 'Федорова Екатерина Дмитриевна', '89161112236', 'fedorova@mail.ru', 'client1', 'pass7', 'Клиент', NULL, '1995-04-12'),
(21, 'Михайлов Алексей Владимирович', '89162223347', 'mikhailov@gmail.com', 'client2', 'pass8', 'Клиент', NULL, '1988-09-30'),
(26, 'Новикова Ирина Сергеевна', '89163334458', 'novikova@yandex.ru', 'client3', 'pass9', 'Клиент', NULL, '1992-06-18'),
(30, 'Соколов Игорь Петрович', '89164445569', 'sokolov@mail.ru', 'client4', 'pass10', 'Клиент', NULL, '1983-02-28'),
(34, 'Павлова Мария Александровна', '89165556670', 'pavlova@gmail.com', 'client5', 'pass11', 'Клиент', NULL, '1997-11-07');

INSERT INTO Clients (clientID, goals, limitations, weight, height, registrationDate) VALUES
(16, 'Похудение, улучшение выносливости', 'Проблемы со спиной', 65.5, 168.0, '2024-05-15'),
(21, 'Набор мышечной массы', 'Нет', 78.0, 180.0, '2024-05-20'),
(26, 'Поддержание формы, гибкость', 'Нет', 58.0, 165.0, '2023-12-10'),
(30, 'Снижение веса', 'Гипертония', 95.0, 175.0, '2024-06-10'),
(34, 'Общая физическая подготовка', 'Нет', 62.0, 170.0, '2024-05-25');

INSERT INTO Memberships (membershipID, clientID, membershipType, startDate, endDate, visitsTotal, visitsUsed, zones, membershipStatus, cost, adminID) VALUES
(1, 16, 'Месячный безлимит', '2024-06-01', '2024-06-30', 999, 42, 'Зал, Бассейн, Групповые', 'Активен', 5000.00, 2),
(2, 21, '12 посещений', '2024-06-05', '2024-09-05', 12, 8, 'Зал', 'Активен', 4000.00, 2),
(3, 26, 'Годовой VIP', '2024-01-10', '2025-01-10', 999, 156, 'Все зоны', 'Активен', 45000.00, 4),
(4, 30, 'Разовое посещение', '2024-06-15', '2024-06-15', 1, 1, 'Зал', 'Завершен', 500.00, 2),
(5, 34, 'Квартальный', '2024-06-01', '2024-08-31', 999, 15, 'Зал, Групповые', 'Активен', 12000.00, 4);

INSERT INTO Visits (visitID, clientID, visitDate, checkInTime, checkOutTime, zone, membershipID) VALUES
(1, 16, '2024-06-15', '08:30', '10:15', 'Тренажерный зал', 1),
(2, 21, '2024-06-15', '09:00', '10:30', 'Тренажерный зал', 2),
(3, 26, '2024-06-15', '07:00', '08:30', 'Бассейн', 3),
(4, 16, '2024-06-15', '18:00', '19:45', 'Групповое занятие', 1),
(5, 34, '2024-06-15', '19:00', '20:30', 'Групповое занятие', 5);

INSERT INTO GroupClasses (classID, className, trainerID, classDate, startTime, endTime, hall, maxParticipants, enrolledParticipants, classStatus) VALUES
(1, 'Йога для начинающих', 9, '2024-06-16', '10:00', '11:00', 'Зал 2', 15, 12, 'Запланировано'),
(2, 'Силовая аэробика', 7, '2024-06-16', '18:00', '19:00', 'Зал 1', 20, 18, 'Запланировано'),
(3, 'Пилатес', 9, '2024-06-17', '11:00', '12:00', 'Зал 2', 12, 12, 'Группа заполнена'),
(4, 'Аквааэробика', 11, '2024-06-17', '15:00', '16:00', 'Бассейн', 10, 7, 'Запланировано'),
(5, 'Бокс', 7, '2024-06-18', '19:00', '20:30', 'Зал 3', 8, 5, 'Запланировано');

INSERT INTO ClassEnrollments (classID, clientID, enrollmentDate, attended) VALUES
(1, 16, '2024-06-10 14:30:00', FALSE),
(1, 26, '2024-06-11 09:15:00', FALSE),
(1, 34, '2024-06-12 16:45:00', FALSE),
(2, 21, '2024-06-10 18:20:00', FALSE),
(2, 16, '2024-06-13 12:00:00', FALSE),
(3, 26, '2024-06-14 10:30:00', FALSE),
(4, 16, '2024-06-15 11:00:00', FALSE),
(5, 21, '2024-06-14 15:30:00', FALSE);

INSERT INTO PersonalTraining (trainingID, clientID, trainerID, trainingDate, startTime, endTime, exercises, notes, progressMetrics) VALUES
(1, 26, 7, '2024-06-14', '16:00', '17:00', 'Жим лежа, Приседания, Тяга блока', 'Хорошая техника', 'Жим 80кг x 8'),
(2, 16, 9, '2024-06-13', '10:00', '11:00', 'Асаны йоги, Растяжка', 'Улучшилась гибкость', NULL),
(3, 21, 7, '2024-06-12', '14:00', '15:00', 'Становая тяга, Жим гантелей', 'Нужно работать над техникой', 'Становая 60кг x 6');

INSERT INTO Measurements (clientID, measurementDate, weight, chest, waist, hips, biceps, notes) VALUES
(16, '2024-05-15', 68.0, 92.0, 75.0, 98.0, 28.0, 'Начальные замеры'),
(16, '2024-06-15', 65.5, 90.0, 72.0, 96.0, 27.5, 'Прогресс за месяц'),
(21, '2024-05-20', 75.0, 95.0, 80.0, 95.0, 32.0, 'Начальные замеры'),
(21, '2024-06-15', 78.0, 98.0, 81.0, 96.0, 34.0, 'Набор массы'),
(26, '2024-01-10', 60.0, 88.0, 68.0, 94.0, 25.0, 'Начальные замеры');

INSERT INTO Complaints (clientID, complaintDate, complaintText, status, adminID, response) VALUES
(30, '2024-06-10 15:30:00', 'Не работает кондиционер в зале', 'Решена', 2, 'Кондиционер отремонтирован'),
(16, '2024-06-14 18:00:00', 'Недостаточно полотенец в раздевалке', 'В обработке', 2, NULL);

INSERT INTO Promotions (promotionName, description, discountPercent, startDate, endDate, isActive) VALUES
('Летняя акция', 'Скидка 20% на годовые абонементы', 20.00, '2024-06-01', '2024-08-31', TRUE),
('Приведи друга', 'Скидка 15% при покупке двух абонементов', 15.00, '2024-06-01', '2024-12-31', TRUE);

INSERT INTO Notifications (clientID, notificationText, notificationDate, isRead) VALUES
(16, 'Напоминание: Йога для начинающих завтра в 10:00', '2024-06-15 20:00:00', FALSE),
(21, 'Ваш абонемент заканчивается через 10 дней', '2024-06-15 10:00:00', TRUE),
(26, 'Новая акция: скидка 20% на годовые абонементы', '2024-06-01 09:00:00', TRUE);
