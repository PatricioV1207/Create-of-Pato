"""Piezas de la Refinería de Vibranium (mod_refineria/). Las ocho del Tambor.

Escribe los modelos, los estados, los textos y el botín, y compila el mod igual que el del guardián (tools/jefe/compilar.py).
Las medidas van en píxeles: 16 son un bloque. En cada pieza, x es el largo, y el alto y z el fondo, con el frente hacia +z.
Uso: py tools/refineria/piezas.py   →   dist/pruebas/astralplus-refineria-<versión>.jar
Es una prueba: el jar no va en overlay/, así que no entra en el paquete de los jugadores."""
import json
import math
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path[:0] = [str(AQUI.parent), str(AQUI.parent / "jefe")]
import compilar as _jefe  # noqa: E402
import rutas  # noqa: E402
import pintar  # noqa: E402

VERSION = "0.6.0"
ID = "astralplus_refineria"
FUENTE = rutas.REPO / "mod_refineria"
JAR = rutas.REPO / f"dist/pruebas/astralplus-refineria-{VERSION}.jar"
# mide: bloques que ocupa; dibuja: la celda cuyo modelo es la pieza entera
PIEZAS = {"base_plate": {"mide": (1, 1, 1), "dibuja": (0, 0, 0), "textos": ("Placa de base de refinería", "Refinery Base Plate")},
          "port": {"mide": (2, 1, 1), "dibuja": (0, 0, 0), "textos": ("Ducto de refinería", "Refinery Port")},
          "control_desk": {"mide": (1, 1, 1), "dibuja": (0, 0, 0), "textos": ("Pupitre de control", "Refinery Control Desk")},
          "support": {"mide": (2, 1, 1), "dibuja": (0, 0, 0), "textos": ("Soporte de refinería", "Refinery Support")},
          "tank": {"mide": (2, 1, 1), "dibuja": (0, 0, 0), "textos": ("Depósito de refinería", "Refinery Tank")},
          "core_chamber": {"mide": (2, 3, 3), "dibuja": (0, 1, 1), "textos": ("Cámara del núcleo", "Core Chamber")},
          "drum_section": {"mide": (2, 3, 3), "dibuja": (0, 1, 1), "textos": ("Tramo del tambor", "Drum Section")},
          "end_cap": {"mide": (1, 3, 3), "dibuja": (0, 1, 1), "textos": ("Tapa del tambor", "Drum End Cap")}}
OBJETOS = {"impure_mineral": ("Mineral impuro", "Impure Mineral"),
           **{f"upgrade_tier_{i}": (f"Mejora de refinería, nivel {i}", f"Refinery Upgrade, Tier {i}") for i in (1, 2, 3)}}
BLOQUE = ("Bloque de lingote subatómico", "Subatomic Ingot Block")  # solo sirve de material
# El crafteo de cada pieza: filas en 3×3 y cuántas salen. Es la lámina que el grupo puso en su documento.
CRAFTEOS = {"base_plate": (("ppp", "psp", "ppp"), 24), "port": (("ppp", "fsf", "ppp"), 3), "control_desk": (("pop", "isi", "ppp"), 1),
            "support": (("ppp", " s ", "ppp"), 1), "tank": (("pvp", "vqv", "psp"), 1), "core_chamber": (("vvv", "vhv", "vsv"), 1),
            "drum_section": (("ppp", "sss", "ppp"), 3), "end_cap": (("ppp", "sbs", "ppp"), 2)}
MATERIALES = {"p": "ad_astra:calorite_plate", "s": f"{ID}:subatomic_block", "f": "create:fluid_tank", "o": "dbe:computer_terminal_steel", "i": "techreborn:industrial_circuit",
              "v": "create:framed_glass", "q": "techreborn:quantum_tank_unit", "h": "createendertransmission:chunk_loader", "b": "dbe:purple_gilded_boiler",
              "y": "yttr:yttrium_ingot", "d": "astralsignals:polyvinyl_sheet", "c": {"type": "forge:nbt", "item": "techreborn:cell", "nbt": {"fluid": "ad_astra:cryo_fuel"}},
              "a": "yttr:armor_plating", "m": "yttr:haemopal", "e": "astralsignals:shimmer_polyvinyl_sheet", "g": "yttr:promethium_glob",
              "t": "techreborn:data_storage_chip", "n": "ae2:singularity", "j": "astralsignals:yttric_polyvinyl_sheet", "w": "createastral:astral_singularity"}
