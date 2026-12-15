from typing import Annotated

from fastapi import APIRouter, Query
from starlette.status import HTTP_201_CREATED, HTTP_200_OK, HTTP_204_NO_CONTENT

from api.dependencies import CandidaturaServiceDep, AdminDep, AdminOuResponsavelDep, CurrentUser
from schemas.candidatura_schema import CandidaturaResponse, CandidaturaCreate

router = APIRouter(prefix="/candidaturas", tags=["candidaturas"])

@router.post("/nova_candidatura", response_model=CandidaturaResponse, status_code=HTTP_201_CREATED)
def adicionar_nova_candidatura(_: AdminDep, candidatura: CandidaturaCreate, service: CandidaturaServiceDep) -> CandidaturaResponse:
    return service.criar_candidatura(candidatura)

@router.post("/voto", status_code=HTTP_204_NO_CONTENT)
def votar(pessoa: CurrentUser, candidato_id: int, service: CandidaturaServiceDep):
    return service.votar(pessoa, candidato_id)

@router.get("/total_votos_em_urna", response_model=int, status_code=HTTP_200_OK)
def ver_total_votos_em_urna(_: AdminOuResponsavelDep, urna_id: int, service: CandidaturaServiceDep) -> int:
    return service.ver_votos_totais_urna(urna_id)

@router.get("/lista_candidaturas", response_model=list[CandidaturaResponse], status_code=HTTP_200_OK)
def ver_lista_candidaturas(
        _: AdminOuResponsavelDep,
        service: CandidaturaServiceDep,
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=20)] = 10,
) -> list[CandidaturaResponse]:
    return service.ver_todas_candidaturas(pagina, tamanho)

@router.get("/candidatura/urna_{urna_id}/candidato_{candidato_id}", response_model=CandidaturaResponse, status_code=HTTP_200_OK)
def ver_candidatura_urna_candidato(_: AdminOuResponsavelDep, urna_id: int, candidato_id: int, service: CandidaturaServiceDep) -> CandidaturaResponse:
    return service.obter_candidatura_por_urna_candidato(urna_id, candidato_id)

@router.delete("/apagar/candidatura", status_code=HTTP_204_NO_CONTENT)
def apagar_candidatura(_: AdminDep, urna_id: int, candidato_id: int, service: CandidaturaServiceDep):
    return service.apagar_candidatura(urna_id, candidato_id)

@router.get("/votos/partidos/geral", response_model=dict, status_code=HTTP_200_OK)
def ver_numero_votos_partidos_geral(_: AdminOuResponsavelDep, service: CandidaturaServiceDep) -> dict:
    return service.votos_por_partido_geral()

@router.get("/percentagem_votos/partidos/geral", response_model=dict, status_code=HTTP_200_OK)
def ver_percentagem_votos_partidos_geral(_: AdminOuResponsavelDep, service: CandidaturaServiceDep):
    return service.percentagem_votos_partido_geral()