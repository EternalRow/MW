# MW -  Wykrywanie podejrzanych logowań, aplikacja wielokontenerowa

# Jak uruchomić

Najpierw należy skopiować plik .env.example do pliku .env i zmienić hasła dla bazy oraz grafany na różne, wybrane przez siebie hasła.

Uruchomienie podstawowe:
docker compose up -d

Uruchomienie razem z Prometheusem i Grafaną:
docker compose --profile monitoring up -d

Uruchomienie razem ze skalowaniem (3 kopie backendu):

docker compose --profile monitoring up -d --scale backend=3

# Uruchomienie przez Kubernetes
### Wersja: v1.36.1

Przed uruchomieniem należy włączyć w Docker Desktop opcję Enable Kubernetes i ustawić cluster provisioning method na Kubeadm. Pamiętać o skopiowaniu .env.example do .env tak jak w przypadku uruchomienia przez Dockera.

Przed uruchomieniem; z katalogu głównego:

kubectl create secret generic mw-projekt --from-env-file=.env

kubectl create configmap db-baza --from-file=baza.sql

Komenda do uruchomienia z katalogu głównego:

kubectl apply -f kubernetes/

Sprawdzenie statusu uruchomienia (CTRL+C by wyjść):

kubectl get pods -w

Następnie aby wyłączyć usługę:

kubectl delete -f kubernetes/

Po wyłączeniu można usunąć klaster w Docker Desktop.

# Struktura projektu

3 kontenery główne:
- frontend -> port publiczny 8080
- backend -> komunikacja z frontendem
- database -> komunikacja z backendem

Dodatkowo kontenery z profilu monitoring:
- prometheus -> port publiczny 9090
- grafana -> port publiczny 3000

W projekcie istnieje też sieć wewnętrzna o nazwie app-network.

# algorytm hashowania - sha-256

## Dokumentacja API; oczekiwane odpowiedzi

### Dodanie aktywnej sesji
POST /sesja  
wymagane: username: str, password: str  
polecenie w bash: curl -X POST -H "Content-Type: application/x-www-form-urlencoded"  -d "username=str&password=str" http://localhost:8080/api/sesja  
polecenie w powershell: -
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | url |
| --- | --- | --- |
| udane logowanie (admin)| 303 Redirection | http://localhost:8080/admin.html |
| udane logowanie (klient)| 303 Redirection | http://localhost:8080/klient.html |
| nieudane logowanie | 303 Redirection | http://localhost:8080?error=1 |

### Potwierdzenie aktywnej sesji
GET /sesja  
wymagane: session_id: str (cookie)  
polecenie w bash: curl -X GET -b "session_id=value" http://localhost:8080/api/sesja 
polecenie w powershell: curl.exe -X 'GET' 'http://localhost:8080/api/sesja' -H 'accept: */*' -H 'Cookie: session_id={str}'  
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | wartość |
| --- | --- | --- |
| nieprawidłowe dane | 404 Brak zasobu | false |
| prawidłowe dane | 200 OK | true (sesja znajduje się w bazie) |

### Usunięcie sesji z tabeli
DELETE /sesja  
wymagane: session_id: str (cookie)  
polecenie w bash: curl -X DELETE -b "session_id=value" http://localhost:8080/api/sesja
polecenie w powershell: curl.exe -X 'DELETE' 'http://localhost:8080/api/sesja' -H 'accept: */*' -H 'Cookie: session_id={str}'  
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | dodatkowe informacje |
| --- | --- | --- |
| nieprawidłowe dane | 404 Brak zasobu |false (session id = None albo brak sesji w bazie) |
| prawidłowe dane | 200 OK | true (sesja została usunięta) |

### Dane konkretnego klienta
GET /klient  
wymagane: session_id: str (cookie)  
polecenie w bash: curl -X GET -b "session_id=value" http://localhost:8080/api/klient  
polecenie w powershell: curl.exe -X 'GET' 'http://localhost:8080/api/klient' -H 'accept: */*' -H 'Cookie: session_id={str}'  
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | dodatkowe informacje |
| --- | --- | --- |
| nieprawidłowe dane | 404 Brak zasobu | {"error":"Brak danych"} brak klienta o daej sesji |
| inny błąd | 500 Błąd serwera | {"error": str} inne błędy niż brak danych |
| prawidłowe dane | 200 OK | {"imie": imie,"nazwisko": string,"balans": float} sesja znajduje się w bazie |

