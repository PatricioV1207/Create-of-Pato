"""Materiales y crafteos del Vibranium Suit: texturas, modelos y recetas del mod del traje.   py tools/traje/objetos.py

Los dibujos son los del documento del grupo, casilla por casilla (fuente/traje_dibujos.json). Los objetos a medio hacer que
el grupo no dibujó salen de recolorear los suyos."""
import json
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parent.parent.parent
DIBUJOS = json.loads((RAIZ / "fuente/traje_dibujos.json").read_text(encoding="utf-8"))
REC = RAIZ / "mod_traje/recursos"
A, R, ID = REC / "assets/astralplus_traje", REC / "data/astralplus_traje/recipes", "astralplus_traje"
NOMBRES = ("dormant_vibranium_ingot", "incomplete_vibranium_ingot", "resonant_vibranium_ingot", "unstable_vibranium_ingot", "vibranium_ingot", "incomplete_vibranium_plate", "vibranium_plate",
           "vibranium_tank", "incomplete_vibranium_engine", "vibranium_engine", "incomplete_quantum_circuit", "quantum_circuit")
TIEMBLA = [(0, 0), (1, 0), (0, 1), (1, 1), (0, 0), (0, 1), (1, 0), (0, 0)]  # el lingote vibra: cada cuadro, un paso


def dibujo(n: str) -> np.ndarray:
    filas = DIBUJOS[n]
    a, w, h = np.zeros((16, 16, 4), np.uint8), len(filas[0]) // 6, len(filas)
    x0, y0 = (16 - w) // 2, (16 - h) // 2
    for j, f in enumerate(filas):
        for i in range(w):
            c = f[i * 6:i * 6 + 6]
            if c != "......":
                a[y0 + j, x0 + i] = (*bytes.fromhex(c), 255)
    return a


def apagado(a: np.ndarray, cuanto: float, luz: float) -> np.ndarray:
    """Quita color (cuanto: 0 nada, 1 gris) y luz."""
    b, c = a.copy(), a[..., :3].astype(float)
    gris = (c @ (.3, .45, .25))[..., None]
    b[..., :3] = np.clip((c * (1 - cuanto) + gris * cuanto) * luz, 0, 255).round()
    return b


def tenido(a: np.ndarray, *colores) -> np.ndarray:
    """El mismo dibujo con otra gama: del más oscuro al más claro, pasa por esos colores."""
    b, luz = a.copy(), a[..., :3].max(2).astype(float)
    luz = (luz - luz[a[..., 3] > 0].min()) / np.ptp(luz[a[..., 3] > 0])
    b[..., :3] = np.stack([np.interp(luz, np.linspace(0, 1, len(colores)), [c[i] for c in colores]) for i in range(3)], -1).round()
    return b


def al_rojo(a: np.ndarray, calor: float) -> np.ndarray:
    """El lingote inestable: metal casi negro con las aristas al rojo; con más calor (0 a 1), más brilla."""
    return tenido(a, (38, 6, 14), (96 + 70 * calor, 14 + 16 * calor, 18), (200 + 55 * calor, 60 + 60 * calor, 20), (255, 190 + 50 * calor, 90 + 90 * calor))


def imagen(n: str) -> Image.Image:
    if n in ("vibranium_ingot", "unstable_vibranium_ingot"):
        a = dibujo("vibranium_ingot")
        cuadros = [al_rojo(apagado(a, 1, 1), (1 + np.sin(i * np.pi / 4)) / 2) for i in range(len(TIEMBLA))] if n.startswith("unstable") else [a] * len(TIEMBLA)
        return Image.fromarray(np.concatenate([np.roll(q, (dy, dx), (0, 1)) for q, (dx, dy) in zip(cuadros, TIEMBLA)]))
    if n in DIBUJOS:
        return Image.fromarray(dibujo(n))
    return Image.fromarray({"dormant_vibranium_ingot": lambda: apagado(dibujo("vibranium_ingot"), 1, .85),
                            "incomplete_vibranium_ingot": lambda: apagado(dibujo("vibranium_ingot"), .55, .9),
                            "resonant_vibranium_ingot": lambda: tenido(apagado(dibujo("vibranium_ingot"), 1, 1), (28, 22, 34), (88, 74, 104), (168, 120, 200), (250, 214, 255)),
                            "incomplete_vibranium_plate": lambda: apagado(dibujo("vibranium_plate"), .55, .8),
                            "incomplete_quantum_circuit": lambda: apagado(dibujo("quantum_circuit"), .6, .7)}[n]())


