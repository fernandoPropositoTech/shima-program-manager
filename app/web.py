"""Interface do repositório demonstrativo."""
import os
from contextlib import asynccontextmanager
from hashlib import file_digest
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Lock
from urllib.parse import urlencode, urlsplit

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.trustedhost import TrustedHostMiddleware

from app import adjustment_importer, config, demo_fixtures, program_approver, program_registrar
from app.program_finder import list_programs
from app.request_policy import LOG, RequestPolicy
from app.return_identifier import identify_return, _validate_filename

HERE = Path(__file__).resolve().parent
MAX_UPLOAD = 16 * 1024 * 1024
STATUS = {
    "sem_ajuste": "Sem ajuste",
    "aguardando_aprovacao": "Aguardando aprovação",
    "aprovado": "Aprovado",
    "novo_ajuste_aguardando_aprovacao": "Novo ajuste aguardando aprovação",
}
FILES = {"original": "Original (.000)", "ajuste": "Ajustado (.112)", "aprovado": "Aprovado (.112)"}
IMPORT_MESSAGES = {
    "importado": ("Ajuste importado.", 201),
    "atualizado": ("Ajuste substituído. Consulte o estado da aprovação.", 200),
    "sem_alteracao": ("O ajuste enviado é igual ao ajuste atual.", 200),
    "substituicao_requerida": ("Já existe um ajuste diferente. Confirme a substituição e envie novamente.", 409),
    "ambiguo": ("Código encontrado em vários clientes ou anos. A importação foi cancelada.", 409),
    "nao_identificado": ("Nenhum original corresponde ao nome do ajuste.", 404),
    "arquivo_nao_encontrado": ("Arquivo de ajuste indisponível.", 404),
}
templates = Jinja2Templates(directory=HERE / "templates")


def render(request, template, status_code=200, **context):
    context["response_status"] = status_code
    return templates.TemplateResponse(request, template, context, status_code=status_code)


def safe_path(path):
    if path.is_symlink() or path.resolve() != path:
        raise ValueError("Links e redirecionamentos de arquivos são inválidos.")
    return path


def original_path(root, ano, cliente, codigo):
    return safe_path(root / ano / cliente / codigo / "00_ZERO_ZERO" / f"{codigo}.000")


def program_data(root, ano, cliente, codigo):
    approval = program_approver.get_approval_status(ano, cliente, codigo, repository=root)
    original = original_path(root, ano, cliente, codigo)
    if not original.is_file():
        raise HTTPException(404, "Programa não encontrado.")
    query = urlencode(dict(ano=ano, cliente=cliente, codigo=codigo))
    return {
        "ano": ano, "cliente": cliente, "codigo": codigo, "query": query,
        "status": approval["status"], "label": STATUS[approval["status"]],
        "files": {
            "original": original,
            "ajuste": Path(approval["arquivo_ajustado"]),
            "aprovado": Path(approval["arquivo_aprovado"]),
        },
    }


