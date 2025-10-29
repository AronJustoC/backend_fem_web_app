from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from schemas.structure_schemas import StructureInput, StaticResults
from analysis_core.api_adapters import run_static_analysis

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


@app.post("/api/analysis/static", response_model=StaticResults, summary="Realiza el analisis estatico de la estructura")
async def perform_static_analysis(structure_input: StructureInput):
    try:
        result_dict = run_static_analysis(structure_input.model_dump())
        if "error" in result_dict:
            raise HTTPException(status_code=400, detail=result_dict["error"])
        return StaticResults(**result_dict)
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error inesperado en el analisis estatico: {str(e)}")