def mio(n: str) -> dict:
    return {"item": f"{ID}:{n}"}


def recetas() -> dict:
    L, P, C, T, M = (mio(n) for n in ("vibranium_ingot", "vibranium_plate", "quantum_circuit", "vibranium_tank", "vibranium_engine"))
    claves = {"L": L, "P": P, "C": C, "T": T, "M": M, "N": {"item": "createastral:navigation_mechanism"}}
    r = {}
    for n, filas in {"vibranium_helmet": ["L P L", " PCP ", " L L "],
                     "vibranium_chestplate": [" L L ", "LPNPL", "LTCTL", " PMP ", "L L L"],
                     "vibranium_leggings": ["L PPP L", "  P P  ", " LC CL ", "  L L  "],
                     "vibranium_boots": ["L     L", "  P P  ", "  C C  ", " LL LL "]}.items():
        r[n] = {"type": "create:mechanical_crafting", "pattern": filas, "key": {k: v for k, v in claves.items() if k in "".join(filas)},
                "result": mio(n), "acceptMirrored": True}
    r["vibranium_tank"] = {"type": "minecraft:crafting_shaped", "pattern": [" P ", "PTP", " P "], "key": {"P": P, "T": {"item": "ad_astra:calorite_tank"}},
                           "result": mio("vibranium_tank")}

    def cadena(n, inicio, vueltas, pasos, medio=None):
        m = mio(medio or f"incomplete_{n}")
        tipo = {"item": "deploying", "fluid": "filling"}
        r[n] = {"type": "create:sequenced_assembly", "ingredient": inicio, "transitionalItem": m, "loops": vueltas, "results": [mio(n)],
                "sequence": [{"type": "create:" + (tipo[next(iter(p))] if p else "pressing"), "ingredients": [m, p] if p else [m], "results": [m]} for p in pasos]}
    prensa = None
    # Despertar el Vibranium: 10 amatistas, 100 golpes y, ya inestable, 100 cubos de agua (81000 es un cubo). El tiempo lo lleva Despertar.java
    cadena("resonant_vibranium_ingot", mio("dormant_vibranium_ingot"), 10, [{"item": "minecraft:amethyst_shard"}], "incomplete_vibranium_ingot")
    cadena("unstable_vibranium_ingot", mio("resonant_vibranium_ingot"), 100, [prensa], "incomplete_vibranium_ingot")
    cadena("vibranium_ingot", mio("unstable_vibranium_ingot"), 100, [{"fluid": "minecraft:water", "nbt": {}, "amount": 81000}], "unstable_vibranium_ingot")
    cadena("vibranium_plate", L, 50, [prensa])
    cadena("vibranium_engine", {"item": "ad_astra:calorite_engine"}, 4, [P, C, L, P, prensa])
    cadena("quantum_circuit", {"item": "techreborn:industrial_circuit"}, 3,
           [{"fluid": "astralplus_refineria:molten_refined_silicon", "nbt": {}, "amount": 4050}, {"item": "createastral:subatomic_ingot"}, {"item": "createastral:pure_star_shard"}, prensa])
    r["quantum_circuit"]["fabric:load_conditions"] = [{"condition": "fabric:all_mods_loaded", "values": ["astralplus_refineria"]}]
    for n in ("multi", "single"):
        r[f"casting/dormant_vibranium_ingot_{n}_use"] = {
            "type": "tconstruct:casting_table", "fluid": {"name": "astralplus_refineria:molten_dormant_vibranium", "amount": 9000},
            "result": f"{ID}:dormant_vibranium_ingot", "cooling_time": 65, "cast": {"tag": f"tconstruct:casts/{n}_use/ingot"},
            **({"cast_consumed": True} if n == "single" else {}),
            "fabric:load_conditions": [{"condition": "fabric:all_mods_loaded", "values": ["astralplus_refineria", "tconstruct"]}]}
    return r


def guarda(f: Path, d) -> None:
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")


def main() -> None:
    for n in NOMBRES:
        im = imagen(n)
        im.save(A / f"textures/item/{n}.png")
        if im.height > 16:
            guarda(A / f"textures/item/{n}.png.mcmeta", {"animation": {"frametime": 2}})
        guarda(A / f"models/item/{n}.json", {"parent": "minecraft:item/generated", "textures": {"layer0": f"{ID}:item/{n}"}})
    for n, r in recetas().items():
        guarda(R / f"{n}.json", r)


if __name__ == "__main__":
    main()
