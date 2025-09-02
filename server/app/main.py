from fastapi import FastAPI
from . import auth, queries, commands

app = FastAPI()

# חיבור ה־routers
app.include_router(auth.router)
app.include_router(queries.router)
app.include_router(commands.router)

@app.get("/health")
def health():
    return {"status": "ok"}
