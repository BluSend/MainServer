from fastapi import FastAPI
from routers import admin, mail, heartbeat


app = FastAPI()

app.include_router(admin.adminRouter, prefix="/admin")
app.include_router(mail.mailRouter, prefix="/mail")
app.include_router(heartbeat.hbRouter, prefix="/heartbeat")
