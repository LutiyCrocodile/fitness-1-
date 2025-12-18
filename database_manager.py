import MySQLdb
from datetime import datetime, date

class DatabaseManager:
    def __init__(self):
        self.connection = None
        self.cursor = None
        
    def connect(self):
        try:
            self.connection = MySQLdb.connect(
                host="localhost",
                user="root",
                passwd="",
                db="fitness",
                charset='utf8mb4'
            )
            self.cursor = self.connection.cursor()
            return True
        except Exception as e:
            print(f"Database connection error: {e}")
            return False
    
    def disconnect(self):
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
    
    def authenticate(self, login, password):
        query = "SELECT userID, fio, userType, specialization FROM Users WHERE login = %s AND password = %s"
        self.cursor.execute(query, (login, password))
        result = self.cursor.fetchone()
        if result:
            return {
                'userID': result[0],
                'fio': result[1],
                'userType': result[2],
                'specialization': result[3]
            }
        return None
    
    def get_client_memberships(self, client_id):
        query = """
            SELECT membershipID, membershipType, startDate, endDate, 
                   visitsTotal, visitsUsed, zones, membershipStatus, cost
            FROM Memberships 
            WHERE clientID = %s 
            ORDER BY startDate DESC
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchall()
    
    def get_active_membership(self, client_id):
        query = """
            SELECT membershipID, membershipType, startDate, endDate, 
                   visitsTotal, visitsUsed, zones, membershipStatus
            FROM Memberships 
            WHERE clientID = %s AND membershipStatus = 'Активен'
            ORDER BY endDate DESC LIMIT 1
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchone()
    
    def get_group_classes(self, date_filter=None):
        if date_filter:
            query = """
                SELECT gc.classID, gc.className, u.fio, gc.classDate, 
                       gc.startTime, gc.endTime, gc.hall, gc.maxParticipants, 
                       gc.enrolledParticipants, gc.classStatus
                FROM GroupClasses gc
                JOIN Users u ON gc.trainerID = u.userID
                WHERE gc.classDate >= %s
                ORDER BY gc.classDate, gc.startTime
            """
            self.cursor.execute(query, (date_filter,))
        else:
            query = """
                SELECT gc.classID, gc.className, u.fio, gc.classDate, 
                       gc.startTime, gc.endTime, gc.hall, gc.maxParticipants, 
                       gc.enrolledParticipants, gc.classStatus
                FROM GroupClasses gc
                JOIN Users u ON gc.trainerID = u.userID
                ORDER BY gc.classDate, gc.startTime
            """
            self.cursor.execute(query)
        return self.cursor.fetchall()
    
    def enroll_in_class(self, class_id, client_id):
        try:
            check_query = "SELECT enrolledParticipants, maxParticipants FROM GroupClasses WHERE classID = %s"
            self.cursor.execute(check_query, (class_id,))
            result = self.cursor.fetchone()
            
            if result and result[0] < result[1]:
                insert_query = """
                    INSERT INTO ClassEnrollments (classID, clientID, enrollmentDate) 
                    VALUES (%s, %s, %s)
                """
                self.cursor.execute(insert_query, (class_id, client_id, datetime.now()))
                
                update_query = "UPDATE GroupClasses SET enrolledParticipants = enrolledParticipants + 1 WHERE classID = %s"
                self.cursor.execute(update_query, (class_id,))
                
                self.connection.commit()
                return True
            return False
        except Exception as e:
            self.connection.rollback()
            print(f"Enrollment error: {e}")
            return False
    
    def cancel_enrollment(self, class_id, client_id):
        try:
            delete_query = "DELETE FROM ClassEnrollments WHERE classID = %s AND clientID = %s"
            self.cursor.execute(delete_query, (class_id, client_id))
            
            if self.cursor.rowcount > 0:
                update_query = "UPDATE GroupClasses SET enrolledParticipants = enrolledParticipants - 1 WHERE classID = %s"
                self.cursor.execute(update_query, (class_id,))
                self.connection.commit()
                return True
            return False
        except Exception as e:
            self.connection.rollback()
            print(f"Cancel enrollment error: {e}")
            return False
    
    def get_client_enrollments(self, client_id):
        query = """
            SELECT ce.classID, gc.className, u.fio, gc.classDate, 
                   gc.startTime, gc.endTime, gc.hall, ce.attended
            FROM ClassEnrollments ce
            JOIN GroupClasses gc ON ce.classID = gc.classID
            JOIN Users u ON gc.trainerID = u.userID
            WHERE ce.clientID = %s
            ORDER BY gc.classDate DESC, gc.startTime DESC
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchall()
    
    def get_client_visits(self, client_id):
        query = """
            SELECT visitDate, checkInTime, checkOutTime, zone
            FROM Visits
            WHERE clientID = %s
            ORDER BY visitDate DESC, checkInTime DESC
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchall()
    
    def get_client_measurements(self, client_id):
        query = """
            SELECT measurementDate, weight, chest, waist, hips, biceps, notes
            FROM Measurements
            WHERE clientID = %s
            ORDER BY measurementDate DESC
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchall()
    
    def get_client_notifications(self, client_id):
        query = """
            SELECT notificationID, notificationText, notificationDate, isRead
            FROM Notifications
            WHERE clientID = %s
            ORDER BY notificationDate DESC
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchall()
    
    def mark_notification_read(self, notification_id):
        query = "UPDATE Notifications SET isRead = TRUE WHERE notificationID = %s"
        self.cursor.execute(query, (notification_id,))
        self.connection.commit()
    
    def get_trainers(self):
        query = "SELECT userID, fio, specialization FROM Users WHERE userType = 'Тренер'"
        self.cursor.execute(query)
        return self.cursor.fetchall()
    
    def book_personal_training(self, client_id, trainer_id, training_date, start_time, end_time):
        try:
            query = """
                INSERT INTO PersonalTraining (clientID, trainerID, trainingDate, startTime, endTime)
                VALUES (%s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (client_id, trainer_id, training_date, start_time, end_time))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Booking error: {e}")
            return False
    
    def get_client_personal_trainings(self, client_id):
        query = """
            SELECT pt.trainingID, u.fio, pt.trainingDate, pt.startTime, 
                   pt.endTime, pt.exercises, pt.notes, pt.progressMetrics
            FROM PersonalTraining pt
            JOIN Users u ON pt.trainerID = u.userID
            WHERE pt.clientID = %s
            ORDER BY pt.trainingDate DESC, pt.startTime DESC
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchall()
    
    def get_all_clients(self):
        query = """
            SELECT c.clientID, u.fio, u.phone, u.email, c.registrationDate,
                   m.membershipStatus, m.endDate
            FROM Clients c
            JOIN Users u ON c.clientID = u.userID
            LEFT JOIN Memberships m ON c.clientID = m.clientID AND m.membershipStatus = 'Активен'
            ORDER BY u.fio
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()
    
    def register_client(self, fio, phone, email, login, password, birth_date, goals, limitations, weight, height):
        try:
            user_query = """
                INSERT INTO Users (fio, phone, email, login, password, userType, birthDate)
                VALUES (%s, %s, %s, %s, %s, 'Клиент', %s)
            """
            self.cursor.execute(user_query, (fio, phone, email, login, password, birth_date))
            user_id = self.cursor.lastrowid
            
            client_query = """
                INSERT INTO Clients (clientID, goals, limitations, weight, height, registrationDate)
                VALUES (%s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(client_query, (user_id, goals, limitations, weight, height, date.today()))
            
            self.connection.commit()
            return user_id
        except Exception as e:
            self.connection.rollback()
            print(f"Registration error: {e}")
            return None
    
    def delete_client(self, client_id):
        try:
            delete_client_query = "DELETE FROM Clients WHERE clientID = %s"
            self.cursor.execute(delete_client_query, (client_id,))
            
            delete_user_query = "DELETE FROM Users WHERE userID = %s"
            self.cursor.execute(delete_user_query, (client_id,))
            
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Delete client error: {e}")
            return False
    
    def sell_membership(self, client_id, membership_type, start_date, end_date, visits_total, zones, cost, admin_id):
        try:
            query = """
                INSERT INTO Memberships (clientID, membershipType, startDate, endDate, 
                                       visitsTotal, visitsUsed, zones, membershipStatus, cost, adminID)
                VALUES (%s, %s, %s, %s, %s, 0, %s, 'Активен', %s, %s)
            """
            self.cursor.execute(query, (client_id, membership_type, start_date, end_date, 
                                       visits_total, zones, cost, admin_id))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Sell membership error: {e}")
            return False
    
    def get_membership_sales_report(self, start_date, end_date):
        query = """
            SELECT m.membershipType, COUNT(*) as count, SUM(m.cost) as total
            FROM Memberships m
            WHERE m.startDate BETWEEN %s AND %s
            GROUP BY m.membershipType
        """
        self.cursor.execute(query, (start_date, end_date))
        return self.cursor.fetchall()
    
    def get_complaints(self):
        query = """
            SELECT co.complaintID, u.fio, co.complaintDate, co.complaintText, 
                   co.status, co.response
            FROM Complaints co
            JOIN Clients c ON co.clientID = c.clientID
            JOIN Users u ON c.clientID = u.userID
            ORDER BY co.complaintDate DESC
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()
    
    def update_complaint(self, complaint_id, status, admin_id, response):
        try:
            query = """
                UPDATE Complaints 
                SET status = %s, adminID = %s, response = %s
                WHERE complaintID = %s
            """
            self.cursor.execute(query, (status, admin_id, response, complaint_id))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Update complaint error: {e}")
            return False
    
    def get_promotions(self):
        query = """
            SELECT promotionID, promotionName, description, discountPercent, 
                   startDate, endDate, isActive
            FROM Promotions
            ORDER BY startDate DESC
        """
        self.cursor.execute(query)
        return self.cursor.fetchall()
    
    def add_promotion(self, name, description, discount, start_date, end_date):
        try:
            query = """
                INSERT INTO Promotions (promotionName, description, discountPercent, startDate, endDate, isActive)
                VALUES (%s, %s, %s, %s, %s, TRUE)
            """
            self.cursor.execute(query, (name, description, discount, start_date, end_date))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Add promotion error: {e}")
            return False
    
    def get_trainer_schedule(self, trainer_id, date_filter=None):
        if date_filter:
            query = """
                SELECT gc.classID, gc.className, gc.classDate, gc.startTime, 
                       gc.endTime, gc.hall, gc.enrolledParticipants, gc.maxParticipants
                FROM GroupClasses gc
                WHERE gc.trainerID = %s AND gc.classDate >= %s
                ORDER BY gc.classDate, gc.startTime
            """
            self.cursor.execute(query, (trainer_id, date_filter))
        else:
            query = """
                SELECT gc.classID, gc.className, gc.classDate, gc.startTime, 
                       gc.endTime, gc.hall, gc.enrolledParticipants, gc.maxParticipants
                FROM GroupClasses gc
                WHERE gc.trainerID = %s
                ORDER BY gc.classDate, gc.startTime
            """
            self.cursor.execute(query, (trainer_id,))
        return self.cursor.fetchall()
    
    def get_class_participants(self, class_id):
        query = """
            SELECT ce.enrollmentID, u.fio, u.phone, ce.attended
            FROM ClassEnrollments ce
            JOIN Clients c ON ce.clientID = c.clientID
            JOIN Users u ON c.clientID = u.userID
            WHERE ce.classID = %s
            ORDER BY u.fio
        """
        self.cursor.execute(query, (class_id,))
        return self.cursor.fetchall()
    
    def mark_attendance(self, enrollment_id, attended):
        try:
            query = "UPDATE ClassEnrollments SET attended = %s WHERE enrollmentID = %s"
            self.cursor.execute(query, (attended, enrollment_id))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Mark attendance error: {e}")
            return False
    
    def get_trainer_personal_trainings(self, trainer_id, date_filter=None):
        if date_filter:
            query = """
                SELECT pt.trainingID, u.fio, pt.trainingDate, pt.startTime, 
                       pt.endTime, pt.exercises, pt.notes, pt.progressMetrics
                FROM PersonalTraining pt
                JOIN Clients c ON pt.clientID = c.clientID
                JOIN Users u ON c.clientID = u.userID
                WHERE pt.trainerID = %s AND pt.trainingDate >= %s
                ORDER BY pt.trainingDate, pt.startTime
            """
            self.cursor.execute(query, (trainer_id, date_filter))
        else:
            query = """
                SELECT pt.trainingID, u.fio, pt.trainingDate, pt.startTime, 
                       pt.endTime, pt.exercises, pt.notes, pt.progressMetrics
                FROM PersonalTraining pt
                JOIN Clients c ON pt.clientID = c.clientID
                JOIN Users u ON c.clientID = u.userID
                WHERE pt.trainerID = %s
                ORDER BY pt.trainingDate, pt.startTime
            """
            self.cursor.execute(query, (trainer_id,))
        return self.cursor.fetchall()
    
    def update_training_log(self, training_id, exercises, notes, progress_metrics):
        try:
            query = """
                UPDATE PersonalTraining 
                SET exercises = %s, notes = %s, progressMetrics = %s
                WHERE trainingID = %s
            """
            self.cursor.execute(query, (exercises, notes, progress_metrics, training_id))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Update training log error: {e}")
            return False
    
    def get_client_info(self, client_id):
        query = """
            SELECT u.fio, u.phone, u.email, u.birthDate, 
                   c.goals, c.limitations, c.weight, c.height
            FROM Clients c
            JOIN Users u ON c.clientID = u.userID
            WHERE c.clientID = %s
        """
        self.cursor.execute(query, (client_id,))
        return self.cursor.fetchone()
    
    def add_measurement(self, client_id, measurement_date, weight, chest, waist, hips, biceps, notes):
        try:
            query = """
                INSERT INTO Measurements (clientID, measurementDate, weight, chest, waist, hips, biceps, notes)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (client_id, measurement_date, weight, chest, waist, hips, biceps, notes))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Add measurement error: {e}")
            return False
    
    def submit_complaint(self, client_id, complaint_text):
        try:
            query = """
                INSERT INTO Complaints (clientID, complaintDate, complaintText, status)
                VALUES (%s, %s, %s, 'Новая')
            """
            self.cursor.execute(query, (client_id, datetime.now(), complaint_text))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Submit complaint error: {e}")
            return False
    
    def get_total_revenue(self, start_date, end_date):
        query = """
            SELECT SUM(cost) FROM Memberships 
            WHERE startDate BETWEEN %s AND %s
        """
        self.cursor.execute(query, (start_date, end_date))
        result = self.cursor.fetchone()
        return result[0] if result[0] else 0
    
    def get_active_clients_count(self):
        query = """
            SELECT COUNT(DISTINCT clientID) FROM Memberships 
            WHERE membershipStatus = 'Активен'
        """
        self.cursor.execute(query)
        result = self.cursor.fetchone()
        return result[0] if result else 0
    
    def add_group_class(self, class_name, trainer_id, class_date, start_time, end_time, hall, max_participants):
        try:
            query = """
                INSERT INTO GroupClasses (className, trainerID, classDate, startTime, endTime, 
                                        hall, maxParticipants, enrolledParticipants, classStatus)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 0, 'Запланировано')
            """
            self.cursor.execute(query, (class_name, trainer_id, class_date, start_time, end_time, 
                                       hall, max_participants))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Add group class error: {e}")
            return False
    
    def update_group_class(self, class_id, class_name, class_date, start_time, end_time, hall, max_participants):
        try:
            query = """
                UPDATE GroupClasses 
                SET className = %s, classDate = %s, startTime = %s, endTime = %s, 
                    hall = %s, maxParticipants = %s
                WHERE classID = %s
            """
            self.cursor.execute(query, (class_name, class_date, start_time, end_time, 
                                       hall, max_participants, class_id))
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Update group class error: {e}")
            return False
    
    def delete_group_class(self, class_id):
        try:
            delete_enrollments = "DELETE FROM ClassEnrollments WHERE classID = %s"
            self.cursor.execute(delete_enrollments, (class_id,))
            
            delete_class = "DELETE FROM GroupClasses WHERE classID = %s"
            self.cursor.execute(delete_class, (class_id,))
            
            self.connection.commit()
            return True
        except Exception as e:
            self.connection.rollback()
            print(f"Delete group class error: {e}")
            return False
