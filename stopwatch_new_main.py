import tkinter as tk
import sqlite3
from datetime import date
import stopwatch_new_menu
from stopwatch_new_db_access import *
import stopwatchConfig as config


"""
Ideen:

DONE: Doppelabsicherung Kommandofreigabe bei "Reset All" 
DONE: Datenbank zum speichern der Daten
DONE: import datetime zum Abspeichern nach Datum
DONE: Jede 5 Minuten automatisches Updaten der Datenbank --> #db_backup
DONE: read database and update watches upon startup
DONE: Mit Stop und Reset (1st Click) werden die Daten in der db aktualisiert!!!!!!!!!!!!!!!!!!!!!!!!!
TEILWEISE DONE: Deaktivieren des Reset-Buttons und einführen einer Funktion zum addieren und abziehen fehlerhafter Minuten

Total aus DB entfernen bzw. leerlassen
Total immer aus anderen Daten berechnen, weil es sonst halt einfach blöd is wenn man in der DB rumpfuscht und das Total nimmer stimmt
"""


class Stopwatch:
    def __init__(self, parent, name):
        self.name = name
        self.running = False
        self.seconds = 0
        self.minutes = 0
        self.hours = 0

        self.frame = tk.Frame(parent, bg = BGCOLOR)

        # Modulname
        self.identifier = tk.Label(self.frame, text=name, font=("Arial", 15), width=6, anchor="e", fg="#51FF00", bg="black")

        # Anzeige
        self.label = tk.Label(self.frame, text="00:00:00", font=("Courier New", 30), bg="black", fg='white')

        # Buttons
        self.start_button = tk.Button(self.frame, text="Start", command=self.start_watch, bg = BGCOLOR, fg="#00FF00", font=("Arial", FONTSIZE), width=10)
        
        if "module_" not in self.name:
            self.frame.pack(fill="x", padx=10, pady=5)
            self.identifier.grid(row=0, column=1, padx=5)
            self.label.grid(row=0, column=2, padx=5)
            self.start_button.grid(row=0, column=3, padx=5)


    def start_watch(self):

        if config.db_updated_flag:
            load_db_data_into_session()
            config.db_updated_flag = False

        self.all_stop()         #alle anderen Uhren stoppen, dar nur eine auf einmal laufen darf
        self.running = True
        self.label.config(bg="#072D00")
        
        self.update_stopwatch()

        
    def stop(self):  #out of order
        self.running = False

    def all_stop(self):
        self.db_backup()
        for stopwatch in stopwatches:
            stopwatch.running = False
            stopwatch.label.config(bg="black")

    def update_stopwatch(self):
        if self.running:
            if self.seconds == 59:
                self.minutes += 1
                self.seconds = 0
                if self.minutes == 60:
                    self.hours += 1
                    self.minutes = 0
            else:
                self.seconds += 1

            self.frame.after(1000, self.update_stopwatch)

            if general_settings.seconds == 59:
                general_settings.minutes += 1
                general_settings.seconds = 0
                if general_settings.minutes % 5 == 0:
                    self.db_backup()


                if general_settings.minutes == 60:
                    general_settings.hours += 1
                    general_settings.minutes = 0
            else:
                general_settings.seconds += 1
            
            self.update_screen()

    def update_screen(self):
        general_settings.total_time.config(text=f"{general_settings.hours:02}:{general_settings.minutes:02}:{general_settings.seconds:02}")
        self.label.config(text=f"{self.hours:02}:{self.minutes:02}:{self.seconds:02}")
    
    def db_backup(self):
        #total = str(general_settings.hours).zfill(2) + ":" + str        (general_settings.minutes).zfill(2) + ":" + str(general_settings.seconds).zfill(2)

        for i in range(len(stopwatches)):
            temp_time = str(stopwatches[i].hours).zfill(2) + ":" + str(stopwatches[i].minutes).zfill(2) + ":" + str(stopwatches[i].seconds).zfill(2) # HH:MM:SS

            db_access_obj.db_write_module_to_date(str(date.today()), courses[i], temp_time)

    def load_from_db(self):

        if db_access_obj.table_exists("Arbeitszeit"):
            db_data = db_access_obj.db_read_module_from_date(str(date.today()), self.name)

            if db_data:
                db_data = db_data.split(":")
                self.hours = int(db_data[0])
                self.minutes = int(db_data[1])
                self.seconds = int(db_data[2])

                [general_settings.hours, general_settings.minutes, general_settings.seconds] = time_adder([general_settings.hours, general_settings.minutes, general_settings.seconds], [int(db_data[0]),int(db_data[1]),int(db_data[2])])

                self.update_screen()



class General_Settings:
    def __init__(self):
        self.seconds = 0
        self.minutes = 0
        self.hours = 0

        self.gerneral_frame = tk.Frame(root, bg = BGCOLOR) #, text=name
        self.gerneral_frame.pack(fill="x", padx=10, pady=5)
        
        self.stop_button_all = tk.Button(self.gerneral_frame, text="Stop All", command=stopwatches[0].all_stop, bg = BGCOLOR, fg="#FF0000", font=("Arial", FONTSIZE))
        self.stop_button_all.grid(row=0, column=5, padx=5)
        

        #total
        self.total_time = tk.Label(self.gerneral_frame, text="00:00:00", font=("Courier New", 30), bg="black", fg='white')
        self.total_time.grid(row=0, column=2, padx=5)



# global var
BGCOLOR = "#000"
FONTSIZE = 17
DB_ENABLE = True
WIDTH = 470
HEIGHT = 118
for i in range(len(courses)):   # dynamische Anpassung der Fenstergröße
    if "module" not in courses[i]:
        HEIGHT += 60


courses = config.courses


# Hauptfenster
root = tk.Tk()
root.title("STUNDE: Super Tolle Uni-Nutzungs-Daten-Einheit")
root.geometry(f"{WIDTH}x{HEIGHT}")
root.configure(bg = BGCOLOR)

tk.Button(root, bg=BGCOLOR, fg="white", text="Edit Data", command=stopwatch_new_menu.menuWindow).place(x=0, y=0)




title = tk.Label(root, text="Uni-Stoppuhr", font=("Comic Sans MS", 24), bg="green", fg="dark blue")
title.pack(pady=10)




# 6 stopwatches erstellen
stopwatches = []
for i in range(len(courses)):
    stopwatch = Stopwatch(root, courses[i])
    stopwatches.append(stopwatch)
general_settings = General_Settings()


def load_db_data_into_session():
    for stopwatch in stopwatches:
        stopwatch.load_from_db()

load_db_data_into_session()


root.mainloop()