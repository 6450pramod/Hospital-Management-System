from tkinter import*
from tkinter import ttk
import random
import time
import datetime
from tkinter import messagebox
import mysql.connector
user_role = None
from reportlab.pdfgen import canvas
import bcrypt
import os
import platform







def open_hospital(parent):
    hospital = Toplevel(parent)
    Hospital(hospital)



class Login:
    def __init__(self, root):
        self.root = root
        self.root.title("Login")
        self.root.geometry("300x200")

        Label(root, text="Username").pack()
        self.username = StringVar()
        Entry(root, textvariable=self.username).pack()

        Label(root, text="Password").pack()
        self.password = StringVar()
        Entry(root, textvariable=self.password, show="*").pack()

        Button(root, text="Login", command=self.login).pack(pady=10)




    def login(self):
        global user_role

        conn = mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        cur = conn.cursor()
        cur.execute("SELECT password, role FROM users WHERE username=%s",(self.username.get(),))
        row = cur.fetchone()
        conn.close()
        if row:
            db_password, role = row
            if bcrypt.checkpw(self.password.get().encode(), db_password):
                user_role = role
                open_hospital(self.root)
                self.root.withdraw()  # ✅ just open hospital
            else:
                messagebox.showerror("Error", "Wrong Password")
        else:
            messagebox.showerror("Error", "User not found")

    

