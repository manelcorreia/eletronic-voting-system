from datetime import timedelta

from sqlalchemy.orm import Session

from core.config import ACCESS_TOKEN_MINUTES, REFRESH_TOKEN_DAYS
from core.exceptions import PessoaJaRegistada, PessoaNaoEncontrada, CredenciaisInvalidas, TokenInvalidoError
from core.permissoes import exigir_cargo_admin, verificar_se_faz_parte_da_urna
from core.security import hash_password, verify_password, ler_token, criar_token
from repositories.pessoa_repository import PessoaRepository
from schemas import UrnaResponse
from schemas.auth_schema import TokenResponse
from schemas.pessoa_schema import PessoaResponse, PessoaCreate


class AuthService:
    def __init__(self, session: Session, repository: PessoaRepository):
        self.session = session
        self.repository = repository

    def criar_pessoa(self, pessoa_logada: PessoaResponse, pessoa: PessoaCreate) -> PessoaResponse:
        exigir_cargo_admin(pessoa_logada)
        try:
            if self.repository.obter_por_cc(pessoa.cc):
                raise PessoaJaRegistada("Já existe uma pessoa registada com esse cc")
            pessoa_nova = self.repository.registar_pessoa(pessoa.nome, pessoa.cc, hash_password(pessoa.password), pessoa.urna_id, pessoa.votou)
            self.session.commit()
            self.session.refresh(pessoa_nova)
            schema = PessoaResponse.model_validate(pessoa_nova)
            return schema
        except Exception:
            self.session.rollback()
            raise

    def iniciar_sessao(self, cc: str, password: str, urna: UrnaResponse) -> PessoaResponse:
        pessoa = self.repository.obter_por_cc(cc)
        if pessoa is None:
            raise PessoaNaoEncontrada("cc não está registado")

        if verify_password(password, pessoa.password_hash):
            schema = PessoaResponse.model_validate(pessoa)
            verificar_se_faz_parte_da_urna(schema, urna)
            return schema
        raise CredenciaisInvalidas("Credenciais inválidas")

    def iniciar_sessao_admin(self, cc: str, password: str) -> PessoaResponse:
        pessoa = self.repository.obter_por_cc(cc)
        if pessoa is None:
            raise PessoaNaoEncontrada("Não existe uma pessoa registada com esse cc ou password")
        if pessoa is not None and verify_password(password, pessoa.password_hash):
            schema = PessoaResponse.model_validate(pessoa)
            exigir_cargo_admin(schema)
            return schema
        raise CredenciaisInvalidas("Credenciais inválidas")

    def refresh(self, refresh_token: str) -> TokenResponse:
        pessoa_id = ler_token(refresh_token, "refresh")
        if self.repository.obter_por_id(pessoa_id) is None:
            raise TokenInvalidoError("Token inválido")
        return self._tokens(pessoa_id)

    def utilizador_do_token(self, access_token: str) -> PessoaResponse:
        pessoa_id = ler_token(access_token, "access")
        pessoa = self.repository.obter_por_id(pessoa_id)
        if pessoa is None:
            raise TokenInvalidoError("Token inválido")
        return PessoaResponse.model_validate(pessoa)

    def _tokens(self, pessoa_id: int) -> TokenResponse:
        return TokenResponse(
            access_token=criar_token(pessoa_id, "access", timedelta(minutes=ACCESS_TOKEN_MINUTES)),
            refresh_token=criar_token(pessoa_id, "refresh", timedelta(days=REFRESH_TOKEN_DAYS))
        )