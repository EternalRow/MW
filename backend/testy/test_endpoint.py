def test_session_valid(client):
    response = client.post("/api/sesja", data={"username": "mei.tanaka90@outlook.com", "password": "61722c144609ad958d44df764617a12c783544c9fc0f02d1e14715b7eca4a60a"})
    session_id = response.cookies.get("session_id")
    response = client.get("/api/sesja", cookies={"session_id": session_id})
    assert response.status_code == 200
    assert response.json() == True
    client.delete("/api/sesja", cookies={"session_id": session_id})

def test_session_invalid(client):
    response = client.get("/api/sesja", cookies={"session_id": "invalid"})
    assert response.status_code == 404
    assert response.json() == False

def test_session_none(client):
    response = client.get("/api/sesja")
    assert response.status_code == 404
    assert response.json() == False

def test_delete_session_valid(client):
    response = client.post("/api/sesja", data={"username": "mei.tanaka90@outlook.com", "password": "61722c144609ad958d44df764617a12c783544c9fc0f02d1e14715b7eca4a60a"})
    session_id = response.cookies.get("session_id")
    response = client.delete("/api/sesja", cookies={"session_id": session_id})
    assert response.status_code == 200
    assert response.json() == True

def test_delete_session_invalid(client):
    response = client.delete("/api/sesja", cookies={"session_id": "invalid"})
    assert response.status_code == 404
    assert response.json() == False

def test_get_klient_data_valid(client):
    response = client.post("/api/sesja", data={"username": "mei.tanaka90@outlook.com", "password": "61722c144609ad958d44df764617a12c783544c9fc0f02d1e14715b7eca4a60a"})
    session_id = response.cookies.get("session_id")
    response = client.get("/api/klient", cookies={"session_id": session_id})
    assert response.status_code == 200
    assert "imie" in response.json()
    client.delete("/api/sesja", cookies={"session_id": session_id})

def test_get_klient_data_invalid(client):
    response = client.get("/api/klient", cookies={"session_id": "invalid"})
    assert response.status_code == 404
    assert "error" in response.json()

def test_get_logs_valid(client):
    response = client.get("/api/admin/logi")
    assert response.status_code == 200

def test_get_history(client):
    response = client.get("/api/admin/historia")
    assert response.status_code == 200

def test_health_check(client):
    response = client.get("/api/health")
    assert response.json() == {"status": "ok"}

def test_delete_log_entry_invalid(client):
    response = client.delete("/api/admin/110000/10000000")
    assert response.status_code == 500
    assert response.json() == {"deleted": False}

def test_modify_log_entry_invalid(client):
    response = client.post("/api/admin/110000/10000000")
    assert response.status_code == 500
    assert response.json() == {"modified": False}

"""def test_valid_admin_login(client):
    response = client.post("/api/sesja", data={"username": "arjun.martinez73@yahoo.com", "password": "47b589cd889e520f2aa3ef9f1f2e223d0324ba6a9040b2dc9ff7527e4bf6f5dd"})
    assert response.status_code == 303
    assert response.url == "http://localhost:8080/admin.html"
    session_id = response.cookies.get("session_id")
    client.delete("/api/sesja", cookies={"session_id": session_id})

def test_valid_user_login(client):
    response = client.post("/api/sesja", data={"username": "mei.tanaka90@outlook.com", "password": "61722c144609ad958d44df764617a12c783544c9fc0f02d1e14715b7eca4a60a"})
    assert response.status_code == 303
    assert response.url == "http://localhost:8080/klient.html"
    session_id = response.cookies.get("session_id")
    client.delete("/api/sesja", cookies={"session_id": session_id})

def test_invalid_login(client):
    response = client.post("/api/sesja", data={"username": "jan", "password": "kowalski"})
    assert response.status_code == 303
    assert response.url == "http://localhost:8080?error=1"""