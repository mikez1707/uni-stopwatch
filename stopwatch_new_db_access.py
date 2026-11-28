
import sqlite3
import datetime as dt
from stopwatchConfig import *


NUMBER_OF_STOPWATCHES = len(courses) + 1  #including general and total (general is part of courses)


def overflowHelper(time, db_data, operation):

    if operation == "add":
        t1 = dt.datetime.strptime(db_data, '%H:%M:%S')
        t2 = dt.datetime.strptime(time, '%H:%M:%S')
        time_zero = dt.datetime.strptime('00:00:00', '%H:%M:%S')
        time = (t1 - time_zero + t2).time()

    else:
        time = time.split(":")
        db_data = db_data.split(":")
        for i in range(len(time)):
            time[i] = int(db_data[i])-int(time[i])
        time = f"{str(time[0])}:{str(time[1])}:{str(time[2])}"
    return time

def time_adder(timeA: list[int], timeB: list[int]) -> list[int]:
    timeA[2] += timeB[2]
    if timeA[2] > 59:
        timeA[2] -= 60
        timeA[1] += 1
    timeA[1] += timeB[1]
    if timeA[1] > 59:
        timeA[1] -= 60
        timeA[0] += 1
    timeA[0] += timeB[0]

    return timeA


def total_time_calc(db_data_return: tuple[str]):

    db_data_return = list(db_data_return)
    del db_data_return[0]
    del db_data_return[0]
    total = [0,0,0] #HH,MM,SS
    for i in range(len(db_data_return)):
        time = db_data_return[i].split(":")
        for i in range(3):
            time[i] = int(time[i])
        total = time_adder(total,time)
        
    total = f"{str(total[0])}:{str(total[1])}:{str(total[2])}"
    return total


class DBAccess():
    def __init__(self):
        self.subject_names = courses


    def db_read_all_from_date(self, date): #returns whole line
        self.db = sqlite3.connect("arbeitszeit.db")
        cursor = self.db.cursor()

        cursor.execute("""
        SELECT * FROM Arbeitszeit WHERE Date = ?
        """, (date,))
        
        db_data = cursor.fetchall()
        
        self.db.commit()
        self.db.close()
        if len(db_data) != 0:
            db_data_return = db_data[0]
            db_data_return = list(db_data_return)
            db_data_return[1] = total_time_calc(db_data_return)
            #db_data_return = tuple(db_data_return)
            return db_data_return
        else:
            return False

    def db_read_module_from_date(self, date, module):
        db_data = self.db_read_all_from_date(date)
        if not db_data:
            return False
        else:
            db_data = list(db_data)
            module_index = [i for i, x in enumerate(courses) if x == module]
            module_index = module_index[0] + 2 #weil Total und Datum not in courses
            return db_data[module_index]


    def db_write_module_to_date(self, date, module, time):
        self.db = sqlite3.connect("arbeitszeit.db")
        self.cursor = self.db.cursor()

        self.cursor.execute(f"""
        CREATE TABLE IF NOT EXISTS Arbeitszeit (
            Date TEXT PRIMARY KEY,
            Total TEXT,
            {self.subject_names[0]} TEXT,
            {self.subject_names[1]} TEXT,
            {self.subject_names[2]} TEXT,
            {self.subject_names[3]} TEXT,
            {self.subject_names[4]} TEXT,
            {self.subject_names[5]} TEXT,
            {self.subject_names[6]} TEXT,
            {self.subject_names[7]} TEXT,
            {self.subject_names[8]} TEXT,
            {self.subject_names[9]} TEXT
        );
        """)

        #current_data = ("2026-05-10", "02:21:00", "00:03:00", "00:00:00", "00:00:00", "01:51:00", "00:00:00", "00:27:00")

        if not self.date_exists(date):
            self.create_date(date)

        self.cursor.execute(f"""
                UPDATE Arbeitszeit
                SET {module} = ?
                WHERE date = ?
                """, (time, date))

        self.db.commit()
        self.db.close()

        return self.db_read_all_from_date(date)


    def db_edit_helper(self, date, module):

        self.cursor.execute(f"""
        SELECT {module} FROM Arbeitszeit WHERE Date = ?
        """, (date,))
        
        db_data = self.cursor.fetchall()

        if len(db_data) != 0:
            return db_data[0]
        else:
            return False

    def date_exists(self, date):
            self.cursor.execute(f"""
            SELECT Date FROM Arbeitszeit WHERE Date = ?
            """, (date,))
            
            db_data = self.cursor.fetchall()
    
            if len(db_data) != 0:
                return db_data[0]
            else:
                return False

    def create_date(self, date):
        filldata = [date, "00:00:00"]
        placeholder = ["?","?"]
        for i in range(10):
            filldata.append("00:00:00")
            placeholder.append("?")
        filldata = tuple(filldata)
        self.cursor.execute(f"""
            INSERT OR REPLACE INTO Arbeitszeit VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, filldata)


    def table_exists(self, table_name):
        self.db = sqlite3.connect("arbeitszeit.db")
        cursor = self.db.cursor()

        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table_name,))

        result = cursor.fetchall()
        
        self.db.commit()
        self.db.close()

        if len(result) > 0:
            return True
        else:
            return False

















    # GARBAGE:

    
    def db_edit(self, date, module, time, operation):
        self.db = sqlite3.connect("arbeitszeit.db")
        self.cursor = self.db.cursor()

        if not DBSelect.db_read(DBSelect, date): 
            current_data = [str(date), "total"] 
            for i in range(NUMBER_OF_STOPWATCHES):
                current_data.append("00:00:00")

            
            current_data[1] = "NULL" #total_time_calc(tuple(current_data))
            current_data = tuple(current_data)
            self.cursor.execute("""
            INSERT OR REPLACE INTO Arbeitszeit VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, current_data)
        
        #               Date        Total       General     ADS         LA          BKS         self.dbS         Propra
        #current_data = ("2026-05-10", "02:21:00", "00:03:00", "00:00:00", "00:00:00", "01:51:00", "00:00:00", "00:27:00")

        db_data = self.db_edit_helper(date, module)[0]

        #time is a string outside of this if
        if db_data:
            overflowHelper(time, db_data, operation)

        self.cursor.execute(f"""
            UPDATE Arbeitszeit
            SET {module} = ?
            WHERE date = ?
        """, (time, date))
        self.db.commit()

        self.cursor.execute(f"""
            SELECT * FROM Arbeitszeit
            WHERE date = ?
        """, (date,))

        feedbackFromDB = self.cursor.fetchall() 

        self.db.commit()
        self.db.close()

        return feedbackFromDB

    """
    def db_get(self, date):
        self.db = sqlite3.connect("arbeitszeit.db")
        self.cursor = self.db.cursor()

        #               Date        Total       General     ADS         LA          BKS         self.dbS         Propra
        #current_data = ("2026-05-10", "02:21:00", "00:03:00", "00:00:00", "00:00:00", "01:51:00", "00:00:00", "00:27:00")


        self.cursor.execute(f""""""
            SELECT * FROM Arbeitszeit
            WHERE date = ?
        """""", (date,))

        feedbackFromDB = self.cursor.fetchall() 

        self.db.commit()
        self.db.close()

        return feedbackFromDB"""
    


db_access_obj = DBAccess()