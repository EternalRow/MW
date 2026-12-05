import mysql.connector
import os

def dane_klienta(id):
    try:
        mydb = mysql.connector.connect(
        host="database",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"]
        )
        cursor = mydb.cursor()
        cursor.execute(f"SELECT first_name, last_name, balance, id FROM dane WHERE id={id};")
        wynik = cursor.fetchone()
        # print(f"Wynik zapytania: {wynik}", flush=True)
        cursor.close()
        mydb.close()
        if wynik:
            return {"imie": wynik[0], "nazwisko": wynik[1], "balans": wynik[2], "id": wynik[3]}
        return {"error": "Brak danych"}
    except Exception as e:
        print(f"Błąd bazy: {e}")
        return {"error": str(e)}

def dane_admina():
    try:
        mydb = mysql.connector.connect(
        host="database",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"]
        )
        cursor = mydb.cursor()
        cursor.execute(f"SELECT * FROM logi ORDER BY id DESC;")
        wynik = cursor.fetchall()
        #print(f"Wynik zapytania: {wynik}", flush=True)
        cursor.close()
        mydb.close()
        if wynik:
            return [{"id": rekord[0], "email_input": rekord[1], "pass_input": rekord[2], "log_in": rekord[3], "log_time": str(rekord[4]), "ip": rekord[5], "type": rekord[6]} for rekord in wynik]
        return {"error": "Brak danych"}
    except Exception as e:
        print(f"Błąd bazy: {e}")
        return {"error": str(e)}

def dane_historia():
    try:
        mydb = mysql.connector.connect(
        host="database",
        user="root",
        password=os.environ["MYSQL_ROOT_PASSWORD"],
        database=os.environ["MYSQL_DATABASE"]
        )
        cursor = mydb.cursor()
        cursor.execute(f"SELECT * FROM historia ORDER BY id DESC;")
        wynik = cursor.fetchall()
        # print(f"Wynik zapytania: {wynik}", flush=True)
        cursor.close()
        mydb.close()
        if wynik:
            return [{"id": rekord[0], "id_logu": rekord[1], "method": rekord[2], "executed_by": rekord[3], "execute_time": str(rekord[4])} for rekord in wynik]
        return {"error": "Brak danych"}
    except Exception as e:
        print(f"Błąd bazy: {e}")
        return {"error": str(e)}