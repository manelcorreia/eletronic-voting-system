class UrnaFechada(Exception):
    pass

class UrnasAbertas(Exception):
    pass

class UrnaNaoEncontrada(Exception):
    pass

class PermissaoError(Exception):
    pass

class OperacaoNaoPermitida(Exception):
    pass

class CandidatoNaoEncontrado(Exception):
    pass

class PessoaNaoEncontrada(Exception):
    pass

class JaVotou(Exception):
    pass

class CandidaturaNaoEncontrada(Exception):
    pass

class CandidaturaJaExiste(Exception):
    pass

class CandidatoJaExiste(Exception):
    pass

class PessoaJaRegistada(Exception):
    pass

class UrnaJaExiste(Exception):
    pass

class AutenticacaoError(Exception):
    pass

class TokenInvalidoError(AutenticacaoError):
    pass

class CredenciaisInvalidas(AutenticacaoError):
    pass

class DemasiadasTentativas(Exception):
    pass