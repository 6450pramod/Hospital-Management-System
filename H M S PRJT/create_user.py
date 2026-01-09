import bcrypt
import mysql.connector

username = "admin"
plain_password = "admin123"
role = "admin"

hashed_password = bcrypt.hashpw(
    plain_password.encode(),
    bcrypt.gensalt()
)

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Pramod",
    database="hospital"
)

cur = conn.cursor()
cur.execute(
    "INSERT INTO users (username, password, role) VALUES (%s,%s,%s)",
    (username, hashed_password, role)
)

conn.commit()
conn.close()

print("✅ Admin user created")
print("Username:", username)
print("Password:", plain_password)
