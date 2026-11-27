import tkinter as tk
import sqlite3
from datetime import date
import StopwatchMenu
from StopwatchDBExporter import *
from stopwatchConfig import *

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
        self.running = False
        self.seconds = 0
        self.minutes = 0
        self.hours = 0

        self.frame = tk.Frame(parent, bg = BGCOLOR)
        self.frame.pack(fill="x", padx=10, pady=5)
        """
        # Eingabe für Minuten
        self.minutes_var = tk.StringVar(value="1")

        ttk.Label(self.frame, text="Minuten:").grid(row=0, column=0, padx=5)

        self.entry = ttk.Entry(self.frame, textvariable=self.minutes_var, width=10)
        self.entry.grid(row=0, column=1, padx=5)
        """
        # Modulname
        self.identifier = tk.Label(self.frame, text=name, font=("Arial", 15), width=6, anchor="e", fg="#51FF00", bg="black")
        self.identifier.grid(row=0, column=1, padx=5)

        # Anzeige
        self.label = tk.Label(self.frame, text="00:00:00", font=("Courier New", 30), bg="black", fg='white')
        self.label.grid(row=0, column=2, padx=5)

        # Buttons
        self.start_button = tk.Button(self.frame, text="Start", command=self.start, bg = BGCOLOR, fg="#00FF00", font=("Arial", FONTSIZE), width=10)
        self.start_button.grid(row=0, column=3, padx=5)
        """
        self.stop_button = ttk.Button(self.frame, text="Stop", command=self.stop)
        self.stop_button.grid(row=0, column=4, padx=5)
        
        self.stop_button_all = tk.Button(self.frame, text="Stop", command=self.all_stop, bg = BGCOLOR, fg="#FF0000", font=("Arial", FONTSIZE-10))
        self.stop_button_all.grid(row=0, column=5, padx=5)

        self.reset_button = tk.Button(self.frame, text="Reset", command=self.reset, bg = BGCOLOR, fg="#0088FF", font=("Arial", FONTSIZE-10))
        self.reset_button.grid(row=0, column=6, padx=5)
        """

    def start(self):
        self.all_stop()         #alle anderen Uhren stoppen, dar nur eine auf einmal laufen darf
        self.running = True
        self.label.config(bg="#072D00")
        if StopwatchMenu.db_updated:
            print("hi")
        self.update_stopwatch()
        
        general_settings.reset_button.config(bg="black")
        general_settings.reset_twice_counter = False

    def stop(self):  #out of order
        self.running = False

    def all_stop(self):
        self.db_backup()
        for stopwatch in stopwatches:
            stopwatch.running = False
            stopwatch.label.config(bg="black")
        general_settings.reset_button.config(bg="black")
        general_settings.reset_twice_counter = False

    def reset(self): #out of order
        self.running = False
        self.label.config(bg="black")
        self.seconds, self.minutes, self.hours = 0, 0, 0
        self.label.config(text="00:00:00")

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
                    #db_backup
                    self.db_backup()


                if general_settings.minutes == 60:
                    general_settings.hours += 1
                    general_settings.minutes = 0
            else:
                general_settings.seconds += 1
            
            self.update_screen()

    def update_screen(self):
        general_settings.label.config(text=f"{general_settings.hours:02}:{general_settings.minutes:02}:{general_settings.seconds:02}")
        self.label.config(text=f"{self.hours:02}:{self.minutes:02}:{self.seconds:02}")
    
    def db_backup(self):
        #total = str(general_settings.hours).zfill(2) + ":" + str        (general_settings.minutes).zfill(2) + ":" + str(general_settings.seconds).zfill(2)
        
        
        current_data = [str(date.today()), "total"] 
        for i in range(len(stopwatches)):
            temp = str(stopwatches[i].hours).zfill(2) + ":" + str(stopwatches[i].minutes).zfill(2) + ":" + str(stopwatches[i].seconds).zfill(2) # HH:MM:SS
            current_data.append(temp)

        
        current_data[1] = "NULL" #total_time_calc(tuple(current_data))
        dbexport_obj.db_write(tuple(current_data))
            



class General_Settings:
    def __init__(self):
        self.seconds = 0
        self.minutes = 0
        self.hours = 0
        self.reset_twice_counter = False

        self.gerneral_frame = tk.Frame(root, bg = BGCOLOR) #, text=name
        self.gerneral_frame.pack(fill="x", padx=10, pady=5)
        
        self.stop_button_all = tk.Button(self.gerneral_frame, text="Stop All", command=stopwatches[0].all_stop, bg = BGCOLOR, fg="#FF0000", font=("Arial", FONTSIZE))
        self.stop_button_all.grid(row=0, column=5, padx=5)

        #Reset Button has been deleted due to interference with db
        self.reset_button = tk.Button(self.gerneral_frame, text="Reset All", command=self.reset_all, bg = BGCOLOR, fg="#0088FF", font=("Arial", FONTSIZE))
        #self.reset_button.grid(row=0, column=6, padx=5)
        

        #total
        self.label = tk.Label(self.gerneral_frame, text="00:00:00", font=("Courier New", 30), bg="black", fg='white')
        self.label.grid(row=0, column=2, padx=5)


    def reset_all(self):
        stopwatches[0].db_backup()
        self.reset_button.config(bg="red")
        if self.reset_twice_counter:
            self.reset_ask_twice()
        self.reset_twice_counter = True

    def reset_ask_twice(self):
        for i in range(len(stopwatches)):
            stopwatches[i].reset()
        self.hours, self.minutes, self.seconds = 0, 0, 0
        self.reset_button.config(bg="black")
        self.reset_twice_counter = False
        self.label.config(text="00:00:00")


# global var
BGCOLOR = "#000"
FONTSIZE = 17
DB_ENABLE = True

# Hauptfenster
root = tk.Tk()
root.title("STUNDE: Super Tolle Uni-Nutzungs-Daten-Einheit")
root.geometry("470x470")
root.configure(bg = BGCOLOR)

menuButton = tk.Button(root, text="Menu", command=StopwatchMenu.menuWindow, bg = BGCOLOR, fg="#00FF00", font=("Arial", FONTSIZE-10), width=10)
menuButton.place(x=0,y=0)

title = tk.Label(root, text="Uni-Stoppuhr", font=("Times New Roman", 24), bg="darkgrey", fg="blue")
title.pack(pady=10)

# 6 stopwatches erstellen
stopwatches = []

subject_names = ["1", "2", "3", "4", "5", "6"]

'''
with open("stopwatchConfig.json", "r") as f:
    data = json.load(f)
    subject_names = data["courses"]
'''
subject_names = ["General", "Ana", "NPVP", "GTI", "RA", "Español"]

for i in range(len(subject_names)):
    stopwatch = Stopwatch(root, subject_names[i])
    stopwatches.append(stopwatch)
general_settings = General_Settings()


# !!!!!!!!!!!!!!!!!!!
# Read Database and update stopwatch

if dbselect_obj.check_if_table("Arbeitszeit"):
    db_data = dbselect_obj.db_read(str(date.today()))

    if db_data:
        total = db_data[1].split(":")
        general_settings.hours = int(total[0])
        general_settings.minutes = int(total[1])
        general_settings.seconds = int(total[2])

        temp_list = list(db_data)[2:]
        
        for i in range(len(temp_list)):
            total = temp_list[i].split(":")
            stopwatches[i].hours = int(total[0])
            stopwatches[i].minutes = int(total[1])
            stopwatches[i].seconds = int(total[2])
            stopwatches[i].update_screen()



root.mainloop()