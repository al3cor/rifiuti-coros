"""Calendario della raccolta porta a porta dell'Unione del Coros.  # R001 R002 R004 R012

Legge dati/calendario.json (formato descritto nel file stesso) e risponde a due domande:
- che cosa si ritira in una data (`raccolte`);
- quando passa un certo rifiuto (`prossima`).

Ogni risposta dice anche se è *certa*: una data fuori dagli anni dei recuperi, nella settimana di
una festa senza raccolta, non è certa (i recuperi spostano tutta la settimana), e chi chiama
DEVE dirlo invece di indovinare (R002).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import date, timedelta
from pathlib import Path

# Tipi di utenza ammessi nei dati.
UTENZE = ("domestiche", "non_domestiche")
# Quanti giorni avanti cerca `prossima`: il secco passa almeno una volta ogni 3 settimane.
GIORNI_RICERCA = 45


class DatiNonValidi(ValueError):
    """I dati del calendario non rispettano il formato atteso."""


@dataclass(frozen=True)
class Esito:
    """Che cosa si ritira in un giorno."""

    giorno: date
    rifiuti: tuple[str, ...]  # chiavi di "rifiuti" nei dati, nell'ordine dei dati
    festa: bool = False  # giorno di festa senza raccolta
    recupero: bool = False  # il giorno viene dal calendario dei recuperi
    certo: bool = True  # False = settimana di festa non coperta dai recuperi pubblicati
    note: tuple[str, ...] = field(default_factory=tuple)


def pasqua(anno: int) -> date:
    """Domenica di Pasqua (calendario gregoriano, algoritmo anonimo di Meeus/Jones/Butcher)."""
    a = anno % 19
    b, c = divmod(anno, 100)
    d, e = divmod(b, 4)
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mese, giorno = divmod(h + l - 7 * m + 114, 31)
    return date(anno, mese, giorno + 1)


def occorrenza_nel_mese(giorno: date) -> int:
    """1 se è il primo lunedì/martedì/... del mese, 2 se il secondo, e così via."""
    return (giorno.day - 1) // 7 + 1


class Calendario:
    """Regole settimanali + recuperi, caricati da un dizionario già letto da JSON."""

    def __init__(self, dati: dict):
        errori = valida(dati)
        if errori:
            raise DatiNonValidi("; ".join(errori))
        self.dati = dati
        self.rifiuti: dict = dati["rifiuti"]
        self._recuperi: dict[date, dict] = {}
        self._coperture: list[tuple[date, date]] = []
        for anno in dati.get("recuperi", {}).values():
            self._coperture.append((date.fromisoformat(anno["dal"]), date.fromisoformat(anno["al"])))
            for giorno, voce in anno["giorni"].items():
                self._recuperi[date.fromisoformat(giorno)] = voce

    @classmethod
    def da_file(cls, percorso: str | Path) -> "Calendario":
        with open(percorso, encoding="utf-8") as f:
            return cls(json.load(f))

    # --- feste -------------------------------------------------------------------------
    def festa_senza_raccolta(self, giorno: date) -> bool:
        """Festa senza raccolta secondo il calendario settimanale (i recuperi possono smentirla)."""
        feste = self.dati.get("festivi_senza_raccolta", {})
        if giorno.strftime("%m-%d") in feste.get("fissi", []):
            return True
        return bool(feste.get("pasquetta")) and giorno == pasqua(giorno.year) + timedelta(days=1)

    def coperto(self, giorno: date) -> bool:
        """True se il giorno sta dentro un calendario dei recuperi pubblicato."""
        return any(dal <= giorno <= al for dal, al in self._coperture)

    def _settimana_con_festa(self, giorno: date) -> bool:
        lunedi = giorno - timedelta(days=giorno.weekday())
        return any(self.festa_senza_raccolta(lunedi + timedelta(days=n)) for n in range(7))

    # --- domande -----------------------------------------------------------------------
    def raccolte(self, giorno: date, utenza: str = "domestiche", panni: bool = False) -> Esito:
        """Che cosa si ritira `giorno`. `panni`=False toglie i panni igienici (servizio su iscrizione)."""
        if utenza not in UTENZE:
            raise ValueError(f"utenza sconosciuta: {utenza!r}")
        voce = self._recuperi.get(giorno)
        if voce is not None:
            if voce.get("festa"):
                return Esito(giorno, (), festa=True, recupero=True)
            elenco = tuple(voce.get(utenza, ()))
            return Esito(giorno, self._filtra(elenco, panni), recupero=True)

        certo = self.coperto(giorno) or not self._settimana_con_festa(giorno)
        if self.festa_senza_raccolta(giorno):
            return Esito(giorno, (), festa=True, certo=certo)
        regole = self.dati["settimanale"][utenza].get(str(giorno.isoweekday()), [])
        n = occorrenza_nel_mese(giorno)
        elenco = tuple(r["r"] for r in regole if "settimane" not in r or n in r["settimane"])
        return Esito(giorno, self._filtra(elenco, panni), certo=certo)

    def prossima(self, rifiuto: str, da: date, utenza: str = "domestiche",
                 giorni: int = GIORNI_RICERCA) -> Esito | None:
        """Primo giorno da `da` (compreso) in cui passa `rifiuto`; None se non passa entro `giorni`."""
        if rifiuto not in self.rifiuti:
            raise ValueError(f"rifiuto sconosciuto: {rifiuto!r}")
        for n in range(giorni + 1):
            esito = self.raccolte(da + timedelta(days=n), utenza, panni=True)
            if rifiuto in esito.rifiuti:
                return esito
        return None

    def _filtra(self, elenco: tuple[str, ...], panni: bool) -> tuple[str, ...]:
        if panni:
            return elenco
        return tuple(r for r in elenco if not self.rifiuti.get(r, {}).get("solo_iscritti"))


def valida(dati: object) -> list[str]:
    """Elenco degli errori di formato (vuoto se i dati vanno bene). Non solleva mai eccezioni."""
    errori: list[str] = []
    if not isinstance(dati, dict):
        return ["il calendario deve essere un oggetto JSON"]
    rifiuti = dati.get("rifiuti")
    if not isinstance(rifiuti, dict) or not rifiuti:
        return ["manca 'rifiuti'"]
    settimanale = dati.get("settimanale")
    if not isinstance(settimanale, dict):
        return ["manca 'settimanale'"]
    for utenza in UTENZE:
        giorni = settimanale.get(utenza)
        if not isinstance(giorni, dict):
            errori.append(f"manca settimanale.{utenza}")
            continue
        for g, regole in giorni.items():
            if g.startswith("_"):
                continue
            if g not in {str(n) for n in range(1, 8)} or not isinstance(regole, list):
                errori.append(f"settimanale.{utenza}.{g}: giorno o regole non validi")
                continue
            for r in regole:
                if not isinstance(r, dict) or r.get("r") not in rifiuti:
                    errori.append(f"settimanale.{utenza}.{g}: rifiuto sconosciuto {r!r}")
                elif "settimane" in r and not (
                    isinstance(r["settimane"], list) and all(x in (1, 2, 3, 4, 5) for x in r["settimane"])
                ):
                    errori.append(f"settimanale.{utenza}.{g}: 'settimane' non valido")
    recuperi = dati.get("recuperi", {})
    if not isinstance(recuperi, dict):
        return errori + ["'recuperi' deve essere un oggetto"]
    for anno, voce in recuperi.items():
        try:
            dal, al = date.fromisoformat(voce["dal"]), date.fromisoformat(voce["al"])
            giorni = voce["giorni"]
        except (KeyError, TypeError, ValueError):
            errori.append(f"recuperi.{anno}: servono 'dal', 'al' (AAAA-MM-GG) e 'giorni'")
            continue
        if dal > al:
            errori.append(f"recuperi.{anno}: 'dal' dopo 'al'")
        for giorno, cosa in giorni.items():
            try:
                g = date.fromisoformat(giorno)
            except ValueError:
                errori.append(f"recuperi.{anno}: data non valida {giorno!r}")
                continue
            if not dal <= g <= al:
                errori.append(f"recuperi.{anno}: {giorno} fuori da {dal}..{al}")
            if not isinstance(cosa, dict):
                errori.append(f"recuperi.{anno}.{giorno}: deve essere un oggetto")
                continue
            for utenza in UTENZE:
                for r in cosa.get(utenza, []):
                    if r not in rifiuti:
                        errori.append(f"recuperi.{anno}.{giorno}.{utenza}: rifiuto sconosciuto {r!r}")
    return errori
