"""Explicit registration of newly authored catalogs.

These are provisional imports, not individually accepted factions. Each Army
export is immutable and checked against its Git blob ID before JSON decoding.
Keep new catalogs separate from the previously accepted seven-faction baseline.
"""

from dataclasses import dataclass


NOV = "e2a8532270a039796db45bd07b1d111dc7bc8311"
NOV_ALT = "0b402cf1bb8aaabe594c67da93bb4e59b049cfbc"
BASE = "6b79f39a3abbf5cd3d837fb9dc65e411fc35244b"
ARIADNA_BASE = "d4329bb596ffea5d568eb2435f74366c305a7630"


@dataclass(frozen=True)
class Expansion:
    army_id: int
    folder: str
    faction: str
    slug: str
    reference: str
    commit: str
    version: str
    blob: str
    families: tuple[str, ...]
    source_slug: str | None = None

    @property
    def pin(self):
        return f"exp-{self.army_id}"


# Family IDs are the authored JSON IDs, in native chart order (excluding
# wildcard tables). Do not derive IDs from display names or renumber them.
EXPANSIONS = (
    Expansion(102, "Acon", "PanOceania", "shock-army-of-acontecimento",
              "sectorials/panoceania/shock-army-of-acontecimento.md", NOV_ALT, "7.26329.478",
              "1b40da0046bc0a7fb8a12be1f25b50cc5fb9f709",
              ("ft-saa-01", "ft-saa-02", "ft-saa-03", "ft-saa-04")),
    Expansion(105, "Varuna", "PanOceania", "varuna-immediate-reaction-division",
              "sectorials/panoceania/varuna-immediate-reaction-division.md", BASE, "7.26246.158",
              "62f3ee78a01014b38dabe154310d583fd4524be4",
              ("ft-var-01", "ft-var-02", "ft-var-03", "ft-var-04")),
    Expansion(106, "WinterFor", "PanOceania", "svalarheima-s-winter-force",
              "sectorials/panoceania/svalarheima-s-winter-force.md", NOV, "7.26329.478",
              "de33c05de7ffb0340bf4ff5c919c563e791917d2",
              ("ft-swf-01", "ft-swf-02", "ft-swf-03", "ft-swf-04", "ft-swf-05")),
    Expansion(201, "VYuJing", "Yu Jing", "yu-jing",
              "sectorials/yu-jing/vanilla-yu-jing.md", NOV, "7.26329.478",
              "e8ed525e4d246a2019142c19803ed2ed063c7773", ("ft-01", "ft-02")),
    Expansion(202, "ISS", "Yu Jing", "imperial-service",
              "sectorials/yu-jing/imperial-service.md", NOV, "7.26329.478",
              "66e92c6cb5f812ce4311539b507d38f886a9a70e",
              ("ft-01", "ft-02", "ft-03", "ft-04", "ft-05", "ft-06")),
    Expansion(204, "IA", "Yu Jing", "invincible-army",
              "sectorials/yu-jing/invincible-army.md", NOV_ALT, "7.26329.478",
              "ec9799201085357cb534d021fc850db8d1dee133",
              ("zhanshi", "invincible", "shock", "forward")),
    Expansion(205, "WhiteBanner", "Yu Jing", "white-banner",
              "sectorials/yu-jing/white-banner.md", NOV, "7.26329.478",
              "0ecf2635c5ebc3ddcf4d6a6d75516fc52d0587a3",
              ("zhanshi", "white", "blue", "shaolin")),
    Expansion(301, "VAriadna", "Ariadna", "ariadna",
              "sectorials/ariadna/vanilla-ariadna.md", ARIADNA_BASE, "7.26246.158",
              "e2ed37e18817c9fb38aa2455c76e1e23d1ec318a", ("ft-01", "ft-02")),
    Expansion(303, "FRRM", "Ariadna", "force-de-reponse-rapide-merovingienne",
              "sectorials/ariadna/force-de-reponse-rapide-merovingienne.md", ARIADNA_BASE, "7.26246.158",
              "ca348cbb64daad294a3c9ee8ef874c0bc6f6e738",
              ("métros", "loup-garou", "frrm", "etb")),
    Expansion(304, "USAriadna", "Ariadna", "usariadna",
              "sectorials/ariadna/usariadna.md", NOV, "7.26329.479",
              "9fa1bf1ee73bfbced86080d80a7aeb2bf4350cc7",
              ("grunts", "usarf", "blackjack", "mavericks", "usamc")),
    Expansion(306, "Kosmoflot", "Ariadna", "kosmoflot",
              "sectorials/ariadna/kosmoflot.md", NOV, "7.26329.479",
              "8d12f218a9ebdae25913c4b09119c97c5d1b8ac2",
              ("rokots", "kosmoflot", "kosmosoldats", "chernobog", "varangian")),
    Expansion(401, "VHaqq", "Haqqislam", "haqqislam",
              "sectorials/haqqislam/haqqislam.md", NOV, "7.26329.479",
              "8fa73930e402854fe0710768af947322a371b95d", ("ft-01", "ft-02")),
    Expansion(402, "HB", "Haqqislam", "hassassin-bahram",
              "sectorials/haqqislam/hassassin-bahram.md", NOV, "7.26329.479",
              "9f61f33d9a972171f1816c362c361fdd1dd5ead9",
              ("ghulam", "hassassin", "shakush")),
    Expansion(403, "QapuKhalqi", "Haqqislam", "qapu-khalqi",
              "sectorials/haqqislam/qapu-khalqi.md", NOV, "7.26329.479",
              "924d59af93bbf5a6f47359c78c1a0632c7f50347",
              ("ghulam", "qapu", "zırhlı", "bekçileri", "druze")),
    Expansion(404, "Ramah", "Haqqislam", "ramah-taskforce",
              "sectorials/haqqislam/ramah-taskforce.md", NOV, "7.26329.523",
              "2ac90f8edce7e14c2e9808c000656ccf36b61782",
              ("ramah", "mukhtar", "janissaries", "mudrae")),
    Expansion(501, "VNomads", "Nomads", "nomads",
              "sectorials/nomads/nomads.md", NOV, "7.26329.479",
              "cb60deede4fa40561decd198272d5a37bc830b9f", ("ft-01", "ft-02")),
    Expansion(502, "Corregidor", "Nomads", "corregidor",
              "sectorials/nomads/corregidor.md", NOV, "7.26329.479",
              "ecfef9872b69be0591ea635331458c360ca17753",
              ("corregidor-surface", "geckos-surface", "surface-armored", "correctional",
               "corregidor-deepspace", "geckos-deepspace", "deepspace-armored")),
    Expansion(503, "Bakunin", "Nomads", "bakunin",
              "sectorials/nomads/bakunin.md", NOV, "7.26329.479",
              "70cc0def9cad55679c7cfa2d724786322df91d5c",
              ("moderators", "reverends", "observance", "riot", "taskmasters", "armored")),
    Expansion(504, "Tunguska", "Nomads", "tunguska",
              "sectorials/nomads/tunguska.md", NOV, "7.26329.479",
              "f072cb1a53b3b3b0f7c90d219a19531ed76fcdc7",
              ("securitate", "spetskorp", "hollow", "vatra", "bounty", "nayemnik")),
    Expansion(701, "VAleph", "ALEPH", "aleph",
              "sectorials/aleph/aleph.md", NOV, "7.26329.480",
              "c92b34d186d4b7bcef76b855eb1a965f89c6b7cc", ("ft-01", "ft-02")),
    Expansion(703, "OSS", "ALEPH", "operations-subsection",
              "sectorials/aleph/operations-subsection.md", NOV, "7.26329.480",
              "01ddb89501976aaaaecc9e4940a6681e3fb71ac0",
              ("ft-01", "ft-02", "ft-03", "ft-04", "ft-05", "ft-06"), source_slug="operations"),
    # 2026-12-12: second provisional batch, all November pins.
    Expansion(801, "Tohaa", "Tohaa", "tohaa",
              "sectorials/tohaa/tohaa.md", NOV, "7.26329.480",
              "09f32420d6b255219f08cad8163f3bf426086ece",
              ("triad", "reex-escorts", "chaksa")),
    Expansion(902, "Druze", "NA2", "druze",
              "sectorials/na2/druze.md", NOV, "7.26329.480",
              "a37d8d08b64694926f6a97ed9a55add48de5dd61",
              ("druze", "mechanized", "fast-attack")),
    Expansion(904, "Ikari", "NA2", "ikari",
              "sectorials/na2/ikari-company.md", NOV, "7.26329.480",
              "a462947016195ac634318e82357a5f4040895bb5",
              ("keisotsu", "wu-ming", "tanko", "druze", "mechanized", "krakot")),
    Expansion(905, "StarCo", "NA2", "starco-free-company-of-the-star",
              "sectorials/na2/starco-free-company-of-the-star.md", NOV, "7.26329.480",
              "45cfe8b367deeaf40e9c461d4d38ffad1ac48570",
              ("starco", "riot-grrls", "pmc", "armored", "outrage")),
    Expansion(908, "Dahshat", "NA2", "dahshat",
              "sectorials/na2/dahshat-company.md", NOV, "7.26329.480",
              "36a2167fdeef954695f00f126f8afa8690f47081",
              ("ghulam", "brawlers", "odalisques", "zuyong", "assault")),
    Expansion(1001, "VO12", "O-12", "o-12",
              "sectorials/o-12/o-12.md", NOV, "7.26329.480",
              "43573ff2e16b4bbcf2724a3a4f32236ffcaf3779",
              ("ft-01", "ft-02")),
    Expansion(1002, "Starmada", "O-12", "starmada",
              "sectorials/o-12/starmada.md", NOV, "7.26329.480",
              "6d87a8d9dc597c84b3b0a5429889f58433080af6",
              ("security", "nyokas", "betatroopers", "bronzes", "varangian", "road")),
    Expansion(1003, "TorchlightBrigade", "O-12", "torchlight-brigade",
              "sectorials/o-12/torchlight-brigade.md", NOV, "7.26329.480",
              "e71d52a347346ff3c3150991da13d9a20962e671",
              ("ft-01", "ft-02", "ft-03")),
    Expansion(1101, "VJSA", "JSA", "jsa",
              "sectorials/jsa/jsa.md", NOV, "7.26329.480",
              "1f186ba3d94183fc47a2a41f71774e98b8fa2a74",
              ("ft-01", "ft-02")),
    Expansion(1103, "Oban", "JSA", "oban",
              "sectorials/jsa/oban.md", NOV, "7.26329.480",
              "96048dc779da2430224f7b59e0a1e9796f197de5",
              ("keisotsu", "domaru", "oban", "banzai", "aragoto")),
    Expansion(101, "VPanO", "PanOceania", "panoceania",
              "sectorials/panoceania/panoceania.md", NOV, "7.26329.478",
              "53bac8c881cf7975fc23460ba1c786173db6fe17",
              ("ft-01", "ft-02")),
    Expansion(601, "VCA", "Combined Army", "combined-army",
              "sectorials/combined-army/vanilla-combined-army.md", NOV, "7.26329.479",
              "c499b64ed717ab7eba208b2ea07696989757436e",
              ("combined", "morat", "overdron")),
    Expansion(602, "Morat", "Combined Army", "morat",
              "sectorials/combined-army/morat-aggression-forces.md", NOV, "7.26329.479",
              "70d248ad334cf994dc1d41143f0d22065f2eb0ef",
              ("morat", "tarlok", "rodoks", "daturazi", "hungries", "armored")),
    Expansion(603, "Shasvastii", "Combined Army", "shasvastii",
              "sectorials/combined-army/shasvastii.md", NOV, "7.26329.479",
              "60c30d333633bc733f3069bee4a368d123da79a0",
              ("nox", "shock", "haiduks")),
    Expansion(604, "Onyx", "Combined Army", "onyx",
              "sectorials/combined-army/onyx.md", NOV, "7.26329.479",
              "de6dbb44b021e171b0b01e75b5c5aaac731a853b",
              ("unidrons", "onyx", "exrah", "rodoks", "xeodrons", "overdrons")),
    Expansion(605, "NextWave", "Combined Army", "next-wave",
              "sectorials/combined-army/next-wave.md", NOV, "7.26329.479",
              "751d0dbf88dd7efe748b07dc4289ff5fd4ec83b1",
              ("achilles", "shadow", "research", "harbingers", "dragon", "heavies", "control")),
    Expansion(1102, "Shindenbutai", "JSA", "shindenbutai",
              "sectorials/jsa/shindenbutai.md", NOV, "7.26329.480",
              "7718e7240b647d1d869effb93e084fdd9b67caca",
              ("senku", "bushi-tai", "sayo", "yamabushi", "mechazoid")),
)

EXPANSION_BY_PIN = {item.pin: item for item in EXPANSIONS}
EXPANSION_ARMY_IDS = frozenset(item.army_id for item in EXPANSIONS)
