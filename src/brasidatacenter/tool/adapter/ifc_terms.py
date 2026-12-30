"""The names the IFC 4.3 dictionary of buildingSMART (bSDD) gives to the classes and the properties of IFC, in each language.

The dictionary (``third_party/bsdd_ifc_4_3``, as buildingSMART publishes it: see ``third_party/NOTICE.md``) is read once per
process, the way the ontologies are (``ontology_cache``): a language is read the first time a name is asked in it, only the
names are kept, and the files are not read again. They are inside the package, so they travel in its wheel, which is what the
browser keeps for the Pyodide that runs it.

The dictionary answers the English name for a term it has not translated, so a name equal to the English one is not a
translation, and ``name`` says there is none. The terms the dictionary does not have (the property sets, some properties and
attributes, the classes of IFC4 that IFC 4.3 dropped), and the classes it does not translate, are named by ``ifc_terms.ttl``, written by us (the property sets and the classes the
dictionary does not have in each language, the other terms only in pt-BR), and it answers first: it names what the dictionary does not, and corrects the English names the dictionary split in the middle of a word
(``Has Part Wind Ing``). It is parsed once per process too.
"""

from __future__ import annotations

import json
import re
from importlib.resources import files
from typing import Any

#: The languages of the dictionary this package keeps, by the tag the application asks them by (lower case).
LANGUAGES: dict[str, str] = {"en": "EN", "pt-br": "pt-BR", "es-es": "es-ES"}
#: What the dictionary lists, by the kind the callers ask for and the key of its answer.
KINDS: dict[str, tuple[str, str]] = {"property": ("Properties", "properties"), "class": ("Classes", "classes")}

#: What ``ifc_terms.ttl`` names, by the kind the callers ask for and its class in that file.
OWN_KINDS: dict[str, str] = {"property": "Property", "property_set": "PropertySet", "attribute": "Attribute", "class": "Class"}
_OWN: dict[str, dict[str, dict[str, str]]] = {}

_PAGE = re.compile(r"^(?P<kind>\w+)\.(?P<language>[\w-]+)\.(?P<offset>\d+)\.json$")
_NAMES: dict[tuple[str, str], dict[str, str]] = {}


def name(kind: str, code: str, language: str) -> str | None:
    """
    The name the dictionary gives in the language to the property or the class with this code (``FireRating``, ``IfcDoor``),
    or ``None`` when it has none: the code is not in the dictionary (a property of a set the model defines), or the
    dictionary has not translated it.

    Raises:
        ValueError: the kind or the language is not one of the dictionary.
    """
    if kind not in KINDS and kind not in OWN_KINDS:
        raise ValueError(f"The IFC dictionary has no kind '{kind}': {', '.join([*KINDS, *[k for k in OWN_KINDS if k not in KINDS]])}.")
    if language.lower() not in LANGUAGES:
        raise ValueError(f"The IFC dictionary has no language '{language}': {', '.join(LANGUAGES.values())}.")

    own = _own(kind).get(language.lower(), {}).get(code) if kind in OWN_KINDS else None
    if own is not None:
        return own
    if kind not in KINDS:
        return None

    translated = _names(kind, language)
    if language.lower() == "en":
        return translated.get(code)

    named = translated.get(code)
    return None if named is None or named == _names(kind, "en").get(code) else named


def _own(kind: str) -> dict[str, dict[str, str]]:
    """The name of each term of the kind that ``ifc_terms.ttl`` names, by the language (lower case) and the code."""
    if not _OWN:
        from rdflib import Graph, Namespace, RDF, RDFS

        ifct = Namespace("https://brasidata.com/ontology/ifc-terms#")
        graph = Graph()
        graph.parse(data=files("brasidatacenter").joinpath("ifc_terms.ttl").read_text(encoding="utf-8"), format="turtle")
        for own_kind, cls in OWN_KINDS.items():
            names: dict[str, dict[str, str]] = {}
            for term in graph.subjects(RDF.type, ifct[cls]):
                code = str(graph.value(term, ifct.code))
                for label in graph.objects(term, RDFS.label):
                    names.setdefault(label.language.lower(), {})[code] = str(label)
            _OWN[own_kind] = names
    return _OWN[kind]


def _names(kind: str, language: str) -> dict[str, str]:
    if kind not in KINDS:
        raise ValueError(f"The IFC dictionary has no kind '{kind}': {', '.join(KINDS)}.")
    if language.lower() not in LANGUAGES:
        raise ValueError(f"The IFC dictionary has no language '{language}': {', '.join(LANGUAGES.values())}.")

    key = (kind, language.lower())
    if key not in _NAMES:
        _NAMES[key] = _read(*KINDS[kind], LANGUAGES[language.lower()])
    return _NAMES[key]


def _read(kind: str, listed: str, language: str) -> dict[str, str]:
    """The name of each term of the pages of the dictionary for the kind, in the language, by its code."""
    pages: list[Any] = sorted(
        (int(match["offset"]), page)
        for page in files("brasidatacenter").joinpath("third_party/bsdd_ifc_4_3").iterdir()
        if (match := _PAGE.match(page.name)) and match["kind"] == kind and match["language"] == language
    )
    if not pages:
        raise FileNotFoundError(f"The IFC dictionary has no page of {kind} in {language}.")

    names: dict[str, str] = {}
    for _, page in pages:
        for term in json.loads(page.read_text(encoding="utf-8"))[listed]:
            names[term["code"]] = term["name"]
    return names
