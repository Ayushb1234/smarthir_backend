import psycopg2

conn = psycopg2.connect(
    dbname="smarthire",
    user="postgres",
    password="Ayush",
    host="localhost",
    port="5432"
)

print("Connected successfully 🚀")
conn.close()
