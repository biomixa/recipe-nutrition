"""Add up the nutrients of a recipe and show them per serving, with US percent Daily Values. Offline, no dependencies."""
import csv as _csv
import html as _html
import math as _math

__version__ = "1.0.0"

# key: (label, unit, Daily Value or None, indent, schema.org property or None)
# Daily Values for adults and children 4 and older, 21 CFR 101.9(c)(8)(iv) and (c)(9).
# Protein has no percent: the rule bases it on an amount corrected for protein quality.
NUTRIENTS = {
    "calories": ("Calories", "", None, 0, "calories"),
    "fat": ("Total fat", "g", 78, 0, "fatContent"),
    "saturatedfat": ("Saturated fat", "g", 20, 1, "saturatedFatContent"),
    "transfat": ("Trans fat", "g", None, 1, "transFatContent"),
    "cholesterol": ("Cholesterol", "mg", 300, 0, "cholesterolContent"),
    "sodium": ("Sodium", "mg", 2300, 0, "sodiumContent"),
    "carbohydrate": ("Total carbohydrate", "g", 275, 0, "carbohydrateContent"),
    "fiber": ("Dietary fiber", "g", 28, 1, "fiberContent"),
    "sugars": ("Total sugars", "g", None, 1, "sugarContent"),
    "addedsugars": ("Added sugars", "g", 50, 2, None),
    "protein": ("Protein", "g", None, 0, "proteinContent"),
    "vitamind": ("Vitamin D", "mcg", 20, 0, None),
    "calcium": ("Calcium", "mg", 1300, 0, None),
    "iron": ("Iron", "mg", 18, 0, None),
    "potassium": ("Potassium", "mg", 4700, 0, None),
}


def _number(value, where):
    text = str(value).strip().replace(",", ".")
    try:
        number = float(text)
    except ValueError:
        raise ValueError("%s: %r is not a number" % (where, value)) from None
    if not _math.isfinite(number) or number < 0:
        raise ValueError("%s: %r must be 0 or more" % (where, value))
    return number


def read_csv(lines):
    """Rows of a CSV with the columns ingredient, grams and any nutrient keys (amounts per 100 g)."""
    reader = _csv.DictReader(lines, skipinitialspace=True)
    names = [(n or "").strip().lower() for n in (reader.fieldnames or [])]
    reader.fieldnames = names
    missing = [n for n in ("ingredient", "grams") if n not in names]
    if missing:
        raise ValueError("missing column: " + ", ".join(missing))
    unknown = [n for n in names if n not in NUTRIENTS and n not in ("ingredient", "grams")]
    if unknown:
        raise ValueError("unknown column: " + ", ".join(repr(n) for n in unknown))
    return [r for r in reader if (r["ingredient"] or "").strip()]


def per_serving(rows, servings):
    """Return (amounts, gaps): nutrient totals per serving, and the empty cells as {nutrient: [ingredients]}.

    An empty cell means "unknown", not zero, so the total of that nutrient is a lower bound.
    """
    servings = _number(servings, "servings")
    if servings <= 0:
        raise ValueError("servings must be above 0")
    totals, gaps = {}, {}
    for row in rows:
        name = row["ingredient"].strip()
        grams = _number(row["grams"], "%s, grams" % name)
        for key in NUTRIENTS:
            if key not in row:
                continue
            cell = row[key]
            if cell is None or not str(cell).strip():
                gaps.setdefault(key, []).append(name)
                continue
            totals[key] = totals.get(key, 0.0) + _number(cell, "%s, %s" % (name, key)) * grams / 100
    return {k: totals[k] / servings for k in NUTRIENTS if k in totals}, gaps


def format_amount(key, value):
    unit = NUTRIENTS[key][1]
    text = "%.0f" % value if value >= 10 or key == "calories" else ("%.1f" % value).replace(".0", "")
    return (text + " " + unit).strip()


def percent(key, value):
    """Percent Daily Value as text, or None when the nutrient has no Daily Value here."""
    daily = NUTRIENTS[key][2]
    if daily is None:
        return None
    pct = int(100 * value / daily + 0.5)
    return "<1%" if pct == 0 and value > 0 else "%d%%" % pct


def to_text(amounts):
    rows = [("  " * NUTRIENTS[k][3] + NUTRIENTS[k][0], format_amount(k, v), percent(k, v) or "") for k, v in amounts.items()]
    return "\n".join(("%-24s%10s%7s" % r).rstrip() for r in [("Per serving", "Amount", "% DV")] + rows)


def to_markdown(amounts):
    out = ["| Per serving | Amount | % DV |", "| --- | ---: | ---: |"]
    out += ["| %s | %s | %s |" % (NUTRIENTS[k][0], format_amount(k, v), percent(k, v) or "") for k, v in amounts.items()]
    return "\n".join(out)


def to_html(amounts, caption="Nutrition per serving"):
    out = ["<table>", "  <caption>%s</caption>" % _html.escape(caption),
           '  <tr><th scope="col">Nutrient</th><th scope="col">Amount</th><th scope="col">% DV</th></tr>']
    out += ['  <tr><th scope="row">%s</th><td>%s</td><td>%s</td></tr>'
            % (NUTRIENTS[k][0], format_amount(k, v), _html.escape(percent(k, v) or "")) for k, v in amounts.items()]
    return "\n".join(out + ["</table>"])


def to_schema(amounts, serving_size=None):
    """A schema.org NutritionInformation dict for the "nutrition" property of a Recipe."""
    node = {"@type": "NutritionInformation"}
    if serving_size:
        node["servingSize"] = serving_size
    for k, v in amounts.items():
        prop = NUTRIENTS[k][4]
        if prop:
            node[prop] = format_amount(k, v) + (" calories" if k == "calories" else "")
    return node
