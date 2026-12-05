from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.demo_fixtures import fixture_bytes
from app.web import create_app


class RenderDemoTests(TestCase):
    origin = "https://shima-demo.example"
    password = "fictional-password-for-tests-only"
    fields = {"ano": "2026", "cliente": "Cliente Fictício", "codigo": "DEMO-404"}

    def setUp(self):
        folder = Path(self.enterContext(TemporaryDirectory())).resolve()
        self.local_data = folder / "unused"
        self.app = create_app(self.local_data, cloud_origin=self.origin, password=self.password)

    def client(self):
        return TestClient(self.app, base_url=self.origin)

    def post(self, client, path, **kwargs):
        return client.post(path, auth=("demo", self.password), follow_redirects=False,
                           headers={"origin": self.origin}, **kwargs)

    def test_health_is_public_and_checks_seeded_repository(self):
        with self.client() as client:
            response = client.get("/health")
            self.assertEqual((response.status_code, response.json()), (200, {"status": "ok"}))
            with patch("app.web.Path.is_dir", return_value=False):
                response = client.get("/health")
            self.assertEqual((response.status_code, response.json()), (503, {"status": "unavailable"}))
            self.assertEqual(client.get("/health", headers={"host": "other.example"}).status_code, 400)
        with TestClient(create_app(self.local_data)) as client:
            self.assertEqual(client.get("/health").json(), {"status": "ok"})

    def test_cloud_configuration_fails_closed(self):
        for url, password in (("", self.password), ("http://shima-demo.example", self.password),
                              (self.origin, ""), (self.origin, "short"), (self.origin + "/x", self.password)):
            with self.subTest(url=url), self.assertRaises(RuntimeError):
                create_app(self.local_data, cloud_origin=url, password=password)

    def test_authentication_origin_and_request_logs(self):
        with self.client() as client:
            for path in ("/", "/arquivo", "/static/contrast.js"):
                response = client.get(path)
                self.assertEqual(response.status_code, 401)
                self.assertIn("Basic", response.headers["www-authenticate"])
            for path in ("/cadastro", "/importacao", "/aprovacao"):
                self.assertEqual(client.post(path).status_code, 401)
            self.assertEqual(client.get("/", headers={"authorization": "Basic invalid%%"}).status_code, 401)
            self.assertEqual(client.get("/", auth=("demo", "incorrect")).status_code, 401)
            for headers in ({}, {"origin": "https://other.example"},
                            {"origin": self.origin, "sec-fetch-site": "cross-site"}):
                self.assertEqual(client.post("/aprovacao", auth=("demo", self.password),
                                             headers=headers).status_code, 403)
            with self.assertLogs("uvicorn.error.shima", level="INFO") as logs:
                response = client.get("/?codigo=private-query", auth=("demo", self.password))
            self.assertEqual(response.status_code, 200)
            self.assertIn("GET / status=200", logs.output[0])
            self.assertNotIn("private-query", logs.output[0])
            self.assertNotIn(self.password, logs.output[0])

    def test_body_limit_before_and_during_form_parsing(self):
        with self.client() as client:
            large = b"a" * 9000
            response = self.post(client, "/importacao", files={"arquivo": ("DEMO-404.112", large)})
            self.assertEqual(response.status_code, 413)
            response = client.post("/aprovacao", auth=("demo", self.password), content=iter([b"x=" + large]),
                                   headers={"origin": self.origin,
                                            "content-type": "application/x-www-form-urlencoded"})
            self.assertEqual(response.status_code, 413)

    def test_cloud_only_accepts_fictitious_files_and_resets_after_restart(self):
        original, adjustment = "DEMO-404.000", "DEMO-404.112"
        with self.client() as client:
            for fields, name, content in (
                (self.fields, original, b"conteudo fora do padrao"),
                ({**self.fields, "cliente": "Outra Malharia"}, original, fixture_bytes(original)),
                (self.fields, "../DEMO-404.000", fixture_bytes(original)),
            ):
                self.assertEqual(self.post(client, "/cadastro", data=fields,
                                           files={"arquivo": (name, content)}).status_code, 400)
            windows_original = fixture_bytes(original).replace(b"\n", b"\r\n")
            self.assertEqual(self.post(client, "/cadastro", data=self.fields,
                                       files={"arquivo": (original, windows_original)}).status_code, 303)
            self.assertEqual(self.post(client, "/importacao",
                                       files={"arquivo": (adjustment, b"nao ficticio")}).status_code, 400)
            self.assertEqual(self.post(client, "/importacao",
                                       files={"arquivo": (adjustment, fixture_bytes(adjustment))}).status_code, 201)
            approval = {**self.fields, "versao": sha256(fixture_bytes(adjustment)).hexdigest(), "confirmar": "true"}
            self.assertEqual(self.post(client, "/aprovacao", data=approval).status_code, 303)
            parameters = {**self.fields, "tipo": "aprovado"}
            result = client.get("/arquivo", params=parameters, auth=("demo", self.password))
            self.assertEqual(result.content, fixture_bytes(adjustment))
            self.assertIn("attachment", result.headers["content-disposition"])
            revised = fixture_bytes(adjustment, revised=True)
            self.assertEqual(self.post(client, "/importacao",
                                       files={"arquivo": (adjustment, revised)}).status_code, 409)
            self.assertEqual(self.post(client, "/importacao", data={"substituir": "true"},
                                       files={"arquivo": (adjustment, revised)}).status_code, 200)
            self.assertEqual(self.post(client, "/aprovacao", data=approval).status_code, 409)
            approval["versao"] = sha256(revised).hexdigest()
            self.assertEqual(self.post(client, "/aprovacao", data=approval).status_code, 303)
            self.assertEqual(client.get("/arquivo", params=parameters,
                                        auth=("demo", self.password)).content, revised)
            result = client.get("/arquivo", params={**parameters, "cliente": ".."},
                                auth=("demo", self.password))
            self.assertEqual(result.status_code, 400)
        with self.client() as client:
            page = client.get("/", auth=("demo", self.password)).text
            self.assertIn("DEMO-101", page)
            self.assertNotIn("DEMO-404", page)
        self.assertFalse(self.local_data.exists())
