"""Prepare only the 15 locked lab images. Keep stdout private."""
import base64
import hashlib
import json
from pathlib import Path

from src.common.utils import dataset_identity
from src.survey.storage import read_table


def pack():
    base = Path('data/captchas')
    identity = dataset_identity('full')
    selected = read_table(base/'common.csv', 'common')
    index = {r['sample_id']: r for r in read_table(base/'manifest.csv', 'manifest')}
    rows = [index[r['sample_id']] for r in selected]
    images = [base64.b64encode(Path(row['image_path']).read_bytes()).decode('ascii')
              for row in rows]
    return json.dumps([identity, rows, images], separators=(',', ':'), sort_keys=True)


if __name__ == '__main__':
    blob = pack()
    dest = Path('.cache/quan/common-private.json')
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(blob.encode())
    print(len(blob), hashlib.sha256(blob.encode()).hexdigest())
