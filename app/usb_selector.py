"""Selecao explicita de unidades e perfis, sem persistencia ou escrita."""

import re
from types import MappingProxyType

from app import removable_drive_detector


OPERATIONAL_PROFILES = MappingProxyType({
    "SSR": "maquinas 14",
    "SV": "maquinas 14 SVS",
    "GAUGA": "maquinas 14 SSG234",
    "GAUGUINHA": "SSG202",
    "SES234": "maquinas 12",
})


def _normalize_drive(drive):
    if not isinstance(drive, str) or not re.fullmatch(r"[A-Za-z]:\\?", drive):
        raise ValueError("Informe somente a raiz de uma unidade, como D: ou D:\\.")
    return drive[:2].upper() + "\\"


def select_usb(drive, profile) -> dict:
    """Valida uma associacao isolada contra uma nova deteccao.

    Aceita letra em qualquer caixa, com ou sem barra invertida final.
    Perfil aceita variacoes de caixa; nao remove espacos nem faz aproximacoes.
    ValueError indica entrada invalida/unidade ausente. DriveDetectionError
    do detector e propagado. Nao garante identidade fisica apos reconexao.
    """
    normalized = _normalize_drive(drive)
    if not isinstance(profile, str) or profile.upper() not in OPERATIONAL_PROFILES:
        raise ValueError("Perfil operacional desconhecido.")
    profile = profile.upper()
    drives = removable_drive_detector.detect_removable_drives()
    matches = [item for item in drives if _normalize_drive(item["drive"]) == normalized]
    if not matches:
        raise ValueError("Unidade nao encontrada na deteccao atual de removiveis.")
    if len(matches) != 1:
        raise ValueError("Unidade duplicada na deteccao; selecao ambigua.")
    item = matches[0]
    return {"drive": normalized, "label": item.get("label"),
            "filesystem": item.get("filesystem"), "profile": profile,
            "status": "selecionado"}


class UsbSelection:
    """Conjunto de associacoes em memoria, sem estado global.

    Use uma instancia por selecao/configuracao. Letras identificam as unidades
    durante esta selecao, nao permanentemente apos desconexao/reconexao.
    """

    def __init__(self):
        self._associations = {}

    def select_usb(self, drive, profile) -> dict:
        selected = select_usb(drive, profile)
        previous = self._associations.get(selected["drive"])
        if previous is not None and previous["profile"] != selected["profile"]:
            raise ValueError("Unidade ja associada a outro perfil nesta selecao.")
        self._associations[selected["drive"]] = selected.copy()
        return selected

    @property
    def associations(self) -> list:
        """Copia das associacoes; nao representa uma nova consulta ao Windows."""
        return [self._associations[key].copy() for key in sorted(self._associations)]
