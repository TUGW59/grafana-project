"""Register the first-party chart in an isolated Apache Superset 4.1.2 checkout."""
from pathlib import Path
import shutil
import sys

upstream = Path(sys.argv[1]).resolve()
if not (upstream/'superset-frontend'/'package.json').is_file():
    raise SystemExit('Expected a Superset source checkout')
preset = upstream/'superset-frontend/src/visualizations/presets/MainPreset.js'
original = preset.read_text()
marker = '      plugins: [\n'
registration = (
    "        new BloomAtlasSeasonalChart().configure({\n"
    "          key: 'bloomatlas-seasonal-atlas',\n"
    "        }),\n"
)
if registration not in original:
    if original.count(marker) != 1:
        raise SystemExit('Superset preset does not match pinned release')
    prefix = "import BloomAtlasSeasonalChart from '../BloomAtlasSeasonal';\n"
    preset.write_text(original.replace('export default class MainPreset', prefix+'\nexport default class MainPreset', 1).replace(marker, marker+registration, 1))
shutil.copytree(Path(__file__).parent/'seasonal-atlas', preset.parent.parent/'BloomAtlasSeasonal', dirs_exist_ok=True)
