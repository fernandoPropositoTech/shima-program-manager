import re
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from app import web
from scripts.generate_demo_data import generate


class WebTests(TestCase):
    fields = {"ano": "2026", "cliente": "Malharia Fictícia", "codigo": "DEMO-01"}
    original = b"ORIGINAL FICTICIO"
    adjusted = b"AJUSTE FICTICIO"

    def setUp(self):
        self.data = Path(self.enterContext(TemporaryDirectory())).resolve() / "demo"
        self.client = self.enterContext(TestClient(web.create_app(self.data)))

    def register(self, fields=None, name="DEMO-01.000", content=original):
        return self.client.post("/cadastro", data=fields or self.fields,
                                files={"arquivo": (name, content)}, follow_redirects=False)

    def upload(self, name="DEMO-01.112", content=adjusted, replace=False):
        return self.client.post("/importacao", data={"substituir": str(replace)},
                                files={"arquivo": (name, content)})

    def detail(self):
        return self.client.get("/programa", params=self.fields)

    def download(self, kind):
        return self.client.get("/arquivo", params={**self.fields, "tipo": kind})

    def test_demo_and_dashboard(self):
        self.assertIn("Nenhum programa cadastrado", self.client.get("/").text)
        generate(self.data)
        generate(self.data)
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        for count in ("<dd>3</dd>", "<dd>2</dd>", "<dd>1</dd>"):
            self.assertIn(count, page.text)
        self.assertIn("Alto contraste", page.text)
        self.assertEqual(self.client.get("/static/contrast.js").status_code, 200)
        self.assertEqual(self.client.get("/static/style.css").status_code, 200)
        page = self.client.get("/", params={"cliente": "MALHARIA", "codigo": "101"})
        self.assertIn("DEMO-101", page.text)
        self.assertNotIn("DEMO-202", page.text)
        self.assertIn("Nenhum programa encontrado", self.client.get("/", params={"codigo": "xyz"}).text)

    def test_registration_and_original_protection(self):
        self.assertEqual(self.client.get("/cadastro").status_code, 200)
        result = self.register()
        self.assertEqual(result.status_code, 303)
        self.assertIn("Original cadastrado", self.client.get(result.headers["location"]).text)
        self.assertEqual(self.register(content=b"overwrite").status_code, 409)
        original = self.download("original")
        self.assertEqual(original.content, self.original)
        self.assertIn("attachment", original.headers["content-disposition"])
        self.assertEqual(self.download("ajuste").status_code, 404)
        self.assertEqual(self.download("../original").status_code, 404)

    def test_upload_validation_and_identification(self):
        self.assertEqual(self.client.post("/cadastro").status_code, 422)
        self.assertEqual(self.register(name="wrong.000").status_code, 400)
        self.assertEqual(self.register(name="DEMO-01.exe").status_code, 400)
        self.assertEqual(self.register(content=b"").status_code, 400)
        self.assertEqual(self.register(fields={**self.fields, "cliente": ".."}).status_code, 400)
        self.assertEqual(self.register(fields={**self.fields, "ano": "99"}).status_code, 400)
        self.assertEqual(self.upload("../DEMO-01.112").status_code, 400)
        self.assertEqual(self.upload("DEMO-01.exe").status_code, 400)
        self.assertEqual(self.upload("NUL.112").status_code, 400)
        with patch.object(web, "MAX_UPLOAD", 2):
            self.assertEqual(self.upload().status_code, 413)
        self.assertEqual(self.upload().status_code, 404)
        self.assertEqual(self.register().status_code, 303)
        self.assertEqual(self.register(fields={**self.fields, "ano": "2025"}).status_code, 303)
        response = self.upload()
        self.assertEqual(response.status_code, 409)
        self.assertIn("vários clientes ou anos", response.text)
        self.assertIn("Sem ajuste", self.detail().text)

    def test_approval_confirmation_and_adjustment_replacement(self):
        self.register()
        self.assertEqual(self.upload().status_code, 201)
        self.assertIn("igual ao ajuste", self.upload().text)
        page = self.detail()
        self.assertIn("Aguardando aprovação", page.text)
        self.assertEqual(self.download("ajuste").content, self.adjusted)
        digest = re.search(r'name="versao" value="([a-f0-9]+)"', page.text)[1]
        fields = {**self.fields, "versao": digest}
        self.assertEqual(self.client.post("/aprovacao", data=fields).status_code, 400)
        self.assertEqual(self.download("aprovado").status_code, 404)
        first = self.client.post("/aprovacao", data={**fields, "confirmar": "true"})
        self.assertIn("Aprovação registrada", first.text)
        self.assertEqual(self.download("aprovado").content, self.adjusted)

        new = b"NOVO AJUSTE FICTICIO"
        response = self.upload(content=new)
        self.assertEqual(response.status_code, 409)
        self.assertIn("Confirme a substituição", response.text)
        self.assertEqual(self.download("ajuste").content, self.adjusted)
        self.assertEqual(self.upload(content=new, replace=True).status_code, 200)
        self.assertEqual(self.client.post("/aprovacao", data={**fields, "confirmar": "true"}).status_code, 409)
        self.assertEqual(self.download("aprovado").content, self.adjusted)
        page = self.detail()
        self.assertIn("Novo ajuste aguardando aprovação", page.text)
        digest = re.search(r'name="versao" value="([a-f0-9]+)"', page.text)[1]
        self.assertEqual(self.client.post("/aprovacao", data={**fields, "versao": digest,
                                                             "confirmar": "true"}).status_code, 200)
        self.assertEqual(self.download("aprovado").content, new)
        self.assertEqual(self.download("original").content, self.original)

    def test_local_requests_and_storage_errors(self):
        self.assertEqual(self.client.get("/", headers={"host": "example.org"}).status_code, 400)
        self.assertEqual(self.client.post("/cadastro", headers={"origin": "https://example.org"}).status_code, 403)
        self.assertEqual(self.detail().status_code, 404)
        self.assertEqual(self.client.get("/programa", params={**self.fields, "cliente": ".."}).status_code, 400)
        with patch.object(web.program_registrar, "register_program", side_effect=OSError("private path")):
            response = self.register()
        self.assertEqual(response.status_code, 500)
        self.assertNotIn("private path", response.text)
