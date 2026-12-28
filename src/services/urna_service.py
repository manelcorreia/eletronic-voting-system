from sqlalchemy.orm import Session

from src.core.permissoes import exigir_cargo_admin
from src.core.exceptions import UrnaNaoEncontrada, OperacaoNaoPermitida, UrnaJaExiste
from src.core.permissoes import exigir_responsavel_admin_e_da_urna
from src.repositories.candidato_repository import CandidatoRepository
from src.repositories.candidatura_repository import CandidaturaRepository
from src.repositories.pessoa_repository import PessoaRepository
from src.repositories.urna_repository import UrnaRepository
from src.schemas.pessoa_schema import PessoaResponse
from src.schemas.urna_schema import UrnaCreate, UrnaResponse, UrnaUpdate


class UrnaService:
    def __init__(self, session: Session, repository: UrnaRepository, candidatura_repository: CandidaturaRepository, candidatos_repository: CandidatoRepository, pessoas_repository: PessoaRepository):
        self.session = session
        self.repository = repository
        self.candidatura_repository = candidatura_repository
        self.candidatos_repository = candidatos_repository
        self.pessoas_repository = pessoas_repository

    def criar_urna(self, urna: UrnaCreate) -> UrnaResponse:
        try:
            if self.repository.obter_urna_por_localidade(urna.localidade):
                raise UrnaJaExiste("Já existe urna nessa localidade")
            model = self.repository.adicionar_urna(urna.localidade, urna.regiao, urna.fechada)
            self.session.flush()

            for candidato in self.candidatos_repository.listar_candidatos():
                self.candidatura_repository.adicionar_candidatura(urna_id=model.id, candidato_id=candidato.id)

            self.session.commit()
            self.session.refresh(model)
            schema = UrnaResponse.model_validate(model)
            return schema
        except Exception:
            self.session.rollback()
            raise

    def fechar_urna(self, pessoa: PessoaResponse, urna_id: int) -> UrnaResponse:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        urna = self.repository.obter_urna_por_id(urna_id)
        if urna is None:
            raise UrnaNaoEncontrada("Não existe urna com esse ID")

        try:
            self.repository.fechar_urna(urna_id)
            self.session.commit()
            self.session.refresh(urna)
            return UrnaResponse.model_validate(urna)
        except Exception:
            self.session.rollback()
            raise

    def abrir_urna(self, pessoa: PessoaResponse, urna_id: int) -> UrnaResponse:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        urna = self.repository.obter_urna_por_id(urna_id)
        if urna is None:
            raise UrnaNaoEncontrada("Não existe urna com esse ID")

        try:
            self.repository.abrir_urna(urna.id)
            self.session.commit()
            self.session.refresh(urna)
            return UrnaResponse.model_validate(urna)
        except Exception:
            self.session.rollback()
            raise

    def mostrar_todas_urnas(self, pagina: int, tamanho: int) -> list[UrnaResponse]:
        urnas_response = []
        skip = (pagina - 1) * tamanho
        urnas = self.repository.listar_urnas(skip, tamanho)
        for urna in urnas:
            schema = UrnaResponse.model_validate(urna)
            urnas_response.append(schema)
        return urnas_response

    def obter_urna_por_id(self, pessoa: PessoaResponse, urna_id: int) -> UrnaResponse:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        try:
            urna = self.repository.obter_urna_por_id(urna_id)
            if urna is None:
                raise UrnaNaoEncontrada("Urna não existe")
            return UrnaResponse.model_validate(urna)
        except Exception:
            raise

    def ver_abstencao(self, pessoa: PessoaResponse, urna_id: int) -> float:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        total = 0
        total_nao_votantes = 0
        urna = self.repository.obter_urna_por_id(urna_id)
        if not urna:
            raise UrnaNaoEncontrada("Não existe urna com esse ID")

        if len(urna.pessoas) == 0:
            return 0.0

        for p in urna.pessoas:
            total += 1
            if not self.pessoas_repository.ver_se_votou(p):
                total_nao_votantes += 1

        return round(((total_nao_votantes * 100) / total), 2)

    def ver_quantos_votaram(self, pessoa: PessoaResponse, urna_id: int) -> int:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        total = 0
        urna = self.repository.obter_urna_por_id(urna_id)
        if urna is None:
            raise UrnaNaoEncontrada("Urna não existe")

        for p in urna.pessoas:
            if p.votou:
                total += 1

        return total

    def ver_quantos_nao_votaram(self, pessoa: PessoaResponse, urna_id: int) -> int:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        total = 0
        urna = self.repository.obter_urna_por_id(urna_id)
        if urna is None:
            raise UrnaNaoEncontrada("Urna não existe")

        for p in urna.pessoas:
            if not p.votou:
                total += 1

        return total

    def editar_urna(self, update: UrnaUpdate, urna_id: int) -> UrnaResponse:
        try:
            if not self.repository.obter_urna_por_id(urna_id):
                raise UrnaNaoEncontrada("Não existe urna com esse ID")
            campos = update.model_dump(exclude_unset=True)
            urna = self.repository.update_urna(campos, urna_id)
            self.session.commit()
            self.session.refresh(urna)
            schema = UrnaResponse.model_validate(urna)
            return schema
        except Exception:
            self.session.rollback()
            raise

    def apagar_urna(self, urna_id: int):
        urna = self.repository.obter_urna_por_id(urna_id)
        if urna is None:
            raise UrnaNaoEncontrada("Não existe urna com esse id")

        if urna.pessoas or self.candidatura_repository.contar_votos_na_urna(urna_id) > 0:
            raise OperacaoNaoPermitida("Não se pode apagar uma urna com pessoas ou votos")

        try:
            self.repository.apagar_urna(urna_id)
            self.session.commit()
        except Exception:
            self.session.rollback()
            raise

    def votos_por_partido(self, pessoa: PessoaResponse, urna_id: int) -> dict:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        if not self.repository.obter_urna_por_id(urna_id):
            raise UrnaNaoEncontrada("Não existe urna com esse id")

        return self.repository.votos_por_partido(urna_id)

    def votos_partido_na_urna(self, pessoa: PessoaResponse, partido: str, urna_id: int) -> int:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        if not self.repository.obter_urna_por_id(urna_id):
            raise UrnaNaoEncontrada("Não existe urna com esse id")

        return self.repository.votos_partido_especifico_na_urna(partido, urna_id)

    def percentagem_partido_urna(self, pessoa: PessoaResponse, urna_id: int) -> dict:
        exigir_responsavel_admin_e_da_urna(pessoa, urna_id)
        if not self.repository.obter_urna_por_id(urna_id):
            raise UrnaNaoEncontrada("Não existe urna com esse id")

        dicionario_final: dict[str,float] = {}
        dicionario = self.repository.votos_por_partido(urna_id)
        total_votos = sum(dicionario.values())

        if total_votos == 0:
            for chave in dicionario.keys():
                dicionario_final[chave] = 0.0
            return dicionario_final

        for chave, valor in dicionario.items():
            dicionario_final[chave] = round((valor / total_votos) * 100, 2)

        return dicionario_final

    def votos_partidos_numa_regiao(self, pessoa: PessoaResponse, regiao: str, pagina: int, tamanho: int) -> list[dict]:
        exigir_cargo_admin(pessoa)
        skip = (pagina - 1) * tamanho
        linhas = self.repository.votos_partidos_por_regiao(regiao, skip, tamanho)
        return [{"partido": partido, "votos": votos} for partido, votos in linhas]

    def votos_partido_especifico_numa_regiao(self, pessoa: PessoaResponse, regiao: str, partido: str) -> int:
        exigir_cargo_admin(pessoa)
        return self.repository.votos_partido_especifico_por_regiao(regiao, partido)

    def votos_partidos_regioes(self, pessoa: PessoaResponse, pagina: int, tamanho: int) -> list[dict]:
        exigir_cargo_admin(pessoa)
        skip = (pagina - 1) * tamanho
        linhas = self.repository.votos_partidos_nas_regioes(skip, tamanho)
        return [{"regiao": r, "partido": p, "votos": v} for r, p, v in linhas]

    def percentagem_votos_partido_por_regiao_especifica(self, pessoa: PessoaResponse, regiao: str, pagina: int, tamanho: int) -> dict:
        exigir_cargo_admin(pessoa)
        linhas = self.repository.votos_partidos_por_regiao(regiao)

        totais: dict[str,int] = {}
        for partido, votos in linhas:
            totais[partido] = totais.get(partido, 0) + votos

        total_regiao = sum(totais.values())
        if total_regiao == 0:
            percentagens = {partido: 0.0 for partido in totais}
        else:
            percentagens = {partido: round(votos / total_regiao * 100, 2) for partido, votos in totais.items()}

        skip = (pagina - 1) * tamanho
        return dict(list(percentagens.items())[skip:skip + tamanho])