MEJORAS = {1: ("pyp", "dcd", "pyp"), 2: ("ama", "ege", "ama"), 3: ("tnt", "jwj", "tnt")}  # las fotos del documento
LIQUIDOS = {"molten_refined_silicon": ("Silicio refinado fundido", "Molten Refined Silicon"), "molten_dormant_vibranium": ("Vibranium dormido fundido", "Molten Dormant Vibranium")}
MENU = {"title": ("Refinería de Vibranium", "Vibranium Refinery"), "missing": ("Falta: %s", "Missing: %s"), "missing_more": ("Falta: %s (+%s)", "Missing: %s (+%s)"),
        "state.1": ("Falta mineral impuro", "Needs impure mineral"), "state.2": ("Falta energía", "Needs energy"), "state.3": ("Sin sitio o con otro líquido", "Tank full or wrong fluid"),
        "state.4": ("Refinando, quedan %s", "Refining, %s left"), "energy": ("Energía: %s de %s E", "Energy: %s of %s E"), "use": ("Gasta %s E por tick al trabajar", "Uses %s E/t while working"),
        "piece.base_plate": ("placa de base", "base plate"), "piece.port": ("ducto", "port"), "piece.control_desk": ("pupitre", "control desk"), "piece.support": ("soporte", "support"),
        "piece.tank": ("depósito", "tank"), "piece.core_chamber": ("cámara del núcleo", "core chamber"), "piece.drum_section": ("tramo del tambor", "drum section"), "piece.end_cap": ("tapa del tambor", "end cap"),
        "empty": ("Vacío", "Empty"), "amount": ("%s mB de 16000 (%s pepitas)", "%s of 16000 mB (%s nuggets)"), "slot.0": ("Mineral impuro", "Impure mineral"), "slot.1": ("Mejora", "Upgrade"),
        "card.1.1": ("1,5 veces más rápida", "1.5x speed"), "card.1.2": ("25 % de duplicar el Vibranium", "25% chance to double Vibranium"),
        "card.2.1": ("2 veces más rápida", "2x speed"), "card.2.2": ("75 % de duplicar el Vibranium y al menos otro líquido", "75% chance to double Vibranium and at least one more fluid"),
        "card.3.1": ("4 veces más rápida, gasta más energía", "4x speed, uses more energy"), "card.3.2": ("Duplica los tres líquidos, 25 % de triplicar el Vibranium", "Doubles all three fluids, 25% chance to triple Vibranium")}
LADOS = ("south", "west", "north", "east")  # a cuántos cuartos de vuelta está el frente
CARAS = {"y": ("east", "west", "south", "north", "up", "down"), "x": ("up", "down", "south", "north", "east", "west")}


