from typing import Annotated
from fastapi import APIRouter, Query, status

from src.schemas.candidatura_schema import VotoCreate
from src.api.dependencies import CandidaturaServiceDep, AdminDep, AdminOuResponsavelDep, CurrentUser
from src.schemas.candidatura_schema import CandidaturaResponse, CandidaturaCreate

router = APIRouter(prefix="/candidaturas", tags=["candidaturas"])

@router.post("", response_model=CandidaturaResponse, status_code=status.HTTP_201_CREATED)
def adicionar_nova_candidatura(_: AdminDep, candidatura: CandidaturaCreate, service: CandidaturaServiceDep) -> CandidaturaResponse:
    return service.criar_candidatura(candidatura)

@router.post("/votos", status_code=status.HTTP_204_NO_CONTENT)
def votar(pessoa: CurrentUser, voto: VotoCreate, service: CandidaturaServiceDep):
    return service.votar(pessoa, voto.candidato_id)

@router.get("", response_model=list[CandidaturaResponse], status_code=status.HTTP_200_OK)
def ver_lista_candidaturas(
        _: AdminDep,
        service: CandidaturaServiceDep,
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=20)] = 10,
) -> list[CandidaturaResponse]:
    return service.ver_todas_candidaturas(pagina, tamanho)

@router.get("/urnas/{urna_id}/total-votos", response_model=int, status_code=status.HTTP_200_OK)
def ver_total_votos_em_urna(pessoa: AdminOuResponsavelDep, urna_id: int, service: CandidaturaServiceDep) -> int:
    return service.ver_votos_totais_urna(pessoa, urna_id)

@router.get("/urnas/{urna_id}/candidatos/{candidato_id}", response_model=CandidaturaResponse, status_code=status.HTTP_200_OK)
def ver_candidatura_urna_candidato(pessoa: AdminOuResponsavelDep, urna_id: int, candidato_id: int, service: CandidaturaServiceDep) -> CandidaturaResponse:
    return service.obter_candidatura_por_urna_candidato(pessoa, urna_id, candidato_id)

@router.delete("/urnas/{urna_id}/candidatos/{candidato_id}", status_code=status.HTTP_204_NO_CONTENT)
def apagar_candidatura(_: AdminDep, urna_id: int, candidato_id: int, service: CandidaturaServiceDep):
    return service.apagar_candidatura(urna_id, candidato_id)

@router.get("/votos/partidos/geral", response_model=dict[str, int], status_code=status.HTTP_200_OK)
def ver_numero_votos_partidos_geral(pessoa: AdminDep, service: CandidaturaServiceDep) -> dict:
    return service.votos_por_partido_geral(pessoa)

@router.get("/votos/partidos/geral/percentagens", response_model=dict[str, float], status_code=status.HTTP_200_OK)
def ver_percentagem_votos_partidos_geral(pessoa: AdminDep, service: CandidaturaServiceDep):
    return service.percentagem_votos_partido_geral(pessoa)