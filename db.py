
import mysql.connector

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="Ayush23569",
        database="wanderly"
    )

    return connection
