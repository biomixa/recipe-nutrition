"""recipe-nutrition command."""
import argparse
import json
import sys

from . import NUTRIENTS, per_serving, read_csv, to_html, to_markdown, to_schema, to_text

EXAMPLE = """ingredient,grams,calories,fat,carbohydrate,fiber,protein,sodium
rolled oats,160,380,6.5,68,10,13,5
whole milk,480,61,3.3,4.8,0,3.2,43
banana,240,89,0.3,23,2.6,1.1,1
"""


def main(argv=None):
    p = argparse.ArgumentParser(prog="recipe-nutrition", description="Nutrition per serving from a CSV of ingredients.",
                                epilog="Columns: ingredient, grams, then amounts per 100 g for any of: " + ", ".join(NUTRIENTS))
    p.add_argument("file", nargs="?", help="CSV file, or - for standard input")
    p.add_argument("-s", "--servings", default="1", help="number of servings (default 1)")
    p.add_argument("-f", "--format", choices=["text", "markdown", "html", "schema"], default="text")
    p.add_argument("--serving-size", help='text for schema output, for example "1 bowl"')
    p.add_argument("--example", action="store_true", help="print a sample CSV")
    a = p.parse_args(argv)
    if a.example:
        sys.stdout.write(EXAMPLE)
        return 0
    if not a.file:
        p.error("give a CSV file, or - for standard input (try --example)")
    try:
        if a.file == "-":
            rows = read_csv(sys.stdin)
        else:
            with open(a.file, newline="", encoding="utf-8-sig") as f:
                rows = read_csv(f)
        amounts, gaps = per_serving(rows, a.servings)
    except (OSError, ValueError) as e:
        print("recipe-nutrition: %s" % e, file=sys.stderr)
        return 2
    if a.format == "schema":
        print(json.dumps(to_schema(amounts, a.serving_size), indent=2, ensure_ascii=False))
    else:
        print({"text": to_text, "markdown": to_markdown, "html": to_html}[a.format](amounts))
    for key, names in gaps.items():
        print("note: no %s value for %s; the total is a lower bound" % (NUTRIENTS[key][0].lower(), ", ".join(names)), file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
