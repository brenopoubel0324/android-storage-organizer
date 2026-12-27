#!/usr/bin/env python3
"""Empacota somente arquivos genéricos explicitamente listados."""
from pathlib import Path
import zipfile

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    'README.md', 'VERSION', 'AGENTS.md', 'CLAUDE.md', 'CHANGELOG.md',
    'termux/preparar_android.py',
    'modelos/filepipe-celular-MODELO.json',
    'modelos/filepipe-tablet-MODELO.json',
    'docs/ROTEIRO-ANDROID.md', 'docs/FILEPIPE.md',
    'docs/CHECKLIST.md', 'docs/PARA-CODEX-CLAUDE.md',
)


def build(output=None):
    output = Path(output) if output else ROOT / 'dist/kit-storage-share-android.zip'
    # Validar todas as entradas antes de abrir o destino.
    for relative in FILES + ('templates/dispositivos.csv.example',):
        source = ROOT / relative
        if source.is_symlink() or not source.is_file():
            raise ValueError('Arquivo de distribuição inválido: ' + relative)
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as archive:
        for relative in FILES:
            archive.write(ROOT / relative, 'kit-storage-share/' + relative)
        archive.write(ROOT / 'README.md', 'kit-storage-share/LEIA-ME.md')
        archive.write(ROOT / 'templates/dispositivos.csv.example',
                      'kit-storage-share/dispositivos.csv')
    return output


if __name__ == '__main__':
    print(build())
