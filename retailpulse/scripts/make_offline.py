#!/usr/bin/env python3
"""Bundle aggregate JSON into a browser-ready, self-contained HTML demo."""
from pathlib import Path
import re
R = Path(__file__).resolve().parents[1]
html = (R/'web/index.html').read_text(encoding='utf8')
html = re.sub(r'<script id="embedded-data" type="application/json">.*?</script>', '', html, flags=re.S)
data = (R/'web/summary.json').read_text(encoding='utf8').replace('</', '<\\/')
anchor = "<script>\n'use strict';"
assert anchor in html, 'Expected application JS was not found'
html = html.replace(anchor, '<script id="embedded-data" type="application/json">'+data+'</script>'+anchor,1)
(R/'web/offline-demo.html').write_text(html,encoding='utf8')
print('Created',R/'web/offline-demo.html')
