"""Check the offline Docker archive and replay its configured command."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tarfile
import tempfile

bundle = Path(__file__).resolve().parents[1]
docker = bundle / 'docker'
image = docker / 'bolt-dwarf-51295903059-23.1.5.docker.tar.gz'
tag = 'bolt-dwarf-51295903059:23.1.5'


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


with tempfile.TemporaryDirectory(prefix='bolt-image-check-') as temporary:
    work = Path(temporary)
    layer_file = work / 'rootfs.tar'
    with tarfile.open(image, 'r:gz') as outer:
        entry, = json.load(outer.extractfile('manifest.json'))
        assert entry['RepoTags'] == [tag]
        config_bytes = outer.extractfile(entry['Config']).read()
        image_id = hashlib.sha256(config_bytes).hexdigest()
        assert entry['Config'] == f'{image_id}.json'
        config = json.loads(config_bytes)
        layer_name, = entry['Layers']
        with outer.extractfile(layer_name) as layer, layer_file.open('wb') as out:
            shutil.copyfileobj(layer, out)
    layer_hash = sha(layer_file)
    assert config['architecture'] == 'amd64' and config['os'] == 'linux'
    assert config['rootfs'] == {'type': 'layers', 'diff_ids': [f'sha256:{layer_hash}']}
    assert layer_name == f'{layer_hash}/layer.tar'
    assert config['config']['WorkingDir'] == '/experiment'
    assert config['config']['Cmd'] == ['./scripts/run_all.sh']
    root = work / 'rootfs'
    root.mkdir()
    subprocess.run(['tar','--no-same-owner','-xf',layer_file,'-C',root],check=True)
    for prefix, origin in [('experiment/bin', docker/'bin'),
                           ('experiment/scripts', docker/'scripts'),
                           ('experiment/tools', docker/'tools'),
                           ('experiment/workload', docker/'workload')]:
        for file in origin.rglob('*'):
            if file.is_file() and '__pycache__' not in file.parts:
                assert sha(file) == sha(root/prefix/file.relative_to(origin)), file
    print(f'tag={tag}\nimage_id=sha256:{image_id}\nrootfs_diff_id=sha256:{layer_hash}', flush=True)
    subprocess.run(['unshare','--user','--map-root-user','chroot',root,'/usr/bin/env',
                    *config['config']['Env'], '/usr/bin/bash','-c',
                    'cd /experiment && exec ./scripts/run_all.sh'],check=True)
    actual=(root/'experiment/results/acceptance.tsv').read_bytes()
    assert actual == (bundle/'patch/validation/replay/acceptance.tsv').read_bytes()
    print('Archived layer acceptance matrix matches the frozen evidence.',flush=True)
