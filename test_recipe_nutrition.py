import recipe_nutrition as rn
from recipe_nutrition.__main__ import EXAMPLE

rows = rn.read_csv(EXAMPLE.splitlines())
a, gaps = rn.per_serving(rows, 4)
assert gaps == {}
assert abs(a["calories"] - (1.6 * 380 + 4.8 * 61 + 2.4 * 89) / 4) < 1e-9
assert rn.percent("sodium", 575) == "25%" and rn.percent("iron", 0.01) == "<1%" and rn.percent("protein", 9) is None
assert rn.format_amount("fat", 10.0) == "10 g" and rn.format_amount("fat", 7.8) == "7.8 g" and rn.format_amount("fat", 2.0) == "2 g"
b, gaps = rn.per_serving(rn.read_csv(["ingredient,grams,iron", "oats,100,4", "salt,5,"]), 2)
assert b == {"iron": 2.0} and gaps == {"iron": ["salt"]}
for bad in (["ingredient,iron", "x,1"], ["ingredient,grams,zinc", "x,1,1"]):
    try: rn.read_csv(bad)
    except ValueError: pass
    else: raise AssertionError(bad)
for s in (0, -1, "x", "nan", "inf"):
    try: rn.per_serving(rows, s)
    except ValueError: pass
    else: raise AssertionError(s)
assert rn.to_schema(a, "1 bowl")["calories"].endswith(" calories")
print("ok")
