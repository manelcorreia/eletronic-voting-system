from datetime import timedelta

from sqlalchemy.orm import Session

from src.core.exceptions import UrnaFechada
from src.core.config import ACCESS_TOKEN_MINUTES, REFRESH_TOKEN_DAYS
from src.core.exceptions import PessoaJaRegistada, CredenciaisInvalidas, TokenInvalidoError, \
    UrnaNaoEncontrada, DemasiadasTentativas
from src.core.permissoes import verificar_se_faz_parte_da_urna
from src.core.rate_limit import LimitadorTentativas
from src.core.security import hash_password, verify_password, ler_token, criar_token
from src.repositories.pessoa_repository import PessoaRepository
from src.repositories.urna_repository import UrnaRepository
from src.schemas import UrnaResponse
from src.schemas.auth_schema import TokenResponse
from src.schemas.pessoa_schema import PessoaResponse, PessoaCreateComCargo


class AuthService:
    def __init__(self, session: Session, repository: PessoaRepository, urna_repository: UrnaRepository, limitador: LimitadorTentativas):
        self.session = session
        self.repository = repository
        self.urna_repository = urna_repository
        self.limitador = limitador

    def criar_pessoa(self, pessoa: PessoaCreateComCargo) -> PessoaResponse:
        try:
            if self.repository.obter_por_cc(pessoa.cc):
                raise PessoaJaRegistada("Já existe uma pessoa registada com esse cc")
            pessoa_nova = self.repository.registar_pessoa(pessoa.nome, pessoa.cc, hash_password(pessoa.password), pessoa.urna_id, pessoa.cargo)
            self.session.commit()
            self.session.refresh(pessoa_nova)
            schema = PessoaResponse.model_validate(pessoa_nova)
            return schema
        except Exception:
            self.session.rollback()
            raise

    def iniciar_sessao(self, cc: str, password: str) -> TokenResponse:
        if self.limitador.bloqueado(cc):
            raise DemasiadasTentativas("Demasiadas tentativas, tente mais tarde")
        pessoa = self.repository.obter_por_cc(cc)
        if pessoa is None:
            raise CredenciaisInvalidas("Credenciais Inválidas")

        if verify_password(password, pessoa.password_hash):
            if pessoa.urna_id is None:
                raise UrnaNaoEncontrada("Utilizador sem urna associada")
            urna = self.urna_repository.obter_urna_por_id(pessoa.urna_id)
            if urna is None:
                raise UrnaNaoEncontrada("Não existe essa urna")
            if urna.fechada:
                raise UrnaFechada("Urna está fechada")
            schema = PessoaResponse.model_validate(pessoa)
            schema_urna = UrnaResponse.model_validate(urna)
            verificar_se_faz_parte_da_urna(schema, schema_urna)
            self.limitador.limpar(cc)
            return self._tokens(pessoa.id)
        self.limitador.registar_falha(cc)
        raise CredenciaisInvalidas("Credenciais Inválidas")

    def iniciar_sessao_admin(self, cc: str, password: str) -> TokenResponse:
        pessoa = self.repository.obter_por_cc(cc)
        if pessoa is None or not verify_password(password, pessoa.password_hash) or pessoa.cargo != "admin":
            raise CredenciaisInvalidas("Credenciais inválidas")
        return self._tokens(pessoa.id)

    def iniciar_sessao_responsavel(self, cc: str, password: str) -> TokenResponse:
        pessoa = self.repository.obter_por_cc(cc)
        if pessoa is None or not verify_password(password, pessoa.password_hash) or pessoa.cargo != "responsavel":
            raise CredenciaisInvalidas("Credenciais inválidas")
        return self._tokens(pessoa.id)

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