def ocho(eje, centro, radio, a, b, textura, tapas=None, ancho=16, v=(0, 16)):
    """Cilindro de 8 lados entre a y b: dos cajas rectas y las mismas giradas 45 grados.
    textura: una, o dos que se alternan (lados rectos y lados inclinados). ancho: píxeles de textura en cada lado.
    tapas: textura de los extremos y píxeles que mide (a uno por píxel de modelo, para no estirarlas)."""
    medio = radio * math.tan(math.pi / 8)
    rectos, girados = (textura, textura) if isinstance(textura, str) else textura
    c0, c1 = centro
    roce = .03  # los lados se pisan un pelo para que no se cuele la luz por las uniones
    cajas = []
    for k, (r0, r1, giro) in enumerate(((radio, medio, 0), (medio, radio, 0), (radio, medio, 45), (medio, radio, 45))):
        h = k * .02 if tapas else 0  # las tapas de las cuatro cajas no pueden quedar a la misma altura
        x0, x1 = (r0, r1 + roce) if r0 > r1 else (r0 + roce, r1)
        desde, hasta = (c0 - x0, a + h, c1 - x1), (c0 + x0, b - h, c1 + x1)
        if eje == "x":  # (alto, largo, fondo) → (largo, alto, fondo)
            desde, hasta = ((p[1], p[0], p[2]) for p in (desde, hasta))
        lisas, extremos = CARAS[eje][:4], CARAS[eje][4:]
        t = girados if giro else rectos
        caras = {}
        for c in (lisas[:2] if r0 > r1 else lisas[2:]):
            if eje == "y": caras[c] = {"uv": [0, v[0], ancho, v[1]], "texture": "#" + t}
            else:
                u = [0, min(b - a, 16)]
                caras[c] = {"uv": [u[0], v[0], u[1], v[1]], "texture": "#" + t}
        if tapas:
            m0, m1 = (r * 16 / tapas[1] for r in (r0, r1))
            for c in extremos:
                uv = [8 - m0, 8 - m1, 8 + m0, 8 + m1] if eje == "y" else [8 - m1, 8 - m0, 8 + m1, 8 + m0]
                caras[c] = {"uv": [round(q, 3) for q in uv], "texture": "#" + tapas[0]}
        caja = {"from": [round(q, 3) for q in desde], "to": [round(q, 3) for q in hasta], "faces": caras}
        if giro:
            caja["rotation"] = {"origin": [round((p + q) / 2, 3) for p, q in zip(desde, hasta)], "axis": eje, "angle": 45}
        cajas.append(caja)
    return cajas


def hueco(centro, radio, a, b, texturas_, ancho, v):
    """Las 8 paredes de un cilindro vistas desde dentro, para que por la ventana se vea el fondo y no el paisaje."""
    c0, c1 = centro
    m = radio * math.tan(math.pi / 8) + .03
    s = []
    for giro, t in ((0, texturas_[0]), (45, texturas_[1])):
        for cara, desde, hasta in (("west", (radio, -m), (radio + .2, m)), ("east", (-radio - .2, -m), (-radio, m)), ("north", (-m, radio), (m, radio + .2)), ("south", (-m, -radio - .2), (m, -radio))):
            e = {"from": [round(c0 + desde[0], 3), a, round(c1 + desde[1], 3)], "to": [round(c0 + hasta[0], 3), b, round(c1 + hasta[1], 3)],
                 "faces": {cara: {"uv": [0, v[0], ancho, v[1]], "texture": "#" + t}}}
            if giro:
                e["rotation"] = {"origin": [c0, 8, c1], "axis": "y", "angle": giro}
            s.append(e)
    return s


def deposito():
    """Vacío: el líquido lo dibuja DepositoDibujo.java con el que tenga dentro de verdad."""
    c, r = (16, 8), 5 / math.tan(math.pi / 8)
    return (ocho("y", c, r, 1, 15, ("lado", "ventana"), None, 10, (1, 15)) + hueco(c, r - .5, 1, 15, ("dentro", "dentro_ventana"), 10, (1, 15))
            + ocho("y", c, r + 1.1, 0, 3, "aro", ("tapa", 32), 11, (0, 3)) + ocho("y", c, r + 1.1, 13, 16, "aro", ("tapa", 32), 11, (0, 3)))


def modulo(cuerpo):
    """Lo común a la cámara y a los tramos: el asiento de abajo y medio aro en cada punta."""
    c, r = (8, 8), 8 / math.tan(math.pi / 8)  # con lados de 16 píxeles justos
    s = cuerpo(c, r) + ocho("y", (16, 8), 5 / math.tan(math.pi / 8), -16, -11, "cuello", ("asiento", 32), 10, (3, 8))  # se apoya en la pieza de abajo, que mide un bloque justo
    for a, b in ((0, 1.6), (30.4, 32)):
        for e in ocho("x", c, r + 1.44, a, b, "aro", ("tapa", 64)):
            for f, q in e["faces"].items():
                if f not in ("east", "west"):  # el aro es una franja a lo ancho: se gira para que rodee el tambor
                    q.update(uv=[0, 0, 16, 3], rotation=90)
            s.append(e)
    return s


