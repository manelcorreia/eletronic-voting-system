from typing import Generator, Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from src.core.engine import SessionLocal
from src.core.exceptions import PermissaoError
from src.core.rate_limit import LimitadorTentativas
from src.repositories.candidato_repository import CandidatoRepository
from src.repositories.candidatura_repository import CandidaturaRepository
from src.repositories.pessoa_repository import PessoaRepository
from src.repositories.urna_repository import UrnaRepository
from src.schemas.pessoa_schema import PessoaResponse
from src.services.auth_service import AuthService
from src.services.candidato_service import CandidatoService
from src.services.candidatura_service import CandidaturaService
from src.services.pessoa_service import PessoaService
from src.services.urna_service import UrnaService

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login/admin")
limitador = LimitadorTentativas(5, 15 * 60)

def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

DbSession = Annotated[Session, Depends(get_db)]
TokenDep = Annotated[str, Depends(oauth2_scheme)]

def get_candidato_service(db: DbSession) -> CandidatoService:
    repo = CandidatoRepository(db)
    repo_urna = UrnaRepository(db)
    repo_candidatura = CandidaturaRepository(db)
    return CandidatoService(db, repo, repo_urna, repo_candidatura)

CandidatoServiceDep = Annotated[CandidatoService, Depends(get_candidato_service)]

def get_candidatura_service(db: DbSession) -> CandidaturaService:
    repo = CandidaturaRepository(db)
    repo_pessoas = PessoaRepository(db)
    return CandidaturaService(db, repo, repo_pessoas)

CandidaturaServiceDep = Annotated[CandidaturaService, Depends(get_candidatura_service)]

def get_pessoa_service(db: DbSession) -> PessoaService:
    repo = PessoaRepository(db)
    return PessoaService(db, repo)

PessoaServiceDep = Annotated[PessoaService, Depends(get_pessoa_service)]

def get_urna_service(db: DbSession) -> UrnaService:
    repo = UrnaRepository(db)
    repo_candidatura = CandidaturaRepository(db)
    repo_candidato = CandidatoRepository(db)
    repo_pessoa = PessoaRepository(db)
    return UrnaService(db, repo, repo_candidatura, repo_candidato, repo_pessoa)

UrnaServiceDep = Annotated[UrnaService, Depends(get_urna_service)]

def get_auth_service(db: DbSession) -> AuthService:
    repo = PessoaRepository(db)
    urna_repo = UrnaRepository(db)
    return AuthService(db, repo, urna_repo, limitador)

AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]

def get_current_user(token: TokenDep, service: AuthServiceDep) -> PessoaResponse:
    return service.utilizador_do_token(token)

CurrentUser = Annotated[PessoaResponse, Depends(get_current_user)]

def require_role(*cargos: str):
    def verificar(pessoa: CurrentUser) -> PessoaResponse:
        if pessoa.cargo not in cargos:
            raise PermissaoError("Não tem permissão para fazer esta ação")
        return pessoa
    return verificar

AdminDep = Annotated[PessoaResponse, Depends(require_role("admin"))]
ResponsavelDep = Annotated[PessoaResponse, Depends(require_role("responsavel"))]
AdminOuResponsavelDep = Annotated[PessoaResponse, Depends(require_role("admin", "responsavel"))]