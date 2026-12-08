# -*- mode: python ; coding: utf-8 -*-
from PyInstaller.utils.hooks import collect_all, copy_metadata

datas = [
    ('frontend\\templates', 'frontend\\templates'),
    ('frontend\\static', 'frontend\\static'),
    ('desktop\\start_app.ps1', 'desktop'),
]
binaries = []
hiddenimports = [
    'app',
    'flask',
    'qiskit',
    'qiskit_aer',
    'qiskit_qasm3_import',
    'openqasm3',
    'openqasm3._antlr',
    'antlr4',
    'antlr4_python3_runtime',
    'matplotlib',
    'matplotlib.backends.backend_agg',
    'numpy',
]

datas += copy_metadata('antlr4_python3_runtime')
datas += copy_metadata('qiskit_qasm3_import')
datas += copy_metadata('openqasm3')

for pkg in (
    'qiskit',
    'qiskit_aer',
    'qiskit_qasm3_import',
    'openqasm3',
    'antlr4',
    'antlr4_python3_runtime',
    'matplotlib',
):
    tmp_ret = collect_all(pkg)
    datas += tmp_ret[0]
    binaries += tmp_ret[1]
    hiddenimports += tmp_ret[2]

a = Analysis(
    ['desktop\\quanta_studio.py'],
    pathex=['backend'],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name='QuantaStudio',
    icon='resources\\quanta.ico',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
