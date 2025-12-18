import MySQLdb
from datetime import date, time, timedelta

connection = MySQLdb.connect(
    host="localhost",
    user="root",
    passwd="",
    db="fitness",
    charset='utf8mb4'
)
cursor = connection.cursor()

cursor.execute("SELECT userID FROM Users WHERE userType = 'Тренер' LIMIT 1")
trainer = cursor.fetchone()

if trainer:
    trainer_id = trainer[0]

    test_classes = [
        ('Йога для начинающих', date.today() + timedelta(days=1), time(9, 0), time(10, 0), 'Зал №1', 15),
        ('Пилатес', date.today() + timedelta(days=1), time(11, 0), time(12, 0), 'Зал №2', 12),
        ('Кроссфит', date.today() + timedelta(days=2), time(18, 0), time(19, 30), 'Зал №1', 20),
        ('Стретчинг', date.today() + timedelta(days=3), time(10, 0), time(11, 0), 'Студия йоги', 10),
        ('Функциональный тренинг', date.today() + timedelta(days=4), time(19, 0), time(20, 0), 'Зал №1', 15),
    ]
    
    for class_name, class_date, start_time, end_time, hall, max_participants in test_classes:
        query = """
            INSERT INTO GroupClasses (className, trainerID, classDate, startTime, endTime, 
                                    hall, maxParticipants, enrolledParticipants, classStatus)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 0, 'Запланировано')
        """
        cursor.execute(query, (class_name, trainer_id, class_date, start_time, end_time, 
                              hall, max_participants))
    
    connection.commit()
    print(f"Добавлено {len(test_classes)} тестовых групповых занятий для тренера ID {trainer_id}")
else:
    print("Тренер не найден в базе данных")

cursor.close()
connection.close()