def tramo():
    return modulo(lambda c, r: ocho("x", c, r, 0, 16, "cuerpo") + ocho("x", c, r, 16, 32, "cuerpo"))


def camara():
    """El cristal del centro no va aquí: gira, y lo dibuja NucleoDibujo.java."""
    def cuerpo(c, r):
        s = []
        m = r * math.tan(math.pi / 8)
        for a in (0, 16):
            s += ocho("x", c, r, a, a + 16, "cristal")
            for giro in (0, 45):  # las barras del fondo, vistas a través del vidrio
                for cara, y, z in (("down", (r - .2, r), (-m, m)), ("up", (-r, .2 - r), (-m, m)), ("north", (-m, m), (r - .2, r)), ("south", (-m, m), (-r, .2 - r))):
                    e = {"from": [a, round(8 + y[0], 3), round(8 + z[0], 3)], "to": [a + 16, round(8 + y[1], 3), round(8 + z[1], 3)], "faces": {cara: {"uv": [0, 0, 16, 16], "texture": "#dentro"}}}
                    if giro:
                        e["rotation"] = {"origin": [a + 8, 8, 8], "axis": "x", "angle": 45}
                    s.append(e)
        for a, b, q, t in ((1.6, 3.84, 9.6, "disco"), (3.84, 6.08, 6.72, "punta"), (25.92, 28.16, 6.72, "punta"), (28.16, 30.4, 9.6, "disco")):  # los emisores
            w = q * math.tan(math.pi / 8)
            s += ocho("x", c, q, a, b, "metal", (t, 32), v=(round(8 - w, 3), round(8 + w, 3)))
        return s
    return modulo(cuerpo)


def tapa():
    """Tres discos cada vez más pequeños. El tambor queda hacia -x."""
    s = []
    for a, b, r, t, px in ((0, 2.56, 19.31, "grande", 64), (2.56, 5.12, 15.83, "media", 64), (5.12, 7.36, 11.97, "chica", 32)):
        w = r * math.tan(math.pi / 8)
        s += ocho("x", (8, 8), r, a, b, "cuerpo", (t, px), v=(round(8 - w, 3), round(8 + w, 3)))
    return s


def soporte():
    s = []
    for a, b, r, lado, v, ancho, t in ((0, 2.2, 12.07, "disco", 5, 10, "ancha"), (2.2, 4.8, 9.66, "disco", 5, 8, "media"), (4.8, 11.2, 7.24, "columna", 4, 6, "media"),
                                       (11.2, 13.8, 9.66, "disco", 5, 8, "media"), (13.8, 16, 12.07, "disco", 5, 10, "ancha")):
        s += ocho("y", (16, 8), r, a, b, lado, (t, 32), ancho, (v, round(v + b - a, 3)))
    return s


def cara(textura, *uv, **mas):
    return {"uv": list(uv), "texture": "#" + textura, **mas}


def placa():
    lados = {c: cara("lado", 0, 0, 16, 16, cullface=c) for c in ("north", "south", "east", "west")}
    return [{"from": [0, 0, 0], "to": [16, 16, 16], "faces": {**lados, "up": cara("arriba", 0, 0, 16, 16, cullface="up"), "down": cara("arriba", 0, 0, 16, 16, cullface="down")}}]


def ducto():
    """El color del aro lo pone AroDibujo.java, con el líquido que haya."""
    s = []
    for x in (0, 16):
        f = {"up": cara("arriba", 0, 0, 16, 16), "down": cara("arriba", 0, 0, 16, 16), "north": cara("lado", 0, 0, 16, 16), "south": cara("lado", 0, 0, 16, 16)}
        f["west" if x == 0 else "east"] = cara("lado", 0, 0, 16, 16)
        s.append({"from": [x, 0, 0], "to": [x + 16, 16, 16], "faces": f})
    s.append({"from": [8, 0, 16], "to": [24, 16, 16.6], "faces": {"south": cara("boca", 0, 0, 16, 16)}})
    return s


