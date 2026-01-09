from tkinter import *
from tkinter import messagebox
import mysql.connector

def login():
    user = txt_user.get()
    pwd = txt_pass.get()

    conn = mysql.connector.connect(
        host="localhost",
        username="root",
        password="Pramod",
        database="hospital"
    )
    cur = conn.cursor()
    cur.execute("SELECT role FROM users WHERE username=%s AND password=%s",
                (user, pwd))
    result = cur.fetchone()
    conn.close()

    if result:
        role = result[0]
        root.destroy()
        import hospital   # open main system
        hospital.user_role = role
    else:
        messagebox.showerror("Error", "Invalid Login")

root = Tk()
root.title("Login")
root.geometry("300x200")

Label(root, text="Username").pack()
txt_user = Entry(root)
txt_user.pack()

Label(root, text="Password").pack()
txt_pass = Entry(root, show="*")
txt_pass.pack()

Button(root, text="Login", command=login).pack(pady=10)
root.mainloop()
