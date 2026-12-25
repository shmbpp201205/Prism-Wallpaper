"""Copy the rebuilt desktop character to the Android renderer, keeping its 2K texture budget."""
import base64
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
model = root / 'desktop/Prism/model'
out = root / 'app/assets/prism'
refs = json.loads((model / 'Prism.model3.json').read_text('utf-8'))['FileReferences']
if len(refs['Textures']) != 4:
    raise ValueError('Adjust the four texture slots in ShirokoModel.java before changing atlas count')
files = {'Prism.moc3': (model / refs['Moc']).read_bytes(),
         'Idle.motion3.json': (model / refs['Motions']['Idle'][0]['File']).read_bytes()}
for i in range(4):
    name = f'atlas2048_{i}'
    encoded = (model / (name + '.js')).read_bytes().split(b'base64,',1)[1].split(b'"',1)[0]
    image = base64.b64decode(encoded, validate=True)
    if image[8:12] != b'WEBP':
        raise ValueError(name)
    files[name + '.webp'] = image
for name, data in files.items():
    target = out / name
    if not target.exists() or target.read_bytes() != data:
        target.write_bytes(data)
        print('Updated', name)
print('Android character synchronized.')
