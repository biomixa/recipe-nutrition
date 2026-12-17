#!/usr/bin/env python3
"""noarch: python conda-пакет recipe-nutrition из исходников (без conda-build)."""
import hashlib, io, json, os, tarfile, time
D = os.path.dirname(os.path.abspath(__file__))
VER = '1.0.0'; NAME = 'recipe-nutrition'; BUILD = 'py_0'; MOD = 'recipe_nutrition'
files = {}
for fn in sorted(os.listdir(os.path.join(D, MOD))):
    if fn.endswith(('.py','.json')):
        files[f'site-packages/{MOD}/{fn}'] = open(os.path.join(D, MOD, fn), 'rb').read()
di = f'site-packages/recipe_nutrition-{VER}.dist-info/'
files[di + 'METADATA'] = (f"Metadata-Version: 2.1\nName: {NAME}\nVersion: {VER}\nSummary: Nutrition per serving from a CSV of recipe ingredients, with US percent Daily Values\n"
                          f"Home-page: https://biomixa.com/\nLicense: MIT\nRequires-Python: >=3.8\n").encode()
files[di + 'INSTALLER'] = b'conda\n'
files[di + 'entry_points.txt'] = b'[console_scripts]\nrecipe-nutrition = recipe_nutrition.__main__:main\n'
files[di + 'top_level.txt'] = b'recipe_nutrition\n'
ts = int(time.time() * 1000)
index = {"arch": None, "build": BUILD, "build_number": 0, "depends": ["python >=3.8"], "license": "MIT",
         "name": NAME, "noarch": "python", "platform": None, "subdir": "noarch", "timestamp": ts, "version": VER}
desc = open(os.path.join(D, 'DESCRIPTION.md')).read()
about = {"home": "https://biomixa.com/",
         "doc_url": "https://github.com/biomixa/recipe-nutrition",
         "dev_url": "https://github.com/biomixa/recipe-nutrition",
         "license": "MIT", "license_family": "MIT", "license_file": "LICENSE",
         "summary": "Nutrition per serving from a CSV of recipe ingredients: percent Daily Values, Markdown, HTML and schema.org output.",
         "description": desc,
         "keywords": ["recipe", "nutrition", "daily-value", "schema.org", "cooking"]}
link = {"noarch": {"type": "python", "entry_points": ["recipe-nutrition = recipe_nutrition.__main__:main"]},
        "package_metadata_version": 1}
paths = {"paths": [{"_path": p, "path_type": "hardlink", "sha256": hashlib.sha256(b).hexdigest(),
                    "size_in_bytes": len(b)} for p, b in sorted(files.items())], "paths_version": 1}
recipe = f"""package:
  name: {NAME}
  version: {VER}
build:
  noarch: python
  number: 0
  entry_points:
    - recipe-nutrition = recipe_nutrition.__main__:main
requirements:
  run:
    - python >=3.8
test:
  imports:
    - recipe_nutrition
  commands:
    - recipe-nutrition --example
about:
  home: {about['home']}
  license: MIT
  summary: {about['summary']}
""".encode()
info = {'info/index.json': json.dumps(index, indent=2).encode(), 'info/about.json': json.dumps(about, indent=2).encode(),
        'info/link.json': json.dumps(link, indent=2).encode(), 'info/paths.json': json.dumps(paths, indent=2).encode(),
        'info/files': ('\n'.join(sorted(files)) + '\n').encode(), 'info/licenses/LICENSE': open(os.path.join(D, 'LICENSE'), 'rb').read(),
        'info/recipe/meta.yaml': recipe, 'info/test/run_test.py': open(os.path.join(D, 'test_recipe_nutrition.py'), 'rb').read()}
out = os.path.join(D, 'out', 'noarch'); os.makedirs(out, exist_ok=True)
fn = os.path.join(out, f'{NAME}-{VER}-{BUILD}.tar.bz2')
with tarfile.open(fn, 'w:bz2') as t:
    for p, b in list(info.items()) + sorted(files.items()):
        ti = tarfile.TarInfo(p); ti.size = len(b); ti.mtime = int(time.time()); ti.mode = 0o644
        t.addfile(ti, io.BytesIO(b))
print(fn, os.path.getsize(fn))
