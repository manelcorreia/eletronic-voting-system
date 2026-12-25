from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.pessoa_model import Pessoa

class PessoaRepository:
    def __init__(self, session: Session):
        self.session = session

    def registar_pessoa(self, nome: str, cc: str, password_hash: str, urna_id: int | None, cargo: str | None = "pessoa") -> Pessoa:
        if cargo is None:
            cargo = "pessoa"
        model = Pessoa(nome=nome, cc=cc, password_hash=password_hash, urna_id=urna_id, cargo=cargo)
        self.session.add(model)
        return model

    def obter_por_cc(self, cc: str) -> Pessoa | None:
        comando = select(Pessoa).where(Pessoa.cc == cc)
        return self.session.scalars(comando).one_or_none()

    def obter_por_cc_para_votar(self, cc: str) -> Pessoa | None:
        comando = select(Pessoa).where(Pessoa.cc == cc).with_for_update()
        return self.session.scalars(comando).one_or_none()

    def ver_se_votou(self, pessoa: Pessoa) -> bool:
        return pessoa.votou

    def editar_pessoa(self, campos: dict, pessoa_cc: str) -> Pessoa:
        pessoa = self.obter_por_cc(pessoa_cc)

        for chave, valor in campos.items():
            setattr(pessoa, chave, valor)

        return pessoa

    def apagar_pessoa(self, pessoa_cc: str):
        pessoa = self.obter_por_cc(pessoa_cc)
        self.session.delete(pessoa)

    def obter_por_id(self, pessoa_id: int) -> Pessoa | None:
        return self.session.get(Pessoa, pessoa_id)