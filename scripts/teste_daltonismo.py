"""
Teste da paleta do painel para daltonismo, por simulação.

Simula como as cores de lib/estilo.py são vistas com protanopia, deuteranopia e tritanopia (matrizes de
Machado, Oliveira e Fernandes, 2009, severidade máxima, aplicadas em RGB linear) e mede a diferença
entre cada par de cores pela fórmula CIEDE2000 (ΔE00). Também mede o contraste de cada cor com o fundo
do painel (razão de contraste da WCAG 2.1; para elementos gráficos, o mínimo recomendado é 3:1).

Critério usado: ΔE00 ≥ 10 entre cores da mesma paleta categórica = pares distinguíveis com folga;
entre 5 e 10 = distinguíveis com atenção (o painel nunca depende só da cor: há rótulos diretos e legenda);
abaixo de 5 = confundíveis.

Uso: python scripts/teste_daltonismo.py   (grava scripts/resultados_daltonismo.csv)
"""
from __future__ import annotations

import itertools
import math
import os
import re
import sys

import numpy as np
import pandas as pd

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MACHADO = {
    "protanopia": [[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]],
    "deuteranopia": [[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]],
    "tritanopia": [[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]],
}


def paleta() -> dict:
    """Lê as constantes de cor de lib/estilo.py sem importar o Streamlit."""
    txt = open(os.path.join(RAIZ, "lib", "estilo.py"), encoding="utf-8").read()
    ns = {}
    for nome in ("SUPERFICIE", "CATEGORICA", "DIVERGENTE_POS", "DIVERGENTE_NEG", "NEUTRO"):
        m = re.search(rf"^{nome}\s*=\s*(.+)$", txt, re.M)
        ns[nome] = eval(m.group(1).split("#  ")[0].split("  #")[0])
    return ns


def hex_rgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255.0


def lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def delin(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


def simula(rgb: np.ndarray, tipo: str | None) -> np.ndarray:
    if tipo is None:
        return rgb
    return delin(np.array(MACHADO[tipo]) @ lin(rgb))


def lab(rgb: np.ndarray) -> np.ndarray:
    m = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750], [0.0193339, 0.1191920, 0.9503041]])
    xyz = m @ lin(rgb) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.array([116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2])])


def de2000(l1, l2) -> float:
    L1, a1, b1 = l1
    L2, a2, b2 = l2
    C1, C2 = math.hypot(a1, b1), math.hypot(a2, b2)
    Cm = (C1 + C2) / 2
    G = 0.5 * (1 - math.sqrt(Cm ** 7 / (Cm ** 7 + 25 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360
    h2p = math.degrees(math.atan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    dh = h2p - h1p
    if C1p * C2p == 0:
        dh = 0
    elif dh > 180:
        dh -= 360
    elif dh < -180:
        dh += 360
    dHp = 2 * math.sqrt(C1p * C2p) * math.sin(math.radians(dh / 2))
    Lm, Cmp = (L1 + L2) / 2, (C1p + C2p) / 2
    if C1p * C2p == 0:
        hm = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hm = (h1p + h2p) / 2
    else:
        hm = (h1p + h2p + 360) / 2 if h1p + h2p < 360 else (h1p + h2p - 360) / 2
    T = (1 - 0.17 * math.cos(math.radians(hm - 30)) + 0.24 * math.cos(math.radians(2 * hm))
         + 0.32 * math.cos(math.radians(3 * hm + 6)) - 0.20 * math.cos(math.radians(4 * hm - 63)))
    dtheta = 30 * math.exp(-(((hm - 275) / 25) ** 2))
    Rc = 2 * math.sqrt(Cmp ** 7 / (Cmp ** 7 + 25 ** 7))
    Sl = 1 + 0.015 * (Lm - 50) ** 2 / math.sqrt(20 + (Lm - 50) ** 2)
    Sc, Sh = 1 + 0.045 * Cmp, 1 + 0.015 * Cmp * T
    Rt = -math.sin(math.radians(2 * dtheta)) * Rc
    return math.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))


def contraste(c1: np.ndarray, c2: np.ndarray) -> float:
    lum = lambda c: float(np.array([0.2126, 0.7152, 0.0722]) @ lin(c))
    a, b = sorted([lum(c1), lum(c2)], reverse=True)
    return (a + 0.05) / (b + 0.05)


def main() -> None:
    p = paleta()
    cores = {f"cat{i + 1} {h}": h for i, h in enumerate(p["CATEGORICA"])}
    pares = list(itertools.combinations(cores, 2)) + [("alta " + p["DIVERGENTE_POS"], "queda " + p["DIVERGENTE_NEG"])]
    todas = dict(cores, **{"alta " + p["DIVERGENTE_POS"]: p["DIVERGENTE_POS"], "queda " + p["DIVERGENTE_NEG"]: p["DIVERGENTE_NEG"]})
    linhas = []
    for visao in (None, "protanopia", "deuteranopia", "tritanopia"):
        for a, b in pares:
            la, lb = lab(simula(hex_rgb(todas[a]), visao)), lab(simula(hex_rgb(todas[b]), visao))
            linhas.append(dict(visao=visao or "típica", cor_1=a, cor_2=b, delta_e00=round(de2000(la, lb), 1)))
    r = pd.DataFrame(linhas)
    r["avaliacao"] = pd.cut(r["delta_e00"], [-1, 5, 10, 1e9], labels=["confundível", "atenção", "distinguível"])
    fundo = hex_rgb(p["SUPERFICIE"])
    cont = pd.DataFrame([dict(cor=k, contraste_fundo=round(contraste(hex_rgb(v), fundo), 2)) for k, v in todas.items()])
    r.to_csv(os.path.join(RAIZ, "scripts", "resultados_daltonismo.csv"), index=False, encoding="utf-8")
    cont.to_csv(os.path.join(RAIZ, "scripts", "resultados_contraste.csv"), index=False, encoding="utf-8")
    resumo = r.groupby("visao", sort=False).agg(menor_delta_e00=("delta_e00", "min"),
                                                 pares_confundiveis=("avaliacao", lambda s: int((s == "confundível").sum())),
                                                 pares_atencao=("avaliacao", lambda s: int((s == "atenção").sum())),
                                                 pares=("avaliacao", "size"))
    print(resumo.to_string())
    print("\nPares abaixo de ΔE00 = 10:")
    print(r[r["delta_e00"] < 10].sort_values(["visao", "delta_e00"]).to_string(index=False))
    print("\nContraste com o fundo (mínimo 3:1 para elementos gráficos):")
    print(cont.to_string(index=False))
    sys.exit(0)


if __name__ == "__main__":
    main()
