from fastapi import APIRouter, status
from src.api.dependencies import PessoaServiceDep, AdminDep
from src.schemas.pessoa_schema import PessoaResponse, PessoaUpdateComCargo

router = APIRouter(prefix="/pessoa", tags=["pessoa"])

@router.patch("/editar/pessoa", response_model=PessoaResponse, status_code=status.HTTP_200_OK)
def editar_pessoa(_: AdminDep, update: PessoaUpdateComCargo, pessoa_cc: str, service: PessoaServiceDep) -> PessoaResponse:
    return service.editar_pessoa(update, pessoa_cc)

@router.delete("/apagar/pessoa", status_code=status.HTTP_204_NO_CONTENT)
def apagar_pessoa(_: AdminDep, pessoa_cc: str, service: PessoaServiceDep):
    return service.apagar_pessoa(pessoa_cc)