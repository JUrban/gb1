"""Manual phrase forecasts. The braces enclose the old words. A gap has no words."""

# Short contexts are for addressing, not part of the edit. The empty string deletes.
# (page, id, context, candidates)
CHOICES = [
    (
        2,
        "case",
        "singulären {zufall} das unendliche",
        ("fall", "sonderfall", "spezialfall"),
    ),
    (
        2,
        "case-pair",
        "einen {singulären zufall} das unendliche",
        ("singulären fall", "speziellen fall", "besonderen fall"),
    ),
    (2, "plural", "dieser auffassung {kommt} wieder", ("kommen", "kamen")),
    (2, "cantor", "art des unendlichen {} es ja die auch", ("ist",)),
    (
        2,
        "order",
        "unendlichen {es ja die auch} die durch",
        ("ist es ja auch", "ist es auch", "ist es ja"),
    ),
    (2, "tense", "logischen herleitung {kommt} man zurück", ("kam", "kommt")),
    (
        3,
        "point1",
        "nicht vom {} des endlichen",
        ("standpunkt", "standpunkte", "standpunkt aus"),
    ),
    (
        3,
        "point2",
        "dem finiten {} als einsichtig",
        ("standpunkt", "standpunkt aus", "standpunkte"),
    ),
    (
        3,
        "excluded",
        "bei br {} des satzes",
        ("ausschluss", "ablehnung", "ausschaltung"),
    ),
    (
        3,
        "full",
        "zu ihrer {gleichen} erfüllung",
        ("vollen", "vollständigen", "eigentlichen"),
    ),
    (3, "agreement", "so {ist} die methode und der aufbau", ("stehen", "sind", "ist")),
    (8, "axioms", "hat man {zu} folgende axiome", ("", "zb", "etwa")),
    (8, "last", "enthält eine {letzte} zahl", ("größte", "grösste", "letzte")),
    (
        8,
        "infinite",
        "gilt für jede {unendliche} geordnete menge",
        ("unbeschränkte", "nach oben unbeschränkte", "unendliche"),
    ),
    (
        8,
        "purpose",
        "zu dem {verfahren zwecke} ist es",
        ("zwecke", "verfahren", "letzteren zwecke"),
    ),
    (
        9,
        "natural",
        "der anschauung {natur gemässe} art",
        ("naturgemässe", "naturgemäße", "gemässe"),
    ),
    (9, "system", "stetige {größen reihe} wir", ("größenreihe", "grössenreihe")),
    (
        9,
        "join",
        "gelten dann folgende axiome sind {} größen so",
        ("und", "und zwei", "zwei"),
    ),
    (9, "inverse", "größer als {} kleiner als", ("oder", "und", "also")),
    (9, "distinct", "von zwei {} größen eindeutig", ("verschiedenen", "ungleichen")),
    (
        9,
        "cut",
        "nun noch {schnitt axiom} von dedekind",
        ("schnittaxiom", "schnitt axiom"),
    ),
]
# The second "case" and the "order" tests overlap two earlier proposals.
# Use this disjoint list for joint first-choice and shifted controls.
SECONDARY = {"case-pair", "order"}
# The two suppressed intervals around beta in axiom 1 merge when math is removed.
GAPS = {"point1", "point2", "excluded", "join", "inverse"}
