import os
import sys
from PyInstaller.utils.hooks import collect_submodules

project_path = os.path.abspath('.')  # thư mục flask_project
sys.path.append(project_path)

a = Analysis(
    ['run.py'],
    pathex=[project_path],
    binaries=[],
    datas=[
        ('app/templates', 'app/templates'),
        ('app/static', 'app/static'),
        ('data/hoadon.xlsx', 'data'),
    ],
    hiddenimports=collect_submodules('app'),
    hookspath=[],
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='run',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,
)
