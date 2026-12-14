from fastapi import FastAPI, Form, Cookie
from fastapi.responses import RedirectResponse, JSONResponse, Response
from walidacja import walidacja
from sesja import gen_sesje, usun_sesje, pobierz_uzytkownika
from data import dane_klienta, dane_admina, dane_historia
from logi import zapis_log, dopisz_udane, usun_wpis_log, zmien_status
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST
import datetime

app = FastAPI(root_path="/api")

LICZNIK = Counter("login_attemps", "Licznik prób logowań do systemu", ["udane"])
LICZNIK_HEALTH = Counter("healtcheck_number", "Licznik wywołań healthcheck w systemie")


@app.post('/sesja')
def pobierz_dane(username: str = Form(...), password: str = Form(...)):
    log_id = zapis_log(username, password)
    access = walidacja(username, password)
    if access > 0:
        if log_id != 0:
            dopisz_udane(log_id)
            LICZNIK.labels(udane="true").inc()
        if access == 2:
            res =RedirectResponse(url='http://localhost:8080/admin.html', status_code=303)
            res.set_cookie(key="session_id", value=gen_sesje(username), httponly=True, expires=300)
            return res
        res=RedirectResponse(url='http://localhost:8080/klient.html', status_code=303)
        res.set_cookie(key="session_id", value=gen_sesje(username), httponly=True, expires=300)
        return res
    
    LICZNIK.labels(udane="false").inc()

    return RedirectResponse(url='http://localhost:8080?error=1', status_code=303)

@app.get('/sesja')
def logout(session_id: str = Cookie(None)):
    if session_id == None:
        return JSONResponse(content=False, status_code=404)
    user_id, _, _=pobierz_uzytkownika(session_id)
    print(user_id)
    if user_id:
        return JSONResponse(content=True, status_code=200)
    else:
        return JSONResponse(content=False, status_code=404)

@app.delete('/sesja')
def logout_delete(session_id: str = Cookie(None)):
    if usun_sesje(session_id):
        return JSONResponse(content=True, status_code=200)
    else:
        return JSONResponse(content=False, status_code=404)

@app.get("/klient")
def klient_session(session_id: str = Cookie(None)):
    user_id, _, exp = pobierz_uzytkownika(session_id)
    if exp < datetime.datetime.now(): 
        usun_sesje(session_id)
        return JSONResponse(content="session expired", status_code=440)
    dane = dane_klienta(user_id)
    if "error" in dane:
        if dane["error"] == "Brak danych":
            return JSONResponse(content=dane, status_code=404) 
        else:
            return JSONResponse(content=dane, status_code=500)
    return JSONResponse(content=dane, status_code=200)

@app.get("/admin/logi")
def admin(session_id: str = Cookie(None)):
    _, priv, exp = pobierz_uzytkownika(session_id)
    if exp < datetime.datetime.now(): 
        usun_sesje(session_id)
        return JSONResponse(content="session expired", status_code=440)
    if not priv: return JSONResponse(content="bad privlige", status_code=401)
    dane = dane_admina()
    if "error" in dane:
        if dane["error"] == "Brak danych":
            return JSONResponse(content=dane, status_code=404) 
        else:
            return JSONResponse(content=dane, status_code=500)
    return JSONResponse(content=dane_admina(), status_code=200)

@app.get("/admin/historia")
def admin_historia(session_id: str = Cookie(None)):
    _, priv, exp = pobierz_uzytkownika(session_id)
    if exp < datetime.datetime.now(): 
        usun_sesje(session_id)
        return JSONResponse(content="session expired", status_code=440)
    if not priv: JSONResponse(content="bad privlige", status_code=401)
    dane = dane_historia()
    if "error" in dane:
        if dane["error"] == "Brak danych":
            return JSONResponse(content=dane, status_code=404) 
        else:
            return JSONResponse(content=dane, status_code=500)
    return JSONResponse(content=dane_historia(), status_code=200)


@app.get("/health")
def health():
    LICZNIK_HEALTH.inc()
    return {"status": "ok"}

@app.delete("/admin/{id_admina}/{id_wpisu}")
def delete_log_by_id(id_admina, id_wpisu: int, session_id: str = Cookie(None)):
    _, priv, exp = pobierz_uzytkownika(session_id)
    if exp < datetime.datetime.now(): 
        usun_sesje(session_id)
        return JSONResponse(content="session expired", status_code=440)
    if not priv: JSONResponse(content="bad privlige", status_code=401)
    if usun_wpis_log(id_admina, id_wpisu):
        return JSONResponse(content={"deleted": True}, status_code=200)
    else:
        return JSONResponse(content={"deleted": False}, status_code=500)


@app.post("/admin/{id_admina}/{id_wpisu}")
def modify_log_status(id_admina, id_wpisu: int, session_id: str = Cookie(None)):
    _, priv, exp = pobierz_uzytkownika(session_id)
    if exp < datetime.datetime.now(): 
        usun_sesje(session_id)
        return JSONResponse(content="session expired", status_code=440)
    if not priv: JSONResponse(content="bad privlige", status_code=401)
    if zmien_status(id_admina, id_wpisu):
        return JSONResponse(content={"modified":True}, status_code=200)
    else:
        return JSONResponse(content={"modified":False}, status_code=500)

@app.get('/metrics')
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)