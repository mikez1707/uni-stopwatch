import tkinter as tk  
import datetime
from StopwatchDBExporter import *
from stopwatchConfig import *

#global var





def validateDate(date_text):
    try:
        return datetime.date.fromisoformat(date_text)
    except ValueError:
        return False
    
def validateTime(timeText):
    try:
        return datetime.datetime.strptime(timeText, "%H:%M:%S")
    except ValueError:
        return False
    

db_updated = False
    



class MenuWindow():
    def __init__(self, rootMenu):

        self.menuButtonTextList = ["Overwrite DB (Danach Programm neu starten!!!, sonst überschreibt ggf die Uhr wieder die DB)", "Get DB"] #, "Subtract from DB", "Toggle DB Export"]
        self.menuButtonFunctionList = [self.export_db, self.get_db] #, self.export_db_subtract, self.toggle_db_export]
        self.menuButtonList = []

        self.dateIn = False #date input in menu window
        self.moduleIn = False
        self.timeIn = False
        
        self.moduleList = ["General", "Ana", "NPVP", "GTI", "RA", "Español"]
        '''
        try:
            with open("stopwatchConfig.json", "r") as file:
                geladene_data = json.load(file)
                self.moduleList = geladene_data["courses"]
        except:
            self.moduleList = ["config.json err"*6]
        '''
            
        self.feedbackliste = ["Date", "Total"] + self.moduleList

        placementX = [10, 10, 140]
        placementY = [10, 40, 70, 100, 130, 160, 190]

        for i in range(len(self.menuButtonTextList)):
            temp_var = tk.Button(rootMenu, text=self.menuButtonTextList[i], command=self.menuButtonFunctionList[i], justify="left")
            temp_var.place(x=10, y=10+190+30*i)
            self.menuButtonList.append(temp_var)

        #Add 01:30:00 Button:
        for i in range(len(courses)):
            temp_var = tk.Button(rootMenu, text = "Add 01:30:00 to " + courses[i], command = lambda: self.add_013000(courses[i]))
            temp_var.place(x=600, y=10+190+30*i)

        #global labelConnectionEnable
        self.labelConnectionEnable = tk.Label(rootMenu, bg="green", text="enabled")
        #self.labelConnectionEnable.place(x=120, y=12)

        tk.Label(rootMenu, text="Date").place(x=placementX[2], y=placementY[1])
        tk.Label(rootMenu, text="Module").place(x=placementX[2], y=placementY[2])
        tk.Label(rootMenu, text="Time").place(x=placementX[2], y=placementY[3])
        self.feedback = tk.Label(rootMenu, text="")
        self.feedback.place(x = placementX[1], y = placementY[4])
        self.feedbackSuccess = tk.Label(rootMenu, text="", fg="red")
        self.feedbackSuccess.place(x = placementX[1], y = placementY[5])

        self.entryFieldDate = tk.Entry(rootMenu)
        self.entryFieldDate.place(x=placementX[1], y=placementY[1])
        self.entryFieldDate.bind("<Return>", self.takeEntryDate) 

        self.entryFieldModule = tk.Entry(rootMenu)
        self.entryFieldModule.place(x=placementX[1], y=placementY[2])
        self.entryFieldModule.bind("<Return>", self.takeEntryModule)

        self.entryFieldTime = tk.Entry(rootMenu)
        self.entryFieldTime.place(x=placementX[1], y=placementY[3])
        self.entryFieldTime.bind("<Return>", self.takeEntryTime)
            

    def takeEntryDate(self, entry):
        dataIn = self.entryFieldDate.get()
        if validateDate(dataIn):
            self.dateIn = dataIn
            self.feedback.config(text = f"{dataIn} - VALID")
        else:
            self.feedback.config(text = f"{dataIn} - wrong date format, try YYYY-MM-DD")


    def takeEntryModule(self, entry):
        dataIn = self.entryFieldModule.get()
        if dataIn in self.moduleList:
            self.moduleIn = dataIn
            self.feedback.config(text = f"{dataIn} - VALID")
        else:
            self.feedback.config(text = f"{dataIn} - not a module")

    def takeEntryTime(self, entry):
        dataIn = self.entryFieldTime.get()
        if validateTime(dataIn):
            self.timeIn = dataIn
            self.feedback.config(text = f"{dataIn} - VALID")
        else:
            self.feedback.config(text = f"{dataIn} - wrong time format, try HH:MM:SS")
            

    def export_db(self):
        if self.dateIn and self.timeIn and self.moduleIn:
            feedbackFromDB = dbexport_obj.db_edit(self.dateIn, self.moduleIn, self.timeIn, "add")
            self.feedbackSuccess.config(text = f"ADDED: {self.timeIn} to {self.moduleIn} //{str(feedbackFromDB)}")
            self.dateIn = False
            self.moduleIn = False
            self.timeIn = False
            db_updated = True # Set flag for updating UI and temp_data in main
        else:
            self.feedbackSuccess.config(text = f"-")


    def export_db_subtract(self):
        if self.dateIn and self.timeIn and self.moduleIn:
            feedbackFromDB = dbexport_obj.db_edit(self.dateIn, self.moduleIn, self.timeIn, "sub")
            self.feedbackSuccess.config(text = f"SUBTRACTED: {self.timeIn} to {self.moduleIn} on {self.timeIn} //{str(feedbackFromDB)}")
            self.dateIn = False
            self.moduleIn = False
            self.timeIn = False
        else:
            self.feedbackSuccess.config(text = f"-")

    def get_db(self): #bound to button in menu window

        #               Date        Total       General     ADS         LA          BKS         self.dbS         Propra
        #current_data = ("2026-05-10", "02:21:00", "00:03:00", "00:00:00", "00:00:00", "01:51:00", "00:00:00", "00:27:00")
                        

        if self.dateIn:
            feedbackFromDBedited = dbselect_obj.db_read(self.dateIn)
            """
            feedbackFromDB = dbexport_obj.db_get(self.dateIn)[0]
            feedbackFromDBedited = ""
            for i in range(len(feedbackFromDB)):
                feedbackFromDBedited += str(self.feedbackliste[i]) + ": " + str(feedbackFromDB[i] + ", ")
            """
            self.feedbackSuccess.config(text = f"OUTPUT: {str(feedbackFromDBedited)}")
            self.dateIn = False
            self.moduleIn = False
            self.timeIn = False
        else:
            self.feedbackSuccess.config(text = f"Enter valid Date for get_db")

    def toggle_db_export(self):
        if dbexport_obj.dbExportToggle:
            self.labelConnectionEnable.config(bg="red", text="disabled")
            dbexport_obj.dbExportToggle = False
        else:
            self.labelConnectionEnable.config(bg="green", text="enabled")
            dbexport_obj.dbExportToggle = True

    def add_013000(self, course: str):
        dbexport_obj.db_edit(datetime.date.today(), course, "01:30:00", "add")

def menuWindow():
    rootMenu = tk.Tk()  
    rootMenu.geometry("800x400")  


    menu = MenuWindow(rootMenu)
    

    # Button to update label  
    #tk.Button(rootMenu, text="Click Me", command=show).pack()  

    menuLabel = tk.Label(rootMenu, text=" ", anchor="w")  
    menuLabel.pack()  
    rootMenu.mainloop()  

