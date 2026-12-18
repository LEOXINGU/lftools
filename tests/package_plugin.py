"""Run from a Git checkout: python tests/package_plugin.py <output-directory>."""
import configparser
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
config = configparser.ConfigParser(interpolation=None)
config.read(root / 'metadata.txt', encoding='utf8')
version = config.get('general', 'version')
out = Path(sys.argv[1]).resolve()
out.mkdir(parents=True, exist_ok=True)
archive = out / f'lftools-{version}.zip'
git = shutil.which('git')
if not git:
    raise FileNotFoundError('git')
names = subprocess.check_output([git,'ls-files','-z','--cached','--others','--exclude-standard'],
                                cwd=root).decode('utf8').split(chr(0))
folders = {'images','styles','templates','geocapt','geomag','processing_provider','translations'}
files = {'.secrets.baseline','images/LICENSE','__init__.py','LFTools_Dialog.py','dependencies.py','expressions.py','lftools.py',
         'lftools_provider.py','metadata.txt','Ui_ImportXYZ.ui','LICENSE','README.md','requirements.txt'}
for name in names:
    path = Path(name)
    if path.parts and path.parts[0] in folders and path.suffix.lower() in {
            '.cof','.py','.png','.jpg','.svg','.json','.qml','.txt','.gpkg'}:
        files.add(name)
for required in ('geomag/WMM2020.COF','geomag/WMM2025.COF','geocapt/process.py','geocapt/dem_tiles.json','geocapt/resource_catalog.json','geocapt/network.py',
                 'images/tutorial/gnss_report.jpg','geocapt/postgres.py'):
    if required not in files:
        raise FileNotFoundError(required)
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for name in sorted(files):
        data=(root/name).read_bytes()
        if name.endswith('.py'):
            compile(data,name,'exec')
        info=zipfile.ZipInfo('lftools/'+name)
        info.external_attr=0o100644 << 16
        z.writestr(info,data,compress_type=zipfile.ZIP_DEFLATED)
with zipfile.ZipFile(archive) as z:
    if z.testzip() is not None:
        raise ValueError('CRC')
print(archive, len(files), archive.stat().st_size)
