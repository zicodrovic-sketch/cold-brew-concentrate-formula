"""The 3-Minute Barista Cold Brew Concentrate Formula.

Writes one short cold brew concentrate recipe (max 180 characters)
for a home brewer with a kitchen scale, jar and filter.
"""

import os
import re

LINE = (
    "100g coffee, coarse as raw sugar, +800g cold filtered water (1:8); "
    "steep 16h fridge; secret: sift fines, strain, never squeeze; "
    "serve 60g+120g (1:2) milk. Deep cocoa, zero bite."
)

MAX_CHARS = 180


def _require(pattern, text, label):
    if not re.search(pattern, text, re.IGNORECASE):
        raise ValueError(f"missing required beat: {label}")


def validate(text):
    """Check the recipe line against the bounty rules.

    Beyond length/single-line/no-link, every required beat must be
    present: exact coffee grams, exact water grams, a grind cue, a
    steep time, a dilution ratio and an anti-bitterness secret. The
    stated brew ratio, when present, must match the gram amounts so
    the formula stays repeatable on a kitchen scale.
    """
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(f"length {len(text)} outside 1-{MAX_CHARS}")
    if "\n" in text.strip():
        raise ValueError("recipe must be a single line")
    if "http" in text or "www." in text:
        raise ValueError("links are not allowed")

    coffee = re.search(r"(\d+)\s*g\s+coffee", text, re.IGNORECASE)
    water = re.search(r"(\d+)\s*g\s+(?:cold\s+)?(?:filtered\s+)?water",
                      text, re.IGNORECASE)
    if not coffee:
        raise ValueError("missing required beat: exact coffee grams")
    if not water:
        raise ValueError("missing required beat: exact water grams")
    _require(r"coarse|breadcrumbs|sea salt|raw sugar", text, "grind cue")
    _require(r"steep\s+\d+\s*h", text, "steep time")
    _require(r"\b1\s*:\s*[123](?:\.\d+)?\b", text, "dilution ratio")
    _require(r"sift fines|strain twice|never squeeze|never press|"
             r"double[- ]strain", text, "anti-bitterness secret")
    # A gram-precise serving (e.g. 60g+120g) must match its stated
    # dilution ratio so the glass is as repeatable as the brew.
    serve = re.search(r"serve\s+(\d+)g\+(\d+)g\s+\(1\s*:\s*(\d+(?:\.\d+)?)\)",
                      text, re.IGNORECASE)
    if serve:
        conc, diluent, stated = (float(serve.group(1)),
                                 float(serve.group(2)),
                                 float(serve.group(3)))
        if abs(conc * stated - diluent) > 0.5:
            raise ValueError(
                f"serving {conc:g}g+{diluent:g}g does not match 1:{stated:g}")

    ratio = re.search(r"\(1\s*:\s*(\d+(?:\.\d+)?)\)", text)
    if ratio:
        expected = float(coffee.group(1)) * float(ratio.group(1))
        if abs(expected - float(water.group(1))) > 0.5:
            raise ValueError(
                f"stated ratio 1:{ratio.group(1)} does not match "
                f"{coffee.group(1)}g coffee / {water.group(1)}g water")
    return True


def main():
    validate(LINE)
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as fh:
        fh.write(LINE + "\n")
    print(LINE)
    print(f"({len(LINE)} characters)")


if __name__ == "__main__":
    main()
