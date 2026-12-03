from fastapi import FastAPI

app = FastAPI(title="Professor IA")


@app.get("/health")
def health():
    return {"status": "ok"}
