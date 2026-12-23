from fastapi import FastAPI

app = FastAPI(title="Movie Booking API", version="0.1.0")

#get api server health
@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
