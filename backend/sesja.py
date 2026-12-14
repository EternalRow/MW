import mysql.connector
import random
import os
import datetime

def gen_sesje(user):
    try:
        mydb = mysql.connector.connect(
        host="database",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"]
        )

        wynik=True
        cursor = mydb.cursor()
        while wynik:
            session_num=random.uniform(1,1000)
            query = "SELECT * FROM sesje WHERE id=%s;"
            cursor.execute(query, (session_num,))
            wynik = cursor.fetchone()

        print(f"Wynik zapytania: {wynik}", flush=True)
        query = "SELECT id, admin FROM dane WHERE email=%s;"
        cursor.execute(query, (user,))
        wynik = cursor.fetchone()
        print(f"Wynik zapytania: {wynik[0]}", flush=True)
        query = "INSERT INTO sesje VALUES (%s, %s, %s, %s);"
        now=datetime.datetime.now().replace(microsecond=0)+datetime.timedelta(minutes=5)
        cursor.execute(query, (session_num, wynik[0], wynik[1], now))
        cursor.close()
        mydb.commit()
        mydb.close()
        return session_num
    except Exception as e:
        print(f"Błąd bazy: {e}")
        return False

def pobierz_uzytkownika(session_id):
    try:
        mydb = mysql.connector.connect(
        host="database",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"]
        )
        cursor = mydb.cursor()
        query = "SELECT user_id, admin, expires FROM sesje WHERE id LIKE %s;"
        cursor.execute(query, (session_id,))
        wynik = cursor.fetchone()
        print(f"Wynik zapytania: {wynik}", flush=True)
        cursor.close()
        mydb.close()
        if wynik:
            return wynik[0], wynik[1], wynik[2]
        return False, False
    except Exception as e:
        print(f"Błąd bazy: {e}")
        return False, False


def usun_sesje(session_id):
    try:
        mydb = mysql.connector.connect(
        host="database",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"]
        )
        cursor = mydb.cursor()
        query = "DELETE FROM sesje WHERE id=%s;"
        cursor.execute(query, (session_id,))
        usuniete = cursor.rowcount
        cursor.close()
        mydb.commit()
        mydb.close()
        return usuniete > 0
    except Exception as e:
        print(f"Błąd bazy: {e}")
        return False