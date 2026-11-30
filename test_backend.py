import time
from app import app

USERNAME = f"tester{int(time.time())}"
PASSWORD = "strongpass123"
SAMPLE = "Your account is suspended. Click here to verify your password now."

client = app.test_client()
other = app.test_client()


def show(title, response):
    print(f"\n{title}: status {response.status_code}")
    print(response.get_json())


show("1. Register", client.post("/register", json={"username": USERNAME, "password": PASSWORD}))
show("2. Scan before login (should be refused)", client.post("/predict", json={"text": SAMPLE}))
show("3. Log in", client.post("/login", json={"username": USERNAME, "password": PASSWORD}))
show("4. Scan after login", client.post("/predict", json={"text": SAMPLE}))
show("5. History", client.get("/history"))
show("6. Stats", client.get("/stats"))
show("7. Log out", client.post("/logout"))
show("8. Scan after logout (should be refused)", client.post("/predict", json={"text": SAMPLE}))

other_name = USERNAME + "_b"
other.post("/register", json={"username": other_name, "password": PASSWORD})
other.post("/login", json={"username": other_name, "password": PASSWORD})
show("9. Second user's history (should be empty)", other.get("/history"))