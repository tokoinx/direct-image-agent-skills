"""Attach the unit's offline attribution page without affecting normal output."""
from pathlib import Path

def with_notices(document):
    fragment = Path(__file__).with_name('licenses.fragment').read_text(encoding='utf-8')
    if not fragment.startswith('<aside id="direct-licenses"'):
        raise ValueError('Missing attribution page')
    pos = document.lower().rfind('</body>')
    if pos < 0:
        pos = document.lower().rfind('</html>')
    if pos < 0:
        raise ValueError('Missing HTML end tag')
    return document[:pos] + fragment + document[pos:]
