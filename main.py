from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from schemas.structure_schemas import StructureInput, StaticResults, ModalResults, HarmonicAnalysisRequest, HarmonicResults
from analysis_core.api_adapters import run_static_analysis, run_modal_analysis, run_harmonic_analysis
from pydantic import BaseModel

app = FastAPI(title="API de analisis Estructural 3D",
              description="API para realizar analisis estaticos, modales y armonicos de estructuras",
              version="1.0.0")

# ... (rest of middleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4321", "http://localhost:3000", "http://127.0.0.1:4321", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/analysis/static", response_model=StaticResults, summary="Realiza el analisis estatico de la estructura")
async def perform_static_analysis(structure_input: StructureInput):
    try:
        result_dict = run_static_analysis(structure_input.model_dump())
        if "error" in result_dict:
            raise HTTPException(status_code=400, detail=result_dict["error"])
        return StaticResults(**result_dict)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error inesperado en el analisis estatico: {str(e)}")


class ModalAnalysisRequest(BaseModel):
    structure: StructureInput
    num_modes: int


@app.post("/api/analysis/modal", response_model=ModalResults, summary="Realiza el analisis modal de la estructura")
async def perform_modal_analysis(request: ModalAnalysisRequest):
    try:
        result_dict = run_modal_analysis(request.structure.model_dump(), request.num_modes)
        if "error" in result_dict:
            raise HTTPException(status_code=400, detail=result_dict["error"])
        return ModalResults(**result_dict)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error inesperado en el analisis modal: {str(e)}")


@app.post("/api/analysis/harmonic", response_model=HarmonicResults, summary="Realiza el analisis de respuesta armonica")
async def perform_harmonic_analysis(request: HarmonicAnalysisRequest):
    try:
        result_dict = run_harmonic_analysis(request.model_dump())
        if "error" in result_dict:
            raise HTTPException(status_code=400, detail=result_dict["error"])
        return HarmonicResults(**result_dict)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, detail=f"Error inesperado en el analisis armonico: {str(e)}")
