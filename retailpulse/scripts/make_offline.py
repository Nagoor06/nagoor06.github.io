#!/usr/bin/env python3
"""Build a dependency-free offline HTML dashboard from public grouped Olist aggregates."""
from pathlib import Path
R=Path(__file__).resolve().parents[1]
html=(R/'web/index.html').read_text(encoding='utf-8')
styles=(R/'web/styles.css').read_text(encoding='utf-8')
script=(R/'web/app.js').read_text(encoding='utf-8')
data=(R/'web/summary.json').read_text(encoding='utf-8').replace('</','<\\/')
html=html.replace('<link rel="stylesheet" href="./styles.css">','<style>\n'+styles+'\n</style>')
html=html.replace('<script src="./app.js" defer></script>',
                  '<script id="embedded-data" type="application/json">'+data+'</script>\n<script defer>\n'+script+'\n</script>')
assert 'id="embedded-data"' in html
assert '<script src="./app.js"' not in html
(R/'web/offline-demo.html').write_text(html,encoding='utf-8')
print('Created',R/'web/offline-demo.html')