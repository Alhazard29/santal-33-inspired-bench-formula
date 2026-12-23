#!/usr/bin/env python3
"""Santal 33-inspired bench formula -> /output/entry.txt.

An original inspired-by recipe (not Le Labo's proprietary formula) for a
10.00 g concentrate. Every amount is grams on a 0.01 g scale; the potent
materials are the pre-dilutions a home perfumer would buy and weigh, so
nothing here asks for a fraction of a drop. The card is assembled from
the table below and checked before it is written: section subtotals, the
10.00 g grand total, the 20% dilution maths and the 1000-character gate.
"""

import os
import sys
from decimal import Decimal

CENT = Decimal("0.01")
BATCH_GRAMS = Decimal("10.00")
DILUTION = Decimal("0.20")  # 20% parfum

# section -> ((material, grams), ...), in the order the card prints them.
FORMULA = {
    "TOP": (
        ("cardamom EO", "0.32"),
        ("bergamot FCF", "0.18"),
        ("violet leaf abs. 1%/DPG", "0.35"),
    ),
    "HEART": (
        ("cedarwood Virginia", "1.25"),
        ("methyl ionone gamma", "0.75"),
        ("orris butter 10%/DPG", "0.30"),
    ),
    "BASE": (
        ("Iso E Super", "2.45"),
        ("Sandalore", "1.75"),
        ("Javanol", "0.28"),
        ("cedarwood Atlas", "0.65"),
        ("ambroxan", "0.32"),
        ("Cashmeran", "0.38"),
        ("Galaxolide 50%/IPM", "0.72"),
        ("isobutyl quinoline 1%/DPG", "0.20"),
        ("birch tar rect. 1%/DPG", "0.10"),
    ),
}

METHOD = (
    "Method: weigh base, heart, top into amber glass; swirl till "
    "ambroxan dissolves (water bath, 35 C max). Rest 48 h, add "
    "alcohol, macerate 3 weeks cool/dark, shake daily week 1. "
    "Hazy? Chill 24 h, coffee-filter, rest 1 week, bottle."
)

SAFETY = (
    "Safety: patch-test one spray inside elbow; wait 24-48 h, stop "
    "if red/itchy. Flammable -- keep from flame, eyes, children, "
    "broken skin. Check IFRA cat. 4 limits before scaling/selling; "
    "never sell as Santal 33."
)


def grams(text):
    """Parse an amount, refusing anything a 0.01 g scale cannot weigh."""
    value = Decimal(text)
    if value <= 0 or value != value.quantize(CENT):
        raise ValueError(f"unweighable amount: {text}")
    return value


def render_section(name, materials):
    total = sum(grams(amount) for _material, amount in materials)
    listed = "; ".join(
        f"{material} {grams(amount):.2f}" for material, amount in materials
    )
    return total, f"{name} ({total:.2f} g): {listed}."


def dilution_line():
    # A 10.00 g finished bottle at 20%, and the whole concentrate batch.
    small_concentrate = (BATCH_GRAMS * DILUTION).quantize(CENT)
    small_alcohol = BATCH_GRAMS - small_concentrate
    batch_alcohol = (BATCH_GRAMS / DILUTION - BATCH_GRAMS).quantize(CENT)
    return (
        f"Dilute {DILUTION * 100:.0f}% parfum: {small_concentrate:.2f} g + "
        f"{small_alcohol:.2f} g perfumer's alcohol "
        f"(or {BATCH_GRAMS:.2f} g + {batch_alcohol:.2f} g)."
    )


def build_card():
    lines = [
        "SANTAL 33-INSPIRED BENCH FORMULA (inspired-by, not Le Labo's "
        "recipe)",
        f"{BATCH_GRAMS:.2f} g concentrate; 0.01 g scale.",
    ]
    grand_total = Decimal("0")
    for name, materials in FORMULA.items():
        subtotal, line = render_section(name, materials)
        grand_total += subtotal
        lines.append(line)
    if grand_total != BATCH_GRAMS:
        raise ValueError(f"formula totals {grand_total} g, not {BATCH_GRAMS} g")
    lines.extend([dilution_line(), METHOD, SAFETY])
    card = "\n".join(lines) + "\n"
    if not 1 <= len(card) <= 1000:
        raise ValueError(f"card is {len(card)} characters, gate is 1-1000")
    return card


def main(argv):
    os.umask(0o022)
    out_dir = argv[1] if len(argv) > 1 else "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(build_card())
    os.chmod(path, 0o644)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
