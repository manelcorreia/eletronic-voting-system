from src.schemas.urna_schema import UrnaResponse, UrnaComDetalhe
from src.schemas.candidato_schema import CandidatoResponse, CandidatoDetalhe
from src.schemas.candidatura_schema import CandidaturaComUrna, CandidaturaComCandidato

UrnaComDetalhe.model_rebuild()
CandidatoDetalhe.model_rebuild()