def pupitre():
    """Frente de 5 píxeles, fondo de 16 y, entre los dos, la pantalla inclinada a 45 grados."""
    return [{"from": [0, 0, 0], "to": [16, 5, 16], "faces": {"south": cara("ranura", 0, 11, 16, 16), "north": cara("detras", 0, 11, 16, 16), "down": cara("arriba", 0, 0, 16, 16),
                                                            "east": cara("costado", 0, 11, 16, 16), "west": cara("costado", 16, 11, 0, 16)}},
            {"from": [0, 5, 0], "to": [16, 16, 5], "faces": {"north": cara("detras", 0, 0, 16, 11), "up": cara("arriba", 0, 0, 16, 5),
                                                            "east": cara("costado", 11, 0, 16, 11), "west": cara("costado", 16, 0, 11, 11)}},
            {"from": [.02, 4.465, .222], "to": [15.98, 11.535, 15.778], "rotation": {"origin": [8, 8, 8], "axis": "x", "angle": 45},
             "faces": {"up": cara("pantalla", 0, 0, 16, 16), "east": cara("frente", .2, 4, 15.8, 11), "west": cara("frente", .2, 4, 15.8, 11)}},
            {"from": [.02, 5, 5], "to": [15.98, 6, 6], "faces": {"east": cara("frente", 7, 7, 8, 8), "west": cara("frente", 7, 7, 8, 8)}}]


def gema():
    """El cristal en el icono de la cámara: escalonado, porque ahí no lo dibuja el programa."""
    s = []
    for d, r in ((8, 2.4), (5.4, 5), (2.8, 7.6)):
        w = r * math.tan(math.pi / 8)
        s += ocho("x", (8, 8), r, 16 - d, 16 + d, "nucleo", ("nucleo_punta", 16), v=(round(8 - w, 3), round(8 + w, 3)))
    for e in s:
        for q in e["faces"].values():  # la textura solo ocupa 8 píxeles de ancho
            q["uv"] = [round(u / 2, 3) if i % 2 == 0 else u for i, u in enumerate(q["uv"])]
    return s


_AROS = {"aro": "aro", "tapa": "tapa_tambor", "cuello": "deposito_lado", "asiento": "tapa_deposito"}
FORMAS = {"base_plate": (placa, {"lado": "placa_lado", "arriba": "placa_arriba"}),
          "port": (ducto, {"lado": "placa_lado", "arriba": "placa_arriba", "boca": "ducto"}),
          "control_desk": (pupitre, {"frente": "cuerpo_lado", "ranura": "pupitre_ranura_0", "detras": "placa_lado", "arriba": "placa_arriba", "costado": "pupitre_lado", "pantalla": "pupitre_pantalla"}),
          "support": (soporte, {"disco": "soporte", "columna": "columna", "ancha": "tapa_deposito", "media": "tapa_10"}),
          "tank": (deposito, {"lado": "deposito_lado", "ventana": "deposito_ventana", "dentro": "interior_lado", "dentro_ventana": "interior_ventana", "aro": "aro", "tapa": "tapa_deposito"}),
          "core_chamber": (camara, {"cristal": "cristal", "dentro": "interior_cristal", "metal": "cuerpo_lado", "disco": "tapa_10", "punta": "tapa_7", **_AROS}),
          "drum_section": (tramo, {"cuerpo": "cuerpo_lado", **_AROS}),
          "end_cap": (tapa, {"cuerpo": "cuerpo_lado", "grande": "tapa_19", "media": "tapa_16", "chica": "tapa_12"})}


def _guardar(ruta: Path, datos) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")


def celdas(mide):
    """En el mismo orden que Pieza.java: primero el largo, luego el alto y luego el fondo."""
    return [(i, j, l) for l in range(mide[2]) for j in range(mide[1]) for i in range(mide[0])]


