# recipe-nutrition

Type your ingredients and grams into a small CSV, with the amounts per 100 g you find on packages or in USDA FoodData Central. `recipe-nutrition` adds them up and prints one serving, with US percent Daily Values.

```
recipe-nutrition --example > oats.csv
recipe-nutrition oats.csv --servings 4
recipe-nutrition oats.csv --servings 4 --format markdown
recipe-nutrition oats.csv --servings 4 --format schema --serving-size "1 bowl"
```

Output formats: plain text, Markdown, an HTML table, and a schema.org `NutritionInformation` object for the Recipe data on your page.

An empty cell means "unknown", not zero. The tool tells you which ingredients have gaps, because that total is then only a lower bound. Unknown columns and negative numbers stop the run with a message.

Install with `conda install -c biomixa recipe-nutrition`, or copy the `recipe_nutrition` folder.

From Python:

```python
import recipe_nutrition as rn
with open("oats.csv", newline="") as f:
    amounts, gaps = rn.per_serving(rn.read_csv(f), servings=4)
print(rn.to_markdown(amounts))
```

Calories plus 14 nutrients. Daily Values are for adults and children 4 and older (21 CFR 101.9); protein has no percentage, because the rule needs a protein quality correction. The numbers are estimates for recipes and articles. This is not a tool for packaged food labels: it does not apply the FDA rounding steps.

Python 3.8+, no dependencies, no network.

Made with AI assistance by [BIOMIXA](https://biomixa.com/). MIT license.
