from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="API de analisis Estructural 3D",
              description="API para realizar analisis estaticos, modales y armonicos de estructuras",
              version="1.0.0")

origins = ["http://localhost",
           "http://localhost:8000", "http://localhost:4321"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health", summary="Verifica el estado del servidor")
async def health_check():
    return {"status": "ok", "message": "Servidor FastAPI funcionando"}
