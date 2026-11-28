import tkinter as tk  
import datetime
from tkcalendar import Calendar
from stopwatch_new_db_access import *
import stopwatchConfig as config

#global var


courses = config.courses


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

        self.menuButtonTextList = ["Overwrite Database", "Get from Database"]
        self.menuButtonFunctionList = [self.export_db, self.get_db]
        self.menuButtonList = []

        self.dateIn = False #date input in menu window
        self.moduleIn = False
        self.timeIn = False

        # Add Calendar
        self.cal = Calendar(rootMenu, selectmode = 'day',
                    year = datetime.datetime.now().year, 
                    month = datetime.datetime.now().month,
                    day = datetime.datetime.now().day,
                    format="y-mm-dd")
        self.cal.place(x=10, y=10)

            
        self.feedbackliste = ["Date", "Total"] + courses

        placementX = [200,280,410]
        placementY = [10, 40, 70, 100, 130, 160, 190]

        for i in range(len(self.menuButtonTextList)):
            temp_var = tk.Button(rootMenu, text=self.menuButtonTextList[i], command=self.menuButtonFunctionList[i], justify="left")
            temp_var.place(x=10, y=10+190+30*i)
            self.menuButtonList.append(temp_var)

        #global labelConnectionEnable
        self.labelConnectionEnable = tk.Label(rootMenu, bg="green", text="enabled")
        #self.labelConnectionEnable.place(x=120, y=12)
        
        tk.Label(rootMenu, text="Select date, module and enter time", font=("Arial Black", 16)).place(x=placementX[1], y=placementY[0]-5)

        self.module_select_buttons = {}

        for i in range(len(courses)):
            if "module_" not in courses[i]:
                course = courses[i]
                temp = tk.Button(rootMenu, text=course, command=lambda c=course: self.save_module_selection(c), width=7, bg="lightgray")
                temp.place(x=280+70*i, y=placementY[1])
                self.module_select_buttons[course] = temp

        #tk.Label(rootMenu, text="Date").place(x=placementX[2], y=placementY[1])
        #tk.Label(rootMenu, text="Module").place(x=placementX[2], y=placementY[2])
        tk.Label(rootMenu, text="Time (HH:MM:SS)").place(x=placementX[2], y=placementY[3])
        self.feedback = tk.Label(rootMenu, text="")
        self.feedback.place(x = placementX[1], y = placementY[4])
        self.feedbackSuccess = tk.Label(rootMenu, text="", fg="red")
        self.feedbackSuccess.place(x = placementX[1], y = placementY[5])

        #Out of use because of self.cal
        """
        self.entryFieldDate = tk.Entry(rootMenu)
        self.entryFieldDate.place(x=placementX[1], y=placementY[1])
        self.entryFieldDate.bind("<Return>", self.takeEntryDate) 
        
        self.entryFieldModule = tk.Entry(rootMenu)
        self.entryFieldModule.place(x=placementX[1], y=placementY[2])
        self.entryFieldModule.bind("<Return>", self.takeEntryModule)
        """

        self.entryFieldTime = tk.Entry(rootMenu)
        self.entryFieldTime.place(x=placementX[1], y=placementY[3])
        self.entryFieldTime.bind("<Return>", self.takeEntryTime)

    def getDate_yyyy_mm_dd(self):
        falsformateddate = self.cal.get_date()
        temp_l = falsformateddate.split(".")
        return "20"+temp_l[2]+"-"+temp_l[1]+"-"+temp_l[0]

    def save_module_selection(self, module):
        self.moduleIn = module
        for value in self.module_select_buttons.values():
            value.config(bg="lightgray")
        self.module_select_buttons[module].config(bg="green")
        self.feedback.config(text = f"{self.moduleIn} - VALID")

        

    #Out of use because of self.cal
    """
    def takeEntryDate(self, entry):
        dataIn = self.entryFieldDate.get()
        if validateDate(dataIn):
            self.dateIn = dataIn
            self.feedback.config(text = f"{dataIn} - VALID")
        else:
            self.feedback.config(text = f"{dataIn} - wrong date format, try YYYY-MM-DD")


    def takeEntryModule(self, entry):
        dataIn = self.entryFieldModule.get()
        self.dateIn = self.getDate_yyyy_mm_dd()
        if dataIn in courses:
            self.moduleIn = dataIn
            self.feedback.config(text = f"{dataIn} - VALID")
        else:
            self.feedback.config(text = f"{dataIn} - not a module")
    """

    def takeEntryTime(self, entry):
        dataIn = self.entryFieldTime.get()
        if validateTime(dataIn):
            self.timeIn = dataIn
            self.feedback.config(text = f"{dataIn} - VALID")
        else:
            self.feedback.config(text = f"{dataIn} - wrong time format, try HH:MM:SS")
            

    def export_db(self): #overwrite-button
        self.dateIn=self.getDate_yyyy_mm_dd()
        if self.dateIn and self.timeIn and self.moduleIn:
            feedbackFromDB = db_access_obj.db_write_module_to_date(self.dateIn, self.moduleIn, self.timeIn)
            self.feedbackSuccess.config(text = f"ADDED: {self.timeIn} to {self.moduleIn} //{str(feedbackFromDB)}")
            #self.dateIn = False
            #self.moduleIn = False
            #self.timeIn = False    
            config.db_updated_flag = True # Set flag for updating UI and temp_data in main
        else:
            self.feedbackSuccess.config(text = f"you need to confirm the inputs (date:{self.dateIn},time:{self.timeIn},module:{self.moduleIn})")






    def get_db(self): #bound to button in menu window

        #               Date        Total       General     ADS         LA          BKS         self.dbS         Propra
        #current_data = ("2026-05-10", "02:21:00", "00:03:00", "00:00:00", "00:00:00", "01:51:00", "00:00:00", "00:27:00")
        self.dateIn = self.getDate_yyyy_mm_dd()

        if self.dateIn:
            feedbackFromDBedited = db_access_obj.db_read_all_from_date(self.dateIn)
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
        

def menuWindow():
    rootMenu = tk.Tk()  
    rootMenu.geometry("800x400")  


    menu = MenuWindow(rootMenu)
    


    # Button to update label  
    #tk.Button(rootMenu, text="Click Me", command=show).pack()  

    menuLabel = tk.Label(rootMenu, text=" ", anchor="w")  
    menuLabel.pack()  
    rootMenu.mainloop()  

