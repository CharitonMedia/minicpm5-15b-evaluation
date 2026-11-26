"""Validate the frozen CartKey designs and optionally re-render them offline."""

from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT/'site'
EVIDENCE = ROOT/'evidence/designs'


def read(path):
    return json.loads(path.read_text())


def functioning(report, *, troop_note=False):
    for name, width in (('desktop',1280),('mobile',390)):
        view = report[name]
        assert view['width'] <= width + 2, name
        assert view['title'] and view['h1'], name
        assert view['demo'] and not view['errors'] and not view['external'], name
        assert any(photo['loaded'] and photo['alt'] for photo in view['photo']), name
        if troop_note:
            assert view['troopNote'], name


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--browser',action='store_true')
    args = parser.parse_args()
    gallery = read(SITE/'designs.json')
    assert gallery['status']=='Stopped'
    assert [r['id'] for r in gallery['designs']]==list(range(1,30))
    assert (SITE/'assets/aldis-cart-key.webp').is_file()
    records = [read(EVIDENCE/'000/accepted.json')['design'],*gallery['designs']]
    for row in records:
        number=row['id']
        label=f'{number:03d}'
        path = SITE/row['url'].lstrip('/')
        assert sha256(path.read_bytes()).hexdigest()==row['sha256'], label
        assert (SITE/row['thumbnail'].lstrip('/')).is_file(), label
        proof = EVIDENCE/label
        accepted = read(proof/'accepted.json')
        assert accepted['design']==row, label
        functioning(read(proof/f"attempt-{accepted['attempt']}"/'proof.json'),troop_note=number>=13)
        if args.browser:
            with TemporaryDirectory(prefix='cartkey-proof-') as output:
                result = subprocess.check_output(['bash',str(ROOT/'harness/proof.sh'),
                                                  'design',row['url'],output],text=True)
                functioning(json.loads(result),troop_note=number>=13)
    html=(SITE/'designs/029/index.html').read_text()
    media=read(ROOT/'evidence/pexels-video-check.json')
    asset=media['result']['assets'][0]['url']
    assert asset in html and (SITE/asset.lstrip('/')).is_file()
    assert 'Demo clip: attach to cart handle' in html
    assert media['photo']==7601073
    print('Verified baseline, 29 saved designs, and the retained media evidence.')


if __name__=='__main__':
    main()