def fingerprint(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def save_upload(upload, folder, filename, *, cloud=False):
    path = folder / filename
    content = upload.file.read(MAX_UPLOAD + 1)
    if not content:
        raise ValueError("O arquivo está vazio.")
    if len(content) > MAX_UPLOAD:
        raise HTTPException(413, "O arquivo excede o limite de 16 MiB.")
    if cloud:
        content = content.replace(b"\r\n", b"\n")
        if not demo_fixtures.is_fixture(filename, content):
            raise HTTPException(400, "Use um arquivo fictício criado pelo gerador do projeto.")
    path.write_bytes(content)
    return path


def error_page(request, status, message):
    return render(request, "error.html", status, message=message)


def create_app(data_dir=config.DEMO_PATH, *, cloud_origin=None, password=None):
    repository = data_dir.absolute() / "repository"
    hosts = ["127.0.0.1", "localhost", "testserver"]
    credentials = None
    if cloud_origin is not None:
        url = urlsplit(cloud_origin)
        if (url.scheme != "https" or not url.hostname or "*" in url.netloc or url.username is not None
                or cloud_origin != f"https://{url.netloc}" or not password or len(password) < 24):
            raise RuntimeError("Configure a URL HTTPS do Render e uma senha de pelo menos 24 caracteres.")
        hosts = [url.hostname]
        credentials = f"demo:{password}".encode("utf-8")

    @asynccontextmanager
    async def lifespan(app):
        nonlocal repository
        if not credentials:
            yield
            return
        from scripts.generate_demo_data import generate

        with TemporaryDirectory(prefix="shima-demo-") as folder:
            data = Path(folder).resolve() / "demo"
            generate(data)
            repository = data / "repository"
            LOG.info("Repositório fictício temporário inicializado.")
            yield

    writes = Lock()
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.cloud_demo = bool(credentials)
    app.add_middleware(RequestPolicy, origin=cloud_origin, credentials=credentials,
                       body_limit=8192 if credentials else MAX_UPLOAD + 65536, error_page=error_page)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=hosts)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.exception_handler(HTTPException)
    async def http_error(request, error):
        return render(request, "error.html", error.status_code, message=error.detail)

    @app.exception_handler(RequestValidationError)
    async def invalid_form(request, error):
        return render(request, "error.html", 422, message="Preencha todos os campos obrigatórios.")

    @app.exception_handler(ValueError)
    async def invalid_value(request, error):
        return render(request, "error.html", 400, message="Confira o ano, os nomes e o arquivo informado.")

    @app.exception_handler(OSError)
    async def storage_error(request, error):
        LOG.error("Falha de armazenamento (%s)", type(error).__name__)
        return render(request, "error.html", 500, message="Não foi possível acessar os arquivos da demonstração.")

    @app.get("/health")
    def health():
        if cloud_origin and not repository.is_dir():
            LOG.error("Repositório fictício indisponível.")
            return JSONResponse({"status": "unavailable"}, status_code=503)
        return {"status": "ok"}

    def registration_page(request, status=200, message=None):
        return render(request, "registration.html", status, message=message,
                      demo_clients=demo_fixtures.CLIENTS if credentials else ())

    @app.get("/")
    def dashboard(request: Request, cliente: str = "", codigo: str = ""):
        programs = []
        for item in list_programs(repository=safe_path(repository)):
            try:
                program = program_data(repository, str(item["ano"]), item["cliente"], item["programa"])
            except (ValueError, HTTPException):
                continue
            programs.append(program)
        matches = [
            p for p in programs if cliente.strip().casefold() in p["cliente"].casefold()
            and codigo.strip().casefold() in p["codigo"].casefold()
        ]
        return render(request, "dashboard.html", programs=matches, cliente=cliente, codigo=codigo,
                      total=len(programs), adjusted=sum(p["status"] != "sem_ajuste" for p in programs),
                      approved=sum(p["status"] == "aprovado" for p in programs))

    @app.get("/cadastro")
    def registration(request: Request):
        return registration_page(request)

    @app.post("/cadastro")
    def register(request: Request, ano: str = Form(), cliente: str = Form(),
                 codigo: str = Form(), arquivo: UploadFile = File()):
        filename = f"{codigo}.000"
        _validate_filename(f"{codigo}.112")
        if arquivo.filename != filename:
            raise HTTPException(400, "O arquivo deve ter o nome exato do código seguido de .000.")
        if credentials and cliente not in demo_fixtures.CLIENTS:
            raise HTTPException(400, "Selecione um cliente fictício da demonstração.")
        root = safe_path(repository)
        root.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=root.parent) as temp:
            source = save_upload(arquivo, Path(temp), filename, cloud=bool(credentials))
            with writes:
                result = program_registrar.register_program(ano, cliente, codigo, source, repository=root)
        if result["status"] == "ja_existe":
            return registration_page(request, 409, "Já existe um original para esse programa.")
        query = urlencode(dict(ano=ano, cliente=cliente, codigo=codigo, cadastrado=1))
        return RedirectResponse(f"/programa?{query}", status_code=303)

    @app.post("/importacao")
    def import_file(request: Request, arquivo: UploadFile = File(), substituir: bool = Form(False)):
        filename = arquivo.filename or ""
        _validate_filename(filename)
        root = safe_path(repository)
        root.parent.mkdir(exist_ok=True)
        with TemporaryDirectory(dir=root.parent) as temp:
            usb = Path(temp)
            save_upload(arquivo, usb, filename, cloud=bool(credentials))
            with writes:
                identified = identify_return(filename, repository=root, usb=usb)
                if identified["status"] == "identificado":
                    program_data(root, str(identified["ano"]), identified["cliente"], identified["programa"])
                    identified = adjustment_importer.import_adjustment(
                        filename, repository=root, usb=usb, replace=substituir)
        message, status = IMPORT_MESSAGES[identified["status"]]
        return registration_page(request, status, message)

    @app.get("/programa")
    def detail(request: Request, ano: str, cliente: str, codigo: str,
               cadastrado: bool = False, aprovado: bool = False):
        program = program_data(safe_path(repository), ano, cliente, codigo)
        message = ""
        if cadastrado:
            message = "Original cadastrado."
        elif aprovado and program["status"] == "aprovado":
            message = "Aprovação registrada."
        pending = program["status"] in ("aguardando_aprovacao", "novo_ajuste_aguardando_aprovacao")
        return render(request, "detail.html", program=program, files=FILES, message=message,
                      fingerprint=fingerprint(program["files"]["ajuste"]) if pending else None)

    @app.get("/arquivo")
    def download(ano: str, cliente: str, codigo: str, tipo: str):
        program = program_data(safe_path(repository), ano, cliente, codigo)
        path = program["files"].get(tipo)
        if path is None or not path.is_file():
            raise HTTPException(404, "Arquivo não encontrado.")
        return FileResponse(path, filename=path.name, media_type="application/octet-stream")

    @app.post("/aprovacao")
    def approve(ano: str = Form(), cliente: str = Form(), codigo: str = Form(),
                versao: str = Form(), confirmar: bool = Form(False)):
        if not confirmar:
            raise HTTPException(400, "Confirme explicitamente a aprovação.")
        with writes:
            root = safe_path(repository)
            program = program_data(root, ano, cliente, codigo)
            adjustment = program["files"]["ajuste"]
            if not adjustment.is_file() or fingerprint(adjustment) != versao:
                raise HTTPException(409, "O ajuste mudou. Consulte o programa e confirme novamente.")
            program_approver.approve_program(ano, cliente, codigo, repository=root)
        return RedirectResponse(f"/programa?{program['query']}&aprovado=1", status_code=303)

    return app


if os.getenv("SHIMA_CLOUD_DEMO") == "1" or os.getenv("RENDER") == "true":
    app = create_app(cloud_origin=os.getenv("RENDER_EXTERNAL_URL", ""),
                     password=os.getenv("SHIMA_DEMO_PASSWORD"))
else:
    app = create_app()
