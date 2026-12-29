from typing import Annotated
from fastapi import APIRouter, Query, status
from src.api.dependencies import UrnaServiceDep, AdminDep, AdminOuResponsavelDep
from src.schemas import UrnaResponse
from src.schemas.urna_schema import UrnaCreate, UrnaUpdate

router = APIRouter(prefix="/urnas", tags=["urnas"])

@router.post("", response_model=UrnaResponse, status_code=status.HTTP_201_CREATED)
def adicionar_nova_urna(_: AdminDep, urna: UrnaCreate, service: UrnaServiceDep) -> UrnaResponse:
    return service.criar_urna(urna)

@router.patch("/{urna_id}/fechar", response_model=UrnaResponse, status_code=status.HTTP_200_OK)
def fechar_urna(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> UrnaResponse:
    return service.fechar_urna(pessoa, urna_id)

@router.patch("/{urna_id}/abrir", response_model=UrnaResponse, status_code=status.HTTP_200_OK)
def abrir_urna(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> UrnaResponse:
    return service.abrir_urna(pessoa, urna_id)

@router.get("", response_model=list[UrnaResponse], status_code=status.HTTP_200_OK)
def lista_urnas(
        service: UrnaServiceDep,
        _: AdminDep,
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=20)] = 10,
) -> list[UrnaResponse]:
    return service.mostrar_todas_urnas(pagina, tamanho)

@router.get("/{urna_id}", response_model=UrnaResponse, status_code=status.HTTP_200_OK)
def obter_urna_por_id(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> UrnaResponse:
    return service.obter_urna_por_id(pessoa, urna_id)

@router.get("/{urna_id}/abstencao", response_model=float, status_code=status.HTTP_200_OK)
def ver_taxa_abstencao(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> float:
    return service.ver_abstencao(pessoa, urna_id)

@router.get("/{urna_id}/nao_votantes", response_model=int, status_code=status.HTTP_200_OK)
def ver_numero_nao_votantes(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> int:
    return service.ver_quantos_nao_votaram(pessoa, urna_id)

@router.get("/{urna_id}/votantes", response_model=int, status_code=status.HTTP_200_OK)
def ver_numero_votantes(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> int:
    return service.ver_quantos_votaram(pessoa, urna_id)

@router.patch("/{urna_id}", response_model=UrnaResponse, status_code=status.HTTP_200_OK)
def editar_urna(_: AdminDep, update: UrnaUpdate, urna_id: int, service: UrnaServiceDep) -> UrnaResponse:
    return service.editar_urna(update, urna_id)

@router.delete("/{urna_id}", status_code=status.HTTP_204_NO_CONTENT)
def apagar_urna(_: AdminDep, urna_id: int, service: UrnaServiceDep):
    return service.apagar_urna(urna_id)

@router.get("/{urna_id}/votos/partido", response_model=dict, status_code=status.HTTP_200_OK)
def ver_votos_partido(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> dict:
    return service.votos_por_partido(pessoa, urna_id)

@router.get("/{urna_id}/votos/{partido}", response_model=int, status_code=status.HTTP_200_OK)
def ver_votos_na_urna_partido_especifico(pessoa: AdminOuResponsavelDep, partido: str, urna_id: int, service: UrnaServiceDep) -> int:
    return service.votos_partido_na_urna(pessoa, partido, urna_id)

@router.get("/{urna_id}/percentagem_votos_partidos", response_model=dict, status_code=status.HTTP_200_OK)
def ver_percentagem_votos_partidos_na_urna(pessoa: AdminOuResponsavelDep, urna_id: int, service: UrnaServiceDep) -> dict:
    return service.percentagem_partido_urna(pessoa, urna_id)

@router.get("/votos/partidos/panorama_geral_regioes", response_model=list, status_code=status.HTTP_200_OK)
def ver_panorama_geral_votos_partidos(
        pessoa: AdminDep,
        service: UrnaServiceDep,
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=20)] = 10,
) -> list:
    return service.votos_partidos_regioes(pessoa, pagina, tamanho)

@router.get("/votos/percentagens/{regiao}", response_model=dict, status_code=status.HTTP_200_OK)
def ver_percentagens_partidos_em_regiao_especifica(
        pessoa: AdminDep,
        regiao: str,
        service: UrnaServiceDep,
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=20)] = 10,
) -> dict:
    return service.percentagem_votos_partido_por_regiao_especifica(pessoa, regiao, pagina, tamanho)

@router.get("/votos/partidos/{regiao}", response_model=list, status_code=status.HTTP_200_OK)
def ver_numero_votos_partidos_numa_regiao(
        pessoa: AdminDep,
        regiao: str,
        service: UrnaServiceDep,
        pagina: Annotated[int, Query(ge=1)] = 1,
        tamanho: Annotated[int, Query(ge=1, le=20)] = 10,
) -> list:
    return service.votos_partidos_numa_regiao(pessoa, regiao, pagina, tamanho)

@router.get("/votos/{partido}/{regiao}", response_model=int, status_code=status.HTTP_200_OK)
def ver_numero_votos_partido_especifico_numa_regiao(pessoa: AdminDep, partido: str, regiao: str, service: UrnaServiceDep) -> int:
    return service.votos_partido_especifico_numa_regiao(pessoa, regiao, partido)