def recursos() -> None:
    pintar.guardar(FUENTE / f"recursos/assets/{ID}/textures/block")
    a, d = FUENTE / f"recursos/assets/{ID}", FUENTE / "recursos/data"
    for n, p in PIEZAS.items():
        forma, tex = FORMAS[n]
        tx = {k: f"{ID}:block/{t}" for k, t in tex.items()}
        tx["particle"] = f"{ID}:block/cuerpo_lado"
        _guardar(a / f"models/block/{n}.json", {"ambientocclusion": False, "textures": tx, "elements": forma()})
        # En la mano y en el inventario, la pieza va centrada en su casilla y encogida
        mide = p["mide"]
        cajas = forma() + (gema() if n == "core_chamber" else [])
        medio = 3.7 if n == "end_cap" else 8 * mide[0]
        for e in cajas:
            for q in (e["from"], e["to"], *([e["rotation"]["origin"]] if "rotation" in e else [])):
                q[0] = round(q[0] + 8 - medio, 3)
            for c in e["faces"].values():
                c.pop("cullface", None)
        k = {"port": .44, "end_cap": .37}.get(n, {1: .625, 2: .5, 3: .29}[max(mide)])
        giro = [30, -50, 0] if n == "end_cap" else [30, 35, 0]  # la tapa enseña la cara de fuera
        ti = {**tx, "nucleo": f"{ID}:block/nucleo", "nucleo_punta": f"{ID}:block/nucleo"} if n == "core_chamber" else tx
        vista = lambda giro, e, t=(0, 0, 0): {"rotation": giro, "translation": list(t), "scale": [round(e, 3)] * 3}
        _guardar(a / f"models/item/{n}.json", {"textures": ti, "elements": cajas, "gui_light": "side", "display": {
            "gui": vista(giro, k), "ground": vista([0, 0, 0], k * .5, (0, 3, 0)), "fixed": vista([0, 0, 0], k),
            "thirdperson_righthand": vista([75, 45, 0], k * .6, (0, 2.5, 0)), "firstperson_righthand": vista([0, 45, 0], k * .65), "firstperson_lefthand": vista([0, 225, 0], k * .65)}})
        estados = {}
        for giro, lado in enumerate(LADOS):
            for i, celda in enumerate(celdas(mide)):
                clave = f"facing={lado}" + (f",part={i}" if len(celdas(mide)) > 1 else "")
                estados[clave] = {"model": f"{ID}:block/{n}", **({"y": 90 * giro} if giro else {})} if celda == p["dibuja"] else {"model": f"{ID}:block/empty"}
        if n == "control_desk":  # con cada tarjeta metida en la ranura
            for i in (1, 2, 3):
                _guardar(a / f"models/block/{n}_{i}.json", {"parent": f"{ID}:block/{n}", "textures": {"ranura": f"{ID}:block/pupitre_ranura_{i}"}})
            estados = {f"card={i},{k}": {**v, "model": v["model"] + (f"_{i}" if i else "")} for i in range(4) for k, v in estados.items()}
        if n == "base_plate":  # igual por los cuatro lados
            estados = {"": {"model": f"{ID}:block/{n}"}}
        _guardar(a / f"blockstates/{n}.json", {"variants": estados})
    for n, (filas, salen) in {**CRAFTEOS, **{f"upgrade_tier_{i}": (f, 1) for i, f in MEJORAS.items()}}.items():
        clave = {c: m if isinstance(m := MATERIALES[c], dict) else {"item": m} for c in sorted(set("".join(filas)) - {" "})}
        _guardar(d / f"{ID}/recipes/{n}.json", {"type": "create:mechanical_crafting", "pattern": list(filas), "key": clave,
                                                "result": {"item": f"{ID}:{n}", "count": salen}, "acceptMirrored": False})
    n = "subatomic_block"
    _guardar(a / f"models/block/{n}.json", {"parent": "minecraft:block/cube_bottom_top", "textures": {c: f"{ID}:block/{n}_{c}" for c in ("side", "top", "bottom")}})
    _guardar(a / f"models/item/{n}.json", {"parent": f"{ID}:block/{n}"})
    _guardar(a / f"blockstates/{n}.json", {"variants": {"": {"model": f"{ID}:block/{n}"}}})
    lingote = {"item": "createastral:subatomic_ingot"}
    _guardar(d / f"{ID}/recipes/{n}.json", {"type": "minecraft:crafting_shaped", "pattern": ["II", "II"], "key": {"I": lingote}, "result": {"item": f"{ID}:{n}"}})
    _guardar(d / f"{ID}/recipes/subatomic_ingot_from_block.json", {"type": "minecraft:crafting_shapeless", "ingredients": [{"item": f"{ID}:{n}"}], "result": {**lingote, "count": 4}})
    for n in (*PIEZAS, "subatomic_block"):
        _guardar(d / f"{ID}/loot_tables/blocks/{n}.json", {"type": "minecraft:block", "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": f"{ID}:{n}"}],
                                                           "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    _guardar(a / "models/block/empty.json", {"textures": {"particle": f"{ID}:block/cuerpo_lado"}})
    for n in (*OBJETOS, *(f"{q}_bucket" for q in LIQUIDOS)):
        _guardar(a / f"models/item/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{ID}:item/{n}"}})
    for n in LIQUIDOS:
        _guardar(a / f"models/block/{n}.json", {"textures": {"particle": f"{ID}:block/{n}_still"}})
        _guardar(a / f"blockstates/{n}.json", {"variants": {"": {"model": f"{ID}:block/{n}"}}})
    for i, idioma in enumerate(("es_es", "en_us")):
        _guardar(a / f"lang/{idioma}.json", {**{f"block.{ID}.{n}": p["textos"][i] for n, p in PIEZAS.items()}, f"block.{ID}.subatomic_block": BLOQUE[i], **{f"item.{ID}.{n}": t[i] for n, t in OBJETOS.items()},
                                             **{f"block.{ID}.{n}": t[i] for n, t in LIQUIDOS.items()}, **{f"item.{ID}.{n}_bucket": (f"Cubo de {t[0][0].lower()}{t[0][1:]}", f"{t[1]} Bucket")[i] for n, t in LIQUIDOS.items()},
                                             **{f"gui.{ID}.{n}": t[i] for n, t in MENU.items()}})
    todas = {"replace": False, "values": [f"{ID}:{n}" for n in PIEZAS]}
    # Las texturas que ya no usa ningún modelo sobran en el mod
    usadas = {"ducto_aro", *(f"nucleo_{i}" for i in (1, 2, 3)), *(f"{n}_flow" for n in LIQUIDOS)} | {t.split("/")[-1] for f in (a / "models").rglob("*.json") for t in json.loads(f.read_text(encoding="utf-8")).get("textures", {}).values()}
    for f in (a / "textures/block").glob("*.png"):
        if f.stem not in usadas:
            raise SystemExit(f"{f.name} no la usa ningún modelo")
    _guardar(d / "minecraft/tags/blocks/mineable/pickaxe.json", {**todas, "values": [*todas["values"], f"{ID}:subatomic_block"]})
    _guardar(d / "create/tags/blocks/non_movable.json", todas)  # las máquinas de Create no deben partirlas
    _guardar(FUENTE / "recursos/fabric.mod.json", {
        "schemaVersion": 1, "id": ID, "version": VERSION, "name": "Create: Astral Plus - Vibranium Refinery",
        "description": "Pieces of the Vibranium Refinery. / Piezas de la Refinería de Vibranium.", "authors": ["Create: Astral Plus"], "environment": "*",
        "entrypoints": {"main": ["astralplus.refineria.RefineriaMod"], "client": ["astralplus.refineria.RefineriaCliente"]},
        "depends": {"fabricloader": ">=0.14.0", "minecraft": "1.18.2", "fabric": "*", "team_reborn_energy": "*"}})


def energia(legible=True) -> Path:
    """La biblioteca de energía de TechReborn, que ya viene dentro de sus mods. legible: con los nombres para compilar."""
    suya = sorted(p for p in _jefe.mod_rei.classpath() if p.name.startswith("team_reborn_energy-"))[-1]
    f = _jefe.CACHE / "energia.jar"
    if legible and not f.exists():
        _jefe.traducir("intermediary", "named", f, "-", suya)
    return f if legible else suya


def compilar(destino: Path = JAR) -> Path:
    antes = _jefe.FUENTE
    _jefe.FUENTE = FUENTE
    try:
        return _jefe.compilar(destino, [energia()])
    finally:
        _jefe.FUENTE = antes


if __name__ == "__main__":
    recursos()
    print(compilar())
