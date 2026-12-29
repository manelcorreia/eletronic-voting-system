import uvicorn
from fastapi import FastAPI, Request
from starlette.responses import JSONResponse

from src.core.exceptions import UrnaFechada, UrnaNaoEncontrada, PermissaoError, UrnasAbertas, OperacaoNaoPermitida, \
    CandidatoNaoEncontrado, PessoaNaoEncontrada, CandidaturaNaoEncontrada, CandidaturaJaExiste, JaVotou, \
    CandidatoJaExiste, PessoaJaRegistada, UrnaJaExiste, AutenticacaoError, DemasiadasTentativas
from src.api.routers.urna_router import router as urna_router
from src.api.routers.candidatura_router import router as candidatura_router
from src.api.routers.candidato_router import router as candidato_router
from src.api.routers.pessoa_router import router as pessoa_router
from src.api.routers.auth_router import router as auth_router

app = FastAPI(
    title="API Gestão de um sistema de votos eletrónico"
)

app.include_router(urna_router)
app.include_router(candidatura_router)
app.include_router(candidato_router)
app.include_router(pessoa_router)
app.include_router(auth_router)

@app.exception_handler(UrnaFechada)
async def urna_esta_fechada(request: Request, exc: UrnaFechada):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(UrnaNaoEncontrada)
async def urna_nao_encontrada(request: Request, exc: UrnaNaoEncontrada):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(PermissaoError)
async def erro_de_permissao(request: Request, exc: PermissaoError):
    return JSONResponse(status_code=403, content={"detail": str(exc)})

@app.exception_handler(UrnasAbertas)
async def urnas_ainda_abertas(request: Request, exc: UrnasAbertas):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(OperacaoNaoPermitida)
async def operacao_nao_permitida(request: Request, exc: OperacaoNaoPermitida):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(CandidatoNaoEncontrado)
async def candidato_nao_encontrado(request: Request, exc: CandidatoNaoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(PessoaNaoEncontrada)
async def pessoa_nao_encontrada(request: Request, exc: PessoaNaoEncontrada):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(CandidaturaNaoEncontrada)
async def candidatura_nao_encontrada(request: Request, exc: CandidaturaNaoEncontrada):
    return JSONResponse(status_code=404, content={"detail": str(exc)})

@app.exception_handler(CandidaturaJaExiste)
async def candidatura_ja_existe(request: Request, exc: CandidaturaJaExiste):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(JaVotou)
async def ja_votou(request: Request, exc: JaVotou):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(CandidatoJaExiste)
async def candidato_ja_existe(request: Request, exc: CandidatoJaExiste):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(PessoaJaRegistada)
async def pessoa_ja_registada(request: Request, exc: PessoaJaRegistada):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(UrnaJaExiste)
async def urna_ja_existe(request: Request, exc: UrnaJaExiste):
    return JSONResponse(status_code=409, content={"detail": str(exc)})

@app.exception_handler(AutenticacaoError)
async def erro_autenticacao(request: Request, exc: AutenticacaoError):
    return JSONResponse(status_code=401, content={"detail": str(exc)})

@app.exception_handler(DemasiadasTentativas)
async def rate_limiting(request: Request, exc: DemasiadasTentativas):
    return JSONResponse(status_code=429, content={"detail": str(exc)})

@app.get("/")
def root():
    return {"mensagem":"Sistema de votação eletrónica"}

if __name__ == "__main__":
    uvicorn.run("src.api.main:app", host="127.0.0.1", port=8000, reload=True, reload_dirs=["src"])