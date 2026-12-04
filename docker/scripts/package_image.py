#!/usr/bin/env python3
"""Create an offline Docker-save archive for this package's scratch image."""
import gzip
import hashlib
import io
import json
from pathlib import Path
import sys
import tarfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TAG = 'bolt-dwarf-51295903059:23.1.5'
ENV = ['PATH=/experiment/tools:/experiment/bin:/usr/bin:/bin', 'LC_ALL=C',
       'PYTHONHOME=/usr', 'PYTHONDONTWRITEBYTECODE=1']


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(',', ':')).encode()


def normalize(entry):
    if '__pycache__' in Path(entry.name).parts and entry.name.startswith('experiment/scripts/'):
        return None
    entry.uid = entry.gid = entry.mtime = 0
    entry.uname = entry.gname = ''
    return entry


def add_bytes(archive, path, data):
    info = tarfile.TarInfo(path)
    info.size = len(data)
    archive.addfile(info, io.BytesIO(data))


def package(destination):
    destination = destination.resolve()
    with tempfile.TemporaryDirectory(dir=destination.parent) as temporary:
        work = Path(temporary)
        layer = work / 'rootfs.tar'
        with tarfile.open(layer, 'w', format=tarfile.GNU_FORMAT) as tar:
            for item in sorted((ROOT / 'runtime').iterdir()):
                tar.add(item, arcname=item.name, filter=normalize)
            experiment = tarfile.TarInfo('experiment')
            experiment.type, experiment.mode = tarfile.DIRTYPE, 0o755
            tar.addfile(experiment)
            for directory in ('bin', 'scripts', 'tools', 'workload'):
                tar.add(ROOT / directory, arcname=f'experiment/{directory}', filter=normalize)
        with layer.open('rb') as file:
            layer_hash = hashlib.file_digest(file, 'sha256').hexdigest()
        config = canonical({
            'architecture': 'amd64', 'os': 'linux',
            'config': {'Env': ENV, 'WorkingDir': '/experiment',
                       'Cmd': ['./scripts/run_all.sh']},
            'rootfs': {'type': 'layers', 'diff_ids': [f'sha256:{layer_hash}']},
            'history': [{'created_by': '51295903059 offline scratch image'}],
        })
        image_id = hashlib.sha256(config).hexdigest()
        config_path = f'{image_id}.json'
        layer_path = f'{layer_hash}/layer.tar'
        manifest = canonical([{'Config': config_path, 'RepoTags': [TAG],
                               'Layers': [layer_path]}])
        packed = work / 'image.tar.gz'
        with packed.open('wb') as file, gzip.GzipFile(filename='', fileobj=file, mtime=0) as compressed:
            with tarfile.open(fileobj=compressed, mode='w|', format=tarfile.GNU_FORMAT) as image:
                add_bytes(image, 'manifest.json', manifest)
                add_bytes(image, config_path, config)
                image.add(layer, arcname=layer_path, recursive=False, filter=normalize)
        packed.replace(destination)
    print(f'tag={TAG}\nimage_id=sha256:{image_id}\nrootfs_diff_id=sha256:{layer_hash}')


if __name__ == '__main__':
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / 'bolt-dwarf-51295903059-23.1.5.docker.tar.gz'
    package(output)
