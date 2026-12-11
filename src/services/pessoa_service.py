from core.exceptions import PessoaNaoEncontrada
from core.security import hash_password, verify_password
from repositories.pessoa_repository import PessoaRepository
from schemas.pessoa_schema import PessoaResponse, PessoaUpdate
from core.permissoes import exigir_cargo_admin, exigir_cargo_responsavel


class PessoaService:
    def __init__(self, session, repository: PessoaRepository):
        self.session = session
        self.repository = repository

    def confirmar_responsavel(self, cc: str, password: str) -> bool:
        pessoa = self.repository.obter_por_cc(cc)
        if pessoa is not None and verify_password(password, pessoa.password_hash):
            schema = PessoaResponse.model_validate(pessoa)
            exigir_cargo_responsavel(schema)
            return True
        return False

    def editar_pessoa(self, pessoa_logada: PessoaResponse, update: PessoaUpdate, pessoa_cc: str) -> PessoaResponse:
        exigir_cargo_admin(pessoa_logada)
        try:
            if not self.repository.obter_por_cc(pessoa_cc):
                raise PessoaNaoEncontrada("Não existe nenhuma pessoa com esse cc")
            campos = update.model_dump(exclude_unset=True)
            if "password" in campos:
                campos["password_hash"] = hash_password(campos.pop("password"))
            pessoa = self.repository.editar_pessoa(campos, pessoa_cc)
            self.session.commit()
            self.session.refresh(pessoa)
            return PessoaResponse.model_validate(pessoa)
        except Exception:
            self.session.rollback()
            raise

    def apagar_pessoa(self, pessoa_logada: PessoaResponse, pessoa_cc: str):
        exigir_cargo_admin(pessoa_logada)
        try:
            if not self.repository.obter_por_cc(pessoa_cc):
                raise PessoaNaoEncontrada("Não existe nenhuma pessoa com esse cc")
            self.repository.apagar_pessoa(pessoa_cc)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise