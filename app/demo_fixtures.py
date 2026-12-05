"""Conteúdo canônico da demonstração, sem dados industriais."""
import re

CLIENTS = ("Malharia Exemplo", "Estúdio Têxtil Fictício", "Cliente Fictício")


def fixture_bytes(filename, *, revised=False):
    code, extension = filename.rsplit(".", 1)
    label = {"000": "ORIGINAL", "112": "AJUSTE"}[extension]
    text = f"{label} FICTÍCIO {code}\nIncompatível com máquinas industriais.\n"
    if revised:
        text += "Revisão fictícia para nova aprovação.\n"
    return text.encode("utf-8")


def is_fixture(filename, content):
    if re.fullmatch(r"DEMO-[0-9]{3}\.(000|112)", filename) is None:
        return False
    return content == fixture_bytes(filename) or (
        filename.endswith(".112") and content == fixture_bytes(filename, revised=True)
    )