### Dane dot. wszystkich logowań
GET /admin
wymagane: session_id: str (cookie)  
polecenie w bash: curl -X GET -b "session_id=value" http://localhost:8080/api/admin
polecenie w powershell: curl.exe -X 'GET' 'http://localhost:8080/api/admin' -H 'accept: */*'  
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | dodatkowe informacje |
| --- | --- | --- |
| nieprawidłowe dane | 404 Brak zasobu | {"error":"Brak danych"} brak klienta o daej sesji |
| inny błąd | 500 Błąd serwera | {"error": str} inne błędy niż brak danych |
| prawidłowe dane | 200 OK | [{"id": int, "email_input": str, "pass_input": str, "log_in": bool, "log_time": str, "ip": str, "type": str}]|

### Healthcheck
GET /health  
wymagane: -  
polecenie w bash: curl -X GET http://localhost:8080/api/health   
polecenie w powershell: curl.exe -X 'GET' http://localhost:8080/api/health -H 'accept: */*'  
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | dodatkowe informacje |
| --- | --- | --- |
| system odpowiada |  | brak sesji w bazie |


### Usunięcie logowania z tabeli
DELETE /admin/{int}  
wymagane: -  
polecenie w bash: curl -X DELETE http://localhost:8080/api/admin/{int}  
polecenie w powershell: curl.exe -X 'DELETE' 'http://localhost:8080/api/admin/{int}' -H 'accept: */*'  
możliwe odpowiedzi:  
| interpretacja | Kod odpowiedzi | dodatkowe informacje |
| --- | --- | --- |
| nieprawidłowe dane | 500 Błąd serwera |{"deleted":false} Brak rekordu w bazie lub inny błąd |
| prawidłowe dane | 200 OK | {"deleted":true} logowanie zostało usunięte |




### Zmiana typu zagrożenia dla zapisanego logowania
DELETE /admin/{int}  
wymagane: -  
polecenie w bash: curl -X POST http://localhost:8080/api/admin/{int}  
polecenie w powershell: curl.exe -X 'POST' 'http://localhost:8080/api/admin/{int}' -H 'accept: */*'  
możliwe odpowiedzi:
| interpretacja | Kod odpowiedzi | dodatkowe informacje |
| --- | --- | --- |
| nieprawidłowe dane | 500 Błąd serwera |{"modified":false} Brak rekordu w bazie lub inny błąd |
| prawidłowe dane | 200 OK | {"modified":false} logowanie zostało zmodyfikowane |

## Uruchomienie testów

uruchomienie testów jest możliwe po pobraniu przez backend pytest i httpx2.
komenda;
docker compose exec backend pytest

## Test obciążeniowy

Należy uruchomić kilka kopii backendu. Wtedy wpisać poniższą komendę (Powershell) i obserwować wzrost licznika nieudanych logowań w Grafanie.

1..300 | % {curl.exe -X POST -d "username=123&password=123" http://localhost:8080/api/sesja}

---
## Legenda wartości type

W tabeli logi kolumna type oznacza:
- 0 - nie wykryto podejrzanego logowania
- 1 - 3 nieudane proby logowania na to samo konto w ciagu 10 minut
- 2 - 3 nieudane proby z jednego adresu IP w ciagu 10 minut
- 3 - min 3 roznych adresy ip probują zbruteforceować jedno konto w ciągu 10 minut
- 4 - próba wstrzykiwania SQL
- 5 - min 3 próby logowania z tym samym błędnym hasłem w ciągu 10 minut
- 6 - udane logowanie w ciągu 10 minut z dwóch różnych adresów IP
- 7 - logowanie manualnie oznaczone jako podejrzane przez administratora
---

09.10.2026 - google AI użyte do poznania przykładu implementacji narzędzia fastapi (jak uzyc RedirectResponse i polaczyc to z formularzem) i konstrukcji Dockerfile

Wyrażenie Regex wykrywające SQL Injection w całości zaczerpnięte ze strony regex101.com