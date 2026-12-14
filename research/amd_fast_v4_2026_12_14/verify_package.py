"""Verify immutable bundled files before launching the paid campaign."""
from pathlib import Path
import hashlib
root=Path(__file__).resolve().parent
for line in (root/'SOURCE_SHA256SUMS.txt').read_text().splitlines():
    digest,name=line.split('  ',1)
    p=(root/name).resolve()
    assert p.is_relative_to(root) and p.is_file(),name
    with p.open('rb') as f: actual=hashlib.file_digest(f,'sha256').hexdigest()
    assert actual==digest,f'Integrity failure: {name}'
print('PACKAGE_INTEGRITY_PASS',flush=True)
