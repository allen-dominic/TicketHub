from fastapi import FastAPI

#Create fast api application
app = FastAPI(title="Movie Booking API", version="0.1.0")

#get api server health
@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}

@app.get("/")
def main() -> dict[str, str]:
    return {"FastAPI": "running"}
