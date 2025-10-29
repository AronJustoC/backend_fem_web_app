from typing import Optional
from pydantic import BaseModel, Field


# Modelo para el nodo
class Node(BaseModel):
    id: int = Field(..., description="Identificador unico del nodo")
    coords: tuple[float, float,
                  float] = Field(..., description="Coordenadas (x,y,z) del nodo")


# Modelo para le material
class Material(BaseModel):
    id: int = Field(..., description="Identificador unico del material")
    E: float = Field(..., description="Modulo de Young(elasticidad)")
    nu: float = Field(..., description="Coeficiente de Poisson")
    rho: float = Field(..., description="Densidad del material")
    G: Optional[float] = Field(None, description="Modulo de cortante")

    # Otras propiedades...


# Modelo para la seccion
class Section(BaseModel):
    id: int = Field(..., description="Identificador unico de seccion")
    area: float = Field(..., description="Area de ka seccion transversal")
    Iz: float = Field(...,
                      description="Momento de inercia alrededor de eje local z")
    Iy: float = Field(...,
                      description="Momento de inercia alrededor de eje local y")
    J: float = Field(...,
                     description="Constante torsional")


# Modelo para Elemento
class Element(BaseModel):
    id: int = Field(..., description="Identificador unico de elemento")
    node_ids: tuple[int, int] = Field(...,
                                      description="Ids de los nodos que conecta")
    material_id: int = Field(...,
                             description="ID del material asignada al elemento")
    section_id: int = Field(...,
                            description="ID de la seccion asignada al elemento")


# Modelo para cargas en nodos
class NodalLoad(BaseModel):
    node_id: int = Field(...,
                         description="ID del nodo donde se aplica la carga")
    fx: float = 0.0
    fy: float = 0.0
    fz: float = 0.0
    mx: float = 0.0
    my: float = 0.0
    mz: float = 0.0


# Modelo principal para ingresar la estructura
class StructureInput(BaseModel):
    nodes: list[Node] = Field(...,
                              description="lista de nodos de la estructura")
    materials: list[Material] = Field(...,
                                      description="lista de materiales definidos")
    sections: list[Section] = Field(...,
                                    description="lista de secciones definidas")
    elements: list[Element] = Field(...,
                                    description="lista de elementos de la estructura")
    loads: list[NodalLoad] = Field(
        default_factory=list, description="lista de cargas aplicadas")
    restraints: dict[int, list[str]] = Field(
        default_factory=dict, description="Restricciones del GDL por nodo ({0:[\"ux\", \"uy\", \"uz\"})")


# Modelos para resultados

class StaticResults(BaseModel):
    displacements: dict[int, list[float]] = Field(
        ..., description="Desplazamientos por nodo(ID: [ux,uy,uz,rx,ry,rz])")
    element_forces: dict[int, list[float]
                         ] = Field(..., description="Fuerzas internas")


class ModalResults(BaseModel):
    frequencies: list[float] = Field(...,
                                     description="Frecuencias naturales de vibracion")
    mode_shapes: dict[int, list[list[float]]] = Field(
        ..., description="Modos de vibracion por nodo (ID: [[ux1,uy2,...],[ux2,uy2,...])")


class HarmonicResults(BaseModel):
    frecuencies_sweep: list[float] = Field(...,
                                           description="Rango de frecuencias analizadas")
    response_amplitudes: dict[int, list[float]] = Field(
        ..., description="Amplitudes de respuesta por nodo para cada frecuencia")
