"""The interpretations of the commands of the CLI, and the ways a person asks for them, from the usage ontology."""

from __future__ import annotations

import re

from rdflib import Namespace
from rdflib.namespace import DCTERMS, RDF, RDFS

from brasidatacenter.resources import ontology_path
from brasidatacenter.tool.adapter.ontology_cache import parsed

_USAGE = Namespace("http://datacenter.app.br/ontology/tool/ontobdc/usage/ns.ttl#")
_USAGE_PATH: tuple[str, ...] = ("tool", "ontobdc", "usage", "interpretation.ttl")
_COMMANDS_PATH: tuple[str, ...] = ("tool", "ontobdc", "core", "commands.ttl")
_PARAMETERS_PATH: tuple[str, ...] = ("tool", "ontobdc", "usage", "parameter.ttl")
_GREETINGS_PATH: tuple[str, ...] = ("tool", "ontobdc", "usage", "greeting.ttl")
_VALUE_TO_SAY = re.compile(r"\{(\w+)\}")


def _in(tag: str | None, wanted: str) -> bool:
    """Whether the language tag is the one asked for, or a regional variant of it."""
    tag = (tag or "").lower()
    return tag == wanted or tag.startswith(f"{wanted}-")


def interpretation_utterances(language: str) -> list[dict[str, str]]:
    """
    Return every way of asking for an interpretation that the usage ontology has in ``language``, as
    ``{"interpretation": str, "label": str, "command_id": str, "command_line": str, "parameters": dict[str, str],
    "utterance": str}``, ``label`` being what the interpretation is called in the language,
    ordered by interpretation and then by text. ``interpretation`` is the name of the individual in the ontology, and
    ``parameters`` says, for each value the command line asks for between braces, where it comes from (the identifier of its
    source in ``usage/parameter.ttl``).

    A language without subtag (``pt``) also matches its regional variants (``pt-BR``). A language the
    ontology has no utterance in is an error: it never answers with another language.

    The id of each command is the one of the command it points to in the code ontology (``core/commands.ttl``).

    Raises:
        ValueError: ``language`` is empty, the ontology has no utterance in it, an interpretation points to a command
            that the code ontology does not register, has not exactly one command line, or asks for a value no parameter
            of ``usage/parameter.ttl`` describes.
    """
    if not language:
        raise ValueError("The language of the utterances is empty.")

    wanted = language.lower()
    graph = parsed(ontology_path(*_USAGE_PATH))
    commands = parsed(ontology_path(*_COMMANDS_PATH))
    parameters = parsed(ontology_path(*_PARAMETERS_PATH))
    sources: dict[str, str] = {}
    for parameter in parameters.subjects(RDF.type, _USAGE.Parameter):
        source = parameters.value(parameter, _USAGE.source)
        source_id = parameters.value(source, DCTERMS.identifier) if source is not None else None
        if source_id is None:
            raise ValueError(f"The parameter {parameter} has no source with an identifier.")
        sources[str(parameters.value(parameter, DCTERMS.identifier))] = str(source_id)
    found: list[dict[str, str]] = []
    for interpretation in graph.subjects(RDF.type, _USAGE.Interpretation):
        target = graph.value(interpretation, _USAGE.forCommand)
        identifier = commands.value(target, DCTERMS.identifier) if target is not None else None
        if identifier is None:
            raise ValueError(
                f"The interpretation {interpretation} points to no command registered in the code ontology: {target}."
            )
        lines = list(graph.objects(interpretation, _USAGE.commandLine))
        if len(lines) != 1:
            raise ValueError(f"The interpretation {interpretation} has {len(lines)} command lines, not exactly one.")
        labels = [str(label) for label in graph.objects(interpretation, RDFS.label) if _in(label.language, wanted)]
        if len(labels) != 1:
            raise ValueError(f"The interpretation {interpretation} has {len(labels)} labels in {language!r}, not exactly one.")
        line = str(lines[0])
        asked = {name: sources.get(name) for name in _VALUE_TO_SAY.findall(line)}
        unknown = sorted(name for name, source in asked.items() if source is None)
        if unknown:
            raise ValueError(f"The command line {line!r} asks for {unknown}, which no parameter of the usage ontology describes.")
        for utterance in graph.objects(interpretation, _USAGE.utterance):
            if _in(utterance.language, wanted):
                found.append({
                    "interpretation": str(interpretation).rsplit("#", 1)[-1],
                    "label": labels[0],
                    "command_id": str(identifier),
                    "command_line": line,
                    "parameters": asked,
                    "utterance": str(utterance),
                })

    if not found:
        raise ValueError(f"The usage ontology has no utterance of an interpretation in the language {language!r}.")

    return sorted(found, key=lambda item: (item["interpretation"], item["utterance"]))


def greeting_utterances(language: str) -> list[dict[str, object]]:
    """
    Return every way of greeting that the usage ontology has in ``language``, as
    ``{"greeting": str, "offers": list[str], "utterance": str}``, ordered by greeting and then by text. ``greeting`` is the
    name of the individual in the ontology, and ``offers`` the names of the interpretations it offers, in order.

    A language without subtag (``pt``) also matches its regional variants (``pt-BR``). A language the ontology has no
    greeting in is an error: it never answers with another language.

    Raises:
        ValueError: ``language`` is empty, the ontology has no greeting in it, or a greeting offers nothing.
    """
    if not language:
        raise ValueError("The language of the greetings is empty.")

    wanted = language.lower()
    greetings = parsed(ontology_path(*_GREETINGS_PATH))
    found: list[dict[str, object]] = []
    for greeting in greetings.subjects(RDF.type, _USAGE.Greeting):
        offers = sorted(str(offered).rsplit("#", 1)[-1] for offered in greetings.objects(greeting, _USAGE.offers))
        if not offers:
            raise ValueError(f"The greeting {greeting} offers no interpretation.")
        for utterance in greetings.objects(greeting, _USAGE.utterance):
            if _in(utterance.language, wanted):
                found.append({
                    "greeting": str(greeting).rsplit("#", 1)[-1],
                    "offers": offers,
                    "utterance": str(utterance),
                })

    if not found:
        raise ValueError(f"The usage ontology has no greeting in the language {language!r}.")

    return sorted(found, key=lambda item: (str(item["greeting"]), str(item["utterance"])))
