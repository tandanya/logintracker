from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def root():
    return {"status": "ok"}


from fastapi import Depends
from .database import SessionLocal
from .models import LoginEvent

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/login_event")
def record_event(username: str, ip: str, success: bool, db=Depends(get_db)):
    event = LoginEvent(username=username, ip=ip, success=success)
    db.add(event)
    db.commit()
    return {"saved": True}


def analyze(event, db):
    # 3 failed attempts in 5 minutes
    recent_failures = db.query(LoginEvent).filter(
        LoginEvent.username == event.username,
        LoginEvent.success == False
    ).count()

    alerts = []
    if recent_failures >= 3:
        alerts.append("multiple failed logins")

    # new IP
    seen_ip = db.query(LoginEvent).filter(
        LoginEvent.username == event.username,
        LoginEvent.ip == event.ip
    ).first()
    if not seen_ip:
        alerts.append("new ip address")

    return alerts