class Hospital:
    def logout(self):
        global user_role
        user_role = None
        self.root.destroy()



    def generate_patient_id(self):
        year = datetime.datetime.now().year

        conn = mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        cur = conn.cursor()
        cur.execute("SELECT Patient_Id FROM hospital_record ORDER BY Patient_Id DESC LIMIT 1")
        row = cur.fetchone()
        conn.close()

        if row and row[0]:
            last_no = int(row[0].split("-")[-1])
            new_no = last_no + 1
        else:
            new_no = 1

        patient_id = f"PAT-{year}-{new_no:04d}"
        self.PatientId.set(patient_id)


    #Generate reference number function------

    def generate_reference(self):
        year = datetime.datetime.now().year

        conn = mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        cur = conn.cursor()

        cur.execute("""SELECT Reference_No FROM hospital_record ORDER BY Reference_No DESC LIMIT 1""")
        row = cur.fetchone()
        conn.close()

        if row:
            last_no = int(row[0].split("-")[-1])
            new_no = last_no + 1
        else:
            new_no = 1

        ref_no = f"REF-{year}-{new_no:04d}"
        self.ref.set(ref_no)



    def print_prescription(self):
        # ---------- VERIFY SERIAL NUMBER ----------
        conn = mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        cur = conn.cursor()
        cur.execute("SELECT Reference_No FROM hospital_record WHERE Reference_No=%s",(self.ref.get(),))
        result = cur.fetchone()
        conn.close()

        if not result:
            messagebox.showerror("Invalid Serial Number","This prescription is not saved in database.\nPlease save data before printing.")
            return

        name = self.PatientName.get()
        if name == "":
            messagebox.showerror("Error", "Enter Patient Name first")
            return

        # Create folder if not exists
        folder = "Prescriptions"
        if not os.path.exists(folder):
            os.makedirs(folder)

        # File path
        file_path = os.path.join(folder, f"{name}_prescription.pdf")

        #Create PDF
        c = canvas.Canvas(file_path)
        # ---------- HEADER ----------
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(300, 820, "HOSPITAL PRESCRIPTION")

        # ---------- DEVELOPER TAG (TOP RIGHT) ----------
        c.setFont("Helvetica", 9)
        c.drawRightString(580, 830, "Tch_Developer</>")

        # ---------- DATE & TIME ----------
        now = datetime.datetime.now()
        current_date = now.strftime("%d-%m-%Y")
        current_time = now.strftime("%H:%M:%S")

        c.setFont("Helvetica", 10)
        c.drawRightString(580, 780, f"Date: {current_date}")
        c.drawRightString(580, 765, f"Time: {current_time}")


        # ---------- SERIAL NUMBER ----------
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, 780, f"Serial No: {self.ref.get()}")



        c.setFont("Helvetica-Bold", 14)
        c.setFont("Helvetica", 12)

        # ---------- PRESCRIPTION DETAILS ----------
        c.setFont("Helvetica-Bold", 13)
        c.drawString(50, 740, "PRESCRIPTION DETAILS")
        c.line(50, 735, 560, 735)
        c.setFont("Helvetica", 11)

        y = 710        # starting Y position
        gap = 18       # line gap

        details = [
            # ---- PRIMARY DETAILS ----
            ("Reference No", self.ref.get()),
            ("Patient ID", self.PatientId.get()),
            ("Patient Name", self.PatientName.get()),
            ("NHS Number", self.nhsNumber.get()),
            ("Tablet Name", self.Nameoftablets.get()),

            # ---- MEDICATION DETAILS ----
            ("Dose", self.Dose.get()),
            ("No of Tablets", self.NumberofTablets.get()),
            ("Lot", self.Lot.get()),
            ("Issue Date", self.Issuedate.get()),
            ("Exp Date", self.ExpDate.get()),
            ("Daily Dose", self.DailyDose.get()),
            ("Storage Advice", self.StorageAdvice.get()),

            # ---- PATIENT DETAILS ----
            ("DOB", self.DateOfBirth.get()),
            ("Address", self.PatientAddress.get()),
                ]


        for label, value in details:
            c.drawString(50, y, f"{label}: {value}")
            y -= gap


        #Save PDF
        c.save()

        # 5️⃣ Auto print (Windows)
        if platform.system() == "Windows":
            os.startfile(file_path, "print")

        messagebox.showinfo("Printed", "Prescription saved and sent to printer")



    def update_datetime(self):
        now = datetime.datetime.now()
        self.current_date.set(now.strftime("Date: %d-%m-%Y"))
        self.current_time.set(now.strftime("Time: %H:%M:%S"))
        self.root.after(1000, self.update_datetime)  # update every second

    
    def __init__(self,root):
        self.root=root
        self.root.title("Hospital Management System")
        self.root.geometry("1540x800+0+0")

        #Variable declaration for button function working
        self.Nameoftablets=StringVar()
        self.ref=StringVar()
        self.Dose=StringVar()
        self.NumberofTablets=StringVar()
        self.Lot=StringVar()
        self.Issuedate=StringVar()
        self.ExpDate=StringVar()
        self.DailyDose=StringVar()
        self.sideEffect=StringVar()
        self.FurtherInformation=StringVar()
        self.StorageAdvice=StringVar()
        self.BloodPressure=StringVar()
        self.HowToUseMedication=StringVar()
        self.PatientId=StringVar()
        self.nhsNumber=StringVar()
        self.PatientName=StringVar()
        self.DateOfBirth=StringVar()
        self.PatientAddress=StringVar()
        self.search_var = StringVar()
        self.generate_reference()
        self.generate_patient_id()
        self.current_date = StringVar()
        self.current_time = StringVar()

        


        lbltitle=Label(self.root,bd=20,relief=RIDGE,text="HOSPITAL MANAGEMENT SYSTEM",fg="red",bg="white",font=("times new roman",50,"bold"))
        lbltitle.pack(side=TOP,fill=X)

        lblDateTime = Frame(self.root, bg="white",height=30)
        lblDateTime.pack(fill=X,pady=(0, 5))

        Label(lblDateTime,textvariable=self.current_date,font=("arial",12,"bold"),bg="white",fg="blue").pack(side=LEFT, padx=20)

        Label(lblDateTime,textvariable=self.current_time,font=("arial",12,"bold"),bg="white",fg="green").pack(side=RIGHT, padx=20)



        #---------Data Frame------------
        Dataframe=Frame(self.root,bd=20,relief=RIDGE)
        Dataframe.place(x=0,y=160,width=1530,height=400)


        Buttonframe = Frame(self.root, bd=10, relief=RIDGE, bg="white")
        Buttonframe.place(x=0, y=570, width=1530, height=80)


        #----------Left Data Frame-------------------------
        DataframeLeft=LabelFrame(Dataframe,bd=10,relief=RIDGE,padx=20,
                                                        font=("arial",12,"bold"),text="Patient Information")
        DataframeLeft.place(x=0,y=5,width=980,height=350)


        #----------Right Data Frame-------------------------
        DataframeRight=LabelFrame(Dataframe,bd=10,relief=RIDGE,padx=20,
                                                        font=("arial",12,"bold"),text="Prescription")
        DataframeRight.place(x=990,y=5,width=460,height=350)


        #----------Button Frame------------
        Buttonframe = Frame(self.root, bd=10, relief=RIDGE, bg="white")
        Buttonframe.place(x=0, y=570, width=1530, height=80)

        
        searchFrame = Frame(self.root, bd=10, relief=RIDGE)
        searchFrame.place(x=0, y=630, width=1530, height=40)

        Label(searchFrame, text="Search:", font=("arial",12,"bold")).pack(side=LEFT, padx=10)
        Entry(searchFrame, textvariable=self.search_var, width=30).pack(side=LEFT)
        Button(searchFrame, text="Search", command=self.search).pack(side=LEFT, padx=10)


        #----------Details Frame------------
        Detailsframe=Frame(self.root,bd=20,relief=RIDGE)
        Detailsframe.place(x=0,y=660,width=1530,height=200)


        #============================================Dataframe Left Button label====================================================================================
        #Tablet Name And Combobox----------------------1
        lblNameTablet=Label(DataframeLeft,text="Names Of Tablets",font=("arial",12,"bold"))
        lblNameTablet.grid(row=0,column=0,padx=2,pady=6,sticky=W)


        comNametablet=ttk.Combobox(DataframeLeft,textvariable=self.Nameoftablets,state="readonly",font=("arial",12,"bold"),
                                                    width=33)
        comNametablet["values"]=("Nice","Corona Vacacine","Acetaminophen","Amlodipine","Ativan")
        comNametablet.current(0)
        comNametablet.grid(row=0,column=1)

        #Reference NO-----------------------------------2
        lblref=Label(DataframeLeft,font=("arial",12,"bold"),text="Reference No:")
        lblref.grid(row=1,column=0,sticky=W,padx=2)
        txtref=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.ref,width=35,state="readonly")
        txtref.grid(row=1,column=1)

        

        #Dose----------------------------------3
        lblDose=Label(DataframeLeft,font=("arial",12,"bold"),text="Dose:")
        lblDose.grid(row=2,column=0,sticky=W,padx=2,pady=4)
        txtDose=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.Dose,width=35)
        txtDose.grid(row=2,column=1)


        #No Of Tablets----------------------------------4
        lblNoOfTablets=Label(DataframeLeft,font=("arial",12,"bold"),text="No Of Tablets:")
        lblNoOfTablets.grid(row=3,column=0,sticky=W,padx=2,pady=6)
        txtNoOfTablets=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.NumberofTablets,width=35)
        txtNoOfTablets.grid(row=3,column=1)


        #Lot---------------------------------------------5
        lblLot=Label(DataframeLeft,font=("arial",12,"bold"),text="Lot:")
        lblLot.grid(row=4,column=0,sticky=W,padx=2,pady=6)
        txtLot=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.Lot,width=35)
        txtLot.grid(row=4,column=1)

        
        #Issue Date--------------------------------------------6
        lblissueDate=Label(DataframeLeft,font=("arial",12,"bold"),text="Issue Date:")
        lblissueDate.grid(row=5,column=0,sticky=W,padx=2,pady=6)
        txtissueDate=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.Issuedate,width=35)
        txtissueDate.grid(row=5,column=1)


        #Expired date------------------------------------7
        lblExpDate=Label(DataframeLeft,font=("arial",12,"bold"),text="Exp Date:")
        lblExpDate.grid(row=6,column=0,sticky=W,padx=2,pady=6)
        txtExpDate=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.ExpDate,width=35)
        txtExpDate.grid(row=6,column=1)


        #Daily Dose-------------------------------------8
        lblDailyDose=Label(DataframeLeft,font=("arial",12,"bold"),text="Daily Dose:")
        lblDailyDose.grid(row=7,column=0,sticky=W,padx=2,pady=4)
        txtDailyDose=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.DailyDose,width=35)
        txtDailyDose.grid(row=7,column=1)


        #Side Effect---------------------------------9
        lblSideEffect=Label(DataframeLeft,font=("arial",12,"bold"),text="Side Effect:")
        lblSideEffect.grid(row=8,column=0,sticky=W,padx=2,pady=6)
        txtSideEffect=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.sideEffect,width=35)
        txtSideEffect.grid(row=8,column=1)


        #Further Info-------------------------------10
        lblFurtherinfo=Label(DataframeLeft,font=("arial",12,"bold"),text="Further Information:")
        lblFurtherinfo.grid(row=0,column=2,sticky=W,padx=2)
        txtFurtherinfo=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.FurtherInformation,width=35)
        txtFurtherinfo.grid(row=0,column=3)

        #Blood Pressure---------------------------11
        lblBloodPressure=Label(DataframeLeft,font=("arial",12,"bold"),text="Blood Pressure:")
        lblBloodPressure.grid(row=1,column=2,sticky=W,padx=2,pady=6)
        txtBloodPressure=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.BloodPressure,width=35)
        txtBloodPressure.grid(row=1,column=3)


        #Storage Advice----------------------------12
        lblStorage=Label(DataframeLeft,font=("arial",12,"bold"),text="Storage Advice:")
        lblStorage.grid(row=2,column=2,sticky=W,padx=2,pady=6)
        txtStorage=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.StorageAdvice,width=35)
        txtStorage.grid(row=2,column=3)


        #Medication---------------------------------13
        lblMedicine=Label(DataframeLeft,font=("arial",12,"bold"),text="Medication:")
        lblMedicine.grid(row=3,column=2,sticky=W,padx=2,pady=6)
        txtMedicine=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.HowToUseMedication,width=35)
        txtMedicine.grid(row=3,column=3)


        #Patient Id----------------------------------14
        lblPatientId=Label(DataframeLeft,font=("arial",12,"bold"),text="Patient Id:")
        lblPatientId.grid(row=4,column=2,sticky=W,padx=2,pady=6)
        txtPatientId=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.PatientId,width=35,state="readonly")
        txtPatientId.grid(row=4,column=3)


        #NHS Number----------------------------------------15
        lblNhsNumber=Label(DataframeLeft,font=("arial",12,"bold"),text="NHS Number:")
        lblNhsNumber.grid(row=5,column=2,sticky=W,padx=2,pady=6)
        txtNhsNumber=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.nhsNumber,width=35)
        txtNhsNumber.grid(row=5,column=3)


        #Patient Name--------------------------------------16
        lblPatientName=Label(DataframeLeft,font=("arial",12,"bold"),text="Patient Name:")
        lblPatientName.grid(row=6,column=2,sticky=W,padx=2,pady=6)
        txtPatientName=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.PatientName,width=35)
        txtPatientName.grid(row=6,column=3)


        #DOB-----------------------------------17
        lblDateOfBirth=Label(DataframeLeft,font=("arial",12,"bold"),text="Date Of Birth:")
        lblDateOfBirth.grid(row=7,column=2,sticky=W,padx=2,pady=6)
        txtDateOfBirth=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.DateOfBirth,width=35)
        txtDateOfBirth.grid(row=7,column=3)


        #Patient Address----------------------------18
        lblPatientAddress=Label(DataframeLeft,font=("arial",12,"bold"),text="Patient Address:")
        lblPatientAddress.grid(row=8,column=2,sticky=W,padx=2,pady=6)
        txtPatientAddress=Entry(DataframeLeft,font=("arial",13,"bold"),textvariable=self.PatientAddress,width=35)
        txtPatientAddress.grid(row=8,column=3)




        #=============================================DATA FRAME RIGHT BUTTON LABEL===============================================
        self.txtPrescription=Text(DataframeRight,font=("arial",12,"bold"),width=45,height=16)
        self.txtPrescription.grid(row=0,column=0,padx=2,pady=6)



        #===========================Buttons of mid frame=========================================================================================

        btn_width = 18
        btn_height = 2

        self.btnPrescription = Button(Buttonframe, text="Prescriptions",font=("arial",12,"bold"), fg="white", bg="green",width=btn_width, height=btn_height,command=self.iPrescription)
        self.btnPrescription.grid(row=0, column=0, padx=4, pady=10)

        self.btnPrescriptionData = Button(Buttonframe, text="Prescription Data",font=("arial",12,"bold"), fg="white", bg="green",width=btn_width, height=btn_height,command=self.iPrescriptionData)
        self.btnPrescriptionData.grid(row=0, column=1, padx=4, pady=10)

        self.btnUpdate = Button(Buttonframe, text="Update",font=("arial",12,"bold"), fg="white", bg="green",width=btn_width, height=btn_height,command=self.update)
        self.btnUpdate.grid(row=0, column=2, padx=4, pady=10)

        self.btnDelete = Button(Buttonframe, text="Delete",font=("arial",12,"bold"), fg="white", bg="green",width=btn_width, height=btn_height,command=self.iDelete)
        self.btnDelete.grid(row=0, column=3, padx=4, pady=10)

        self.btnClear = Button(Buttonframe, text="Clear",font=("arial",12,"bold"), fg="white", bg="green",width=btn_width, height=btn_height,command=self.iClear)
        self.btnClear.grid(row=0, column=4, padx=4, pady=10)

        self.btnPrint = Button(Buttonframe, text="Print",font=("arial",12,"bold"), fg="white", bg="blue",width=btn_width, height=btn_height,command=self.print_prescription)
        self.btnPrint.grid(row=0, column=5, padx=4, pady=10)

        self.btnLogout = Button(Buttonframe, text="Logout",font=("arial",12,"bold"), fg="white", bg="red",width=btn_width, height=btn_height,command=self.logout)
        self.btnLogout.grid(row=0, column=6, padx=4, pady=10)

        self.btnExit = Button(Buttonframe, text="Exit",font=("arial",12,"bold"), fg="white", bg="darkgreen",width=btn_width, height=btn_height,command=self.iExit)
        self.btnExit.grid(row=0, column=7, padx=4, pady=10)


        #=======================================================TABLE======================================================
        #------------------------------Scroll Bar-----------------------
        scroll_x=ttk.Scrollbar(Detailsframe,orient=HORIZONTAL)
        scroll_y=ttk.Scrollbar(Detailsframe,orient=VERTICAL)
        self.hospital_table=ttk.Treeview(Detailsframe,column=("nameoftablet","ref","dose","nooftablets","lot","issuedate","expdate",
                                                              "dailydose","storage","nhsnumber","pname","dob","address"),xscrollcommand=scroll_x.set,yscrollcommand=scroll_y.set)
        scroll_x.pack(side=BOTTOM,fill=X)
        scroll_y.pack(side=RIGHT,fill=Y)




        self.hospital_table.heading("nameoftablet",text="Name Of Tablets")
        self.hospital_table.heading("ref",text="Reference No")
        self.hospital_table.heading("dose",text="Dose")
        self.hospital_table.heading("nooftablets",text="No Of Tablets")
        self.hospital_table.heading("lot",text="Lot")
        self.hospital_table.heading("issuedate",text="Issue Date")
        self.hospital_table.heading("expdate",text="Exp Date")
        self.hospital_table.heading("dailydose",text="Daily Dose")
        self.hospital_table.heading("storage",text="Storage")
        self.hospital_table.heading("nhsnumber",text="NHS Number")
        self.hospital_table.heading("pname",text="Patient Name")
        self.hospital_table.heading("dob",text="DOB")
        self.hospital_table.heading("address",text="Address")

        self.hospital_table["show"]="headings"


        self.hospital_table.column("nameoftablet",width=100)
        self.hospital_table.column("ref",width=100)
        self.hospital_table.column("dose",width=100)
        self.hospital_table.column("nooftablets",width=100)
        self.hospital_table.column("lot",width=100)
        self.hospital_table.column("issuedate",width=100)
        self.hospital_table.column("expdate",width=100)
        self.hospital_table.column("dailydose",width=100)
        self.hospital_table.column("storage",width=100)
        self.hospital_table.column("nhsnumber",width=100)
        self.hospital_table.column("pname",width=100)
        self.hospital_table.column("dob",width=100)
        self.hospital_table.column("address",width=100)


        self.hospital_table.pack(fill=BOTH,expand=1)
        self.hospital_table.bind("<ButtonRelease-1>",self.get_cursor)

        # ---- Role based access ----
        if user_role != "admin":
            self.btnUpdate.config(state=DISABLED)
            self.btnDelete.config(state=DISABLED)

        self.fetch_data()
        self.update_datetime()



    #-------------------Database Functionlity working info-------------------
    def iPrescriptionData(self):
        if self.Nameoftablets.get()=="" or self.ref.get()=="":
            messagebox.showerror("Error","All fields are required!")
            return

        conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Pramod",
        database="hospital"
            )
        my_cursor = conn.cursor()
        my_cursor.execute("""INSERT INTO hospital_record(Patient_Id, Nameoftablets, Reference_No, Dose, No_of_Tablets, Lot, Issue_Date, Exp_Date, Daily_Dose, Storage, NHS_Number, Patient_Name, DOB, Address)VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", (
                                                                                                                                                                                                        self.PatientId.get(),
                                                                                                                                                                                                        self.Nameoftablets.get(),
                                                                                                                                                                                                        self.ref.get(),
                                                                                                                                                                                                        self.Dose.get(),
                                                                                                                                                                                                        self.NumberofTablets.get(),
                                                                                                                                                                                                        self.Lot.get(),
                                                                                                                                                                                                        self.Issuedate.get(),
                                                                                                                                                                                                        self.ExpDate.get(),
                                                                                                                                                                                                        self.DailyDose.get(),
                                                                                                                                                                                                        self.StorageAdvice.get(),
                                                                                                                                                                                                        self.nhsNumber.get(),
                                                                                                                                                                                                        self.PatientName.get(),
                                                                                                                                                                                                        self.DateOfBirth.get(),
                                                                                                                                                                                                        self.PatientAddress.get()
                                                                                                                                                                                                        ))


        conn.commit()
        conn.close()
        self.fetch_data()
        messagebox.showinfo("Success", "Prescription data inserted Successfully")
        self.generate_reference()




    def iPrescription(self):
        self.txtPrescription.delete("1.0", END)
        self.txtPrescription.insert(END, "PRESCRIPTION DETAILS\n")
        self.txtPrescription.insert(END, f"Tablet Name: {self.Nameoftablets.get()}\n")
        self.txtPrescription.insert(END, f"Reference No: {self.ref.get()}\n")
        self.txtPrescription.insert(END, f"Dose: {self.Dose.get()}\n")
        self.txtPrescription.insert(END, f"No of Tablets: {self.NumberofTablets.get()}\n")
        self.txtPrescription.insert(END, f"Patient Name: {self.PatientName.get()}\n")
        self.txtPrescription.insert(END, f"DOB: {self.DateOfBirth.get()}\n")
        self.txtPrescription.insert(END, f"Address: {self.PatientAddress.get()}\n")


    
    def update(self):
        if user_role != "admin":
            messagebox.showerror("Access Denied", "Only Admin can update records")
            return

        conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Pramod",
        database="hospital"
                )
        my_cursor = conn.cursor()

        my_cursor.execute("""
            UPDATE hospital_record SET
            Nameoftablets=%s,
            Dose=%s,
            No_of_Tablets=%s,
            Lot=%s,
            Issue_Date=%s,
            Exp_Date=%s,
            Daily_Dose=%s,
            Storage=%s,
            NHS_Number=%s,
            Patient_Name=%s,
            DOB=%s,
            Address=%s
            WHERE Reference_No=%s
            """, (
            self.Nameoftablets.get(),
            self.Dose.get(),
            self.NumberofTablets.get(),
            self.Lot.get(),
            self.Issuedate.get(),
            self.ExpDate.get(),
            self.DailyDose.get(),
            self.StorageAdvice.get(),
            self.nhsNumber.get(),
            self.PatientName.get(),
            self.DateOfBirth.get(),
            self.PatientAddress.get(),
            self.ref.get()
            ))

        conn.commit()
        conn.close()
        self.fetch_data()
        messagebox.showinfo("Update","Record Updated Successfully")



    def fetch_data(self):
        conn=mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        my_cursor=conn.cursor()
        my_cursor.execute("select * from hospital_record")
        rows=my_cursor.fetchall()
        if len(rows)!=0:
            self.hospital_table.delete(*self.hospital_table.get_children())
            for i in rows:
                self.hospital_table.insert("",END,values=i)
            conn.commit()
        conn.close()   




    def get_cursor(self,event=""):
        cursor_row=self.hospital_table.focus()
        content=self.hospital_table.item(cursor_row)
        row=content["values"]
        self.PatientId.set(row[0])
        self.Nameoftablets.set(row[1])
        self.ref.set(row[2])
        self.Dose.set(row[3])
        self.NumberofTablets.set(row[4])
        self.Lot.set(row[5])
        self.Issuedate.set(row[6])
        self.ExpDate.set(row[7])
        self.DailyDose.set(row[8])
        self.StorageAdvice.set(row[9])
        self.nhsNumber.set(row[10])
        self.PatientName.set(row[11])
        self.DateOfBirth.set(row[12])
        self.PatientAddress.set(row[13])



    



    def iDelete(self):
        if user_role != "admin":
            messagebox.showerror("Access Denied", "Only Admin can delete records")
            return

        conn=mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        my_cursor=conn.cursor()
        query="delete from hospital_record where Reference_No=%s"
        value=(self.ref.get(),)
        my_cursor.execute(query,value)


        conn.commit()
        conn.close()
        self.fetch_data()
        messagebox.showinfo("Delete","Patient record has been deleted successfully")




    def iClear(self):
        self.Nameoftablets.set("Nice")
        self.generate_reference()
        self.Dose.set("")
        self.NumberofTablets.set("")
        self.Lot.set("")
        self.Issuedate.set("")
        self.ExpDate.set("")
        self.DailyDose.set("")
        self.sideEffect.set("")
        self.FurtherInformation.set("")
        self.StorageAdvice.set("")
        self.BloodPressure.set("")
        self.HowToUseMedication.set("")
        self.PatientId.set("")
        self.nhsNumber.set("")
        self.PatientName.set("")
        self.DateOfBirth.set("")
        self.PatientAddress.set("")
        self.txtPrescription.delete("1.0",END)





   
    def iExit(self):
        iExit = messagebox.askyesno(
        "Hospital Management System",
        "Confirm you want to exit"
            )
        if iExit:
            self.root.destroy()



    def search(self):
        if self.search_var.get() == "":
            self.fetch_data()
            return
        conn = mysql.connector.connect(host="localhost",user="root",password="Pramod",database="hospital")
        cur = conn.cursor()
        cur.execute("""SELECT * FROM hospital_record WHERE Reference_No=%s OR Patient_Name=%s""", (self.search_var.get(), self.search_var.get()))
        rows = cur.fetchall()

        self.hospital_table.delete(*self.hospital_table.get_children())
        for row in rows:
            self.hospital_table.insert("", END, values=row)
        conn.close()


        

        


root = Tk()
Login(root)
root.mainloop()



