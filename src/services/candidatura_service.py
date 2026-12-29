from src.core.permissoes import exigir_cargo_admin, exigir_responsavel_admin_e_da_urna
from src.core.exceptions import UrnaFechada, CandidaturaNaoEncontrada, JaVotou, PessoaNaoEncontrada, CandidaturaJaExiste
from src.repositories.candidatura_repository import CandidaturaRepository
from src.repositories.pessoa_repository import PessoaRepository
from src.schemas.candidatura_schema import CandidaturaCreate, CandidaturaResponse
from src.schemas.pessoa_schema import PessoaResponse


class CandidaturaService:
    def __init__(self, session, repository: CandidaturaRepository, pessoas_repository: PessoaRepository):
        self.session = session
        self.repository = repository
        self.pessoas_repository = pessoas_repository

    def criar_candidatura(self, candidatura: CandidaturaCreate) -> CandidaturaResponse:
        try:
            if self.repository.obter_candidatura_urna_candidato(candidatura.urna_id, candidatura.candidato_id):
                raise CandidaturaJaExiste("Já existe candidatura com esse candidato e urna")

            candidatura_nova = self.repository.adicionar_candidatura(candidatura.urna_id, candidatura.candidato_id)
            self.session.commit()
            self.session.refresh(candidatura_nova)
            schema = CandidaturaResponse.model_validate(candidatura_nova)
            return schema
        except Exception:
            self.session.rollback()
            raise

    def votar(self, pessoa: PessoaResponse, candidato_id: int):
        try:
            pessoa = self.pessoas_repository.obter_por_cc_para_votar(pessoa.cc)
            if pessoa is None:
                raise PessoaNaoEncontrada("Não existe pessoa com esse cc")

            if pessoa.votou:
                raise JaVotou("Pessoa já votou")

            candidatura = self.repository.obter_candidatura_urna_candidato(pessoa.urna_id, candidato_id)
            if candidatura is None:
                raise CandidaturaNaoEncontrada("Esse candidato nao esta associado a esta urna")

            if candidatura.urna.fechada:
                raise UrnaFechada("Urna já esta fechada")

            self.repository.voto(pessoa, candidatura)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def ver_votos_totais_urna(self, pessoa: PessoaResponse, urna_id: int) -> int:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        return self.repository.contar_votos_na_urna(urna_id)

    def ver_todas_candidaturas(self, pagina: int, tamanho: int) -> list[CandidaturaResponse]:
        skip = (pagina - 1) * tamanho
        candidaturas = self.repository.obter_candidaturas(skip, tamanho)
        schemas = []
        for candidatura in candidaturas:
            schemas.append(CandidaturaResponse.model_validate(candidatura))
        return schemas

    def obter_candidatura_por_urna_candidato(self, pessoa: PessoaResponse, urna_id: int, candidato_id: int) -> CandidaturaResponse:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        candidatura = self.repository.obter_candidatura_urna_candidato(urna_id, candidato_id)
        if candidatura is None:
            raise CandidaturaNaoEncontrada("Não existe esse candidato associado a esta urna")
        schema = CandidaturaResponse.model_validate(candidatura)
        return schema

    def apagar_candidatura(self, urna_id: int, candidato_id: int):
        try:
            candidatura = self.repository.obter_candidatura_urna_candidato(urna_id, candidato_id)
            if candidatura is None:
                raise CandidaturaNaoEncontrada("Não existe candidatura com esse id")
            self.repository.apagar_candidatura(candidatura)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def votos_por_partido_geral(self, pessoa: PessoaResponse) -> dict[str, int]:
        exigir_cargo_admin(pessoa)
        return self.repository.votos_por_partido()

    def percentagem_votos_partido_geral(self, pessoa: PessoaResponse) -> dict[str, float]:
        exigir_cargo_admin(pessoa)
        dicionario_final: dict[str, float] = {}
        dicionario = self.repository.votos_por_partido()
        total_votos = sum(dicionario.values())

        if total_votos == 0:
            return {chave: 0.0 for chave in dicionario}

        for chave, valor in dicionario.items():
            dicionario_final[chave] = round((valor / total_votos) * 100, 2)

        return dicionario_final