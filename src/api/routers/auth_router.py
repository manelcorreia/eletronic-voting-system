from typing import Annotated
from fastapi import APIRouter, status, Depends
from fastapi.security import OAuth2PasswordRequestForm
from src.api.dependencies import AuthServiceDep, CurrentUser, AdminDep
from src.schemas.auth_schema import TokenResponse, RefreshRequest
from src.schemas.pessoa_schema import PessoaResponse, PessoaCreateComCargo

router = APIRouter(prefix="/auth", tags=["auth"])

OAuthFormDep = Annotated[OAuth2PasswordRequestForm, Depends()]

@router.post("/registo", response_model=PessoaResponse, status_code=status.HTTP_201_CREATED)
def adicionar_pessoa(_: AdminDep, pessoa: PessoaCreateComCargo, service: AuthServiceDep) -> PessoaResponse:
    return service.criar_pessoa(pessoa)

@router.post("/login", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def iniciar_sessao(form: OAuthFormDep, service: AuthServiceDep) -> TokenResponse:
    return service.iniciar_sessao(form.username, form.password)

@router.post("/login/admin", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def iniciar_sessao_admin(form: OAuthFormDep, service: AuthServiceDep) -> TokenResponse:
    return service.iniciar_sessao_admin(form.username, form.password)

@router.post("/refresh", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def refresh(dados: RefreshRequest, service: AuthServiceDep) -> TokenResponse:
    return service.refresh(dados.refresh_token)

@router.get("/me", response_model=PessoaResponse, status_code=status.HTTP_200_OK)
def eu(pessoa: CurrentUser) -> PessoaResponse:
    return pessoa

@router.post("/confirmacao_responsavel", response_model=TokenResponse, status_code=status.HTTP_200_OK)
def iniciar_sessao_responsavel(form: OAuthFormDep, service: AuthServiceDep) -> TokenResponse:
    return service.iniciar_sessao_responsavel(form.username, form.password)