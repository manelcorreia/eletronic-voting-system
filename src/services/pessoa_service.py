from src.core.exceptions import PessoaNaoEncontrada
from src.core.security import hash_password
from src.repositories.pessoa_repository import PessoaRepository
from src.schemas.pessoa_schema import PessoaResponse, PessoaUpdate


class PessoaService:
    def __init__(self, session, repository: PessoaRepository):
        self.session = session
        self.repository = repository

    def editar_pessoa(self, update: PessoaUpdate, pessoa_cc: str) -> PessoaResponse:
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

    def apagar_pessoa(self, pessoa_cc: str):
        try:
            if not self.repository.obter_por_cc(pessoa_cc):
                raise PessoaNaoEncontrada("Não existe nenhuma pessoa com esse cc")
            self.repository.apagar_pessoa(pessoa_cc)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise