# ifc4_owl.ttl

The ifcOWL ontology of IFC4 (FINAL), as generated from the EXPRESS schema by the IFC-to-RDF converter of
Pieter Pauwels, Jyrki Oraskari and Davy Van Deursen, and published by the converter project
(`pipauwel/IFCtoRDF`, `src/main/resources/IFC4.ttl`). It is the ontology of the namespace
`https://standards.buildingsmart.org/IFC/DEV/IFC4/FINAL/OWL#` that `domain/aeco/representation/bsi_ifc.ttl` binds to.
The file is kept as it was published (its namespace is written with `http`).

License: [Creative Commons Attribution 3.0](http://creativecommons.org/licenses/by/3.0/), as the file declares
(`cc:license`). Creators: Pieter Pauwels and Walter Terkaj; contributors: Jakob Beetz, Aleksandra Sojic and
Maria Poveda Villalon.

It is not an ontology of the `ontology/` tree on purpose: the files of that tree are all parsed when the facades are
looked for, and this one is large. It is read only by `brasidatacenter.tool.adapter.class_definition`, which scans its
text for the class that was asked about.


# bsdd_ifc_4_3/

The terms of the IFC 4.3 dictionary of the buildingSMART Data Dictionary (bSDD), the names of the properties and of the classes (the
groups of properties among them) in English, Portuguese (pt-BR) and Spanish (es-ES), as the API of the bSDD answers them
(`https://api.bsdd.buildingsmart.org/api/Dictionary/v1`, dictionary `https://identifier.buildingsmart.org/uri/buildingsmart/ifc/4.3`).
Each file is one page of one list, exactly as received; `scripts/vendor_bsdd_ifc.py` fetches them again. The files are not
adapted in any way. Where the dictionary has no translation, the API answers the English name.

Credit: (c) buildingSMART International Ltd. Published by buildingSMART International under the
[Creative Commons Attribution-NoDerivatives 4.0 International License](https://creativecommons.org/licenses/by-nd/4.0/legalcode)
(CC BY-ND 4.0), which is what the dictionary declares (`license`, `licenseUrl`). No warranty is given: see the license.

What this package says about them stays out of them: it reads the names through `brasidatacenter.tool.adapter.ifc_terms`.
