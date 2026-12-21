"""Comune ricordato tra le sessioni, su Workers KV.  # R008

Le letture e scritture di KV sono asincrone, i gestori di ask-sdk no: il Worker legge gli attributi
prima di chiamare i gestori, questo adattatore li tiene in memoria e dice dopo se vanno scritti.
La chiave è un'impronta dell'id utente di Amazon (non l'id in chiaro); il valore contiene solo il comune.
"""
from __future__ import annotations

import hashlib

from ask_sdk_core.attributes_manager import AbstractPersistenceAdapter


def chiave_utente(id_utente: str) -> str:
    return "u:" + hashlib.sha256(id_utente.encode("utf-8")).hexdigest()


class AttributiPrecaricati(AbstractPersistenceAdapter):
    """Attributi di un solo utente, già letti; `da_scrivere` è None se non sono cambiati."""

    def __init__(self, attributi: dict | None):
        self.iniziali = dict(attributi or {})
        self.da_scrivere: dict | None = None

    def get_attributes(self, request_envelope):
        return dict(self.iniziali)

    def save_attributes(self, request_envelope, attributes):
        nuovi = {"comune": attributes["comune"]} if isinstance(attributes.get("comune"), str) else {}
        self.da_scrivere = nuovi if nuovi != self.iniziali else None

    def delete_attributes(self, request_envelope):
        self.da_scrivere = {}
