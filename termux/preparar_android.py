#!/usr/bin/env python3
"""Prepara o perfil local do FilePipe. Não move nem apaga arquivos pessoais."""
import argparse
import copy
import datetime as dt
import json
import os
from pathlib import Path
import sys

FOLDERS = ('00_Entrada', '01_Documentos', '02_Financeiro',
           '03_Trabalho_e_Estudos', '04_Referencias', '05_Midia')


def storage_root(explicit):
    candidates = ([Path(explicit).expanduser()] if explicit else
                  [Path.home() / 'storage/shared', Path('/storage/emulated/0')])
    for candidate in candidates:
        try:
            root = candidate.resolve(strict=True)
            if root.is_dir():
                with os.scandir(root) as entries:
                    next(entries, None)
                return root
        except OSError:
            continue
    raise ValueError('Armazenamento inacessível. Conceda acesso pelo termux-setup-storage '
                     'ou informe --raiz com um diretório acessível.')


def summarize(folder, limit):
    result = {'path': str(folder), 'status': 'ausente', 'files': [],
              'subfolders': [], 'truncated': False}
    try:
        if folder.is_symlink():
            result['status'] = 'link_nao_incluido_automaticamente'
            return result
        if not folder.exists():
            return result
        with os.scandir(folder) as entries:
            for index, entry in enumerate(entries):
                if index >= limit:
                    result['truncated'] = True
                    break
                if entry.is_symlink():
                    continue
                if entry.is_dir(follow_symlinks=False):
                    result['subfolders'].append(entry.name)
                elif entry.is_file(follow_symlinks=False):
                    info = entry.stat(follow_symlinks=False)
                    result['files'].append({
                        'name': entry.name, 'bytes': info.st_size,
                        'modified_unix': int(info.st_mtime)})
        result['status'] = 'acessivel'
    except OSError as error:
        result['status'] = 'erro_de_acesso'
        result['error'] = str(error)
    result['files'].sort(key=lambda row: row['name'])
    result['subfolders'].sort()
    return result


def discover(root, limit):
    sources = [summarize(root / name, limit) for name in ('Download', 'Documents')]
    captures = [summarize(root / relative, limit) for relative in
                ('Pictures/Screenshots', 'DCIM/Screenshots', 'Screenshots')]
    return sources, captures


def preflight_library(root):
    library = root / '00_Biblioteca'
    for path in [library] + [library / name for name in FOLDERS]:
        if path.is_symlink() or (path.exists() and not path.is_dir()):
            raise ValueError('Destino não é uma pasta normal: ' + str(path))
    return library


def write_unique(folder, filename, payload):
    stem, suffix = Path(filename).stem, Path(filename).suffix
    for index in range(1, 1001):
        name = filename if index == 1 else f'{stem}-{index}{suffix}'
        destination = folder / name
        try:
            with destination.open('x', encoding='utf-8') as stream:
                json.dump(payload, stream, ensure_ascii=False, indent=2)
                stream.write('\n')
            return destination
        except FileExistsError:
            continue
    raise ValueError('Há muitos arquivos de saída com esse nome; escolha outra pasta --saida.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--aparelho', choices=('celular', 'tablet'), required=True)
    parser.add_argument('--raiz', help='Raiz do armazenamento compartilhado; normalmente detectada.')
    parser.add_argument('--limite', type=int, default=1000,
                        help='Máximo de entradas por pasta no inventário, sem recursão.')
    parser.add_argument('--preparar', action='store_true',
                        help='Criar as seis pastas e gerar um perfil ainda desativado.')
    parser.add_argument('--saida', help='Pasta de saída, usada somente com --preparar.')
    args = parser.parse_args()
    if not 1 <= args.limite <= 10000:
        parser.error('--limite deve estar entre 1 e 10000.')
    try:
        root = storage_root(args.raiz)
        sources, captures = discover(root, args.limite)
        library = preflight_library(root)
        usable_sources = [row['path'] for row in sources if row['status'] == 'acessivel']
        usable_captures = [row['path'] for row in captures if row['status'] == 'acessivel']
        report = {
            'device': args.aparelho, 'mode': 'preparar' if args.preparar else 'inventario',
            'shared_root': str(root), 'library': str(library),
            'generated_at_utc': dt.datetime.now(dt.timezone.utc).isoformat(),
            'sources': sources, 'captures': captures,
            'pending': ['Conferir exportações de outros apps e pastas já organizadas.',
                        'Testar importação, Preview, desfazer e Storage Share no Android.'],
            'personal_files_moved': 0, 'personal_files_deleted': 0,
            'generated_profile': None,
        }
        if not usable_sources:
            report['pending'].append('Selecionar fontes das primeiras quatro regras no FilePipe.')
        if not usable_captures:
            report['pending'].append('Selecionar a pasta real de capturas na quinta regra.')
        if args.preparar:
            kit_root = Path(__file__).resolve().parent.parent
            model_path = kit_root / 'modelos' / f'filepipe-{args.aparelho}-MODELO.json'
            profile = json.loads(model_path.read_text(encoding='utf-8'))
            if len(profile.get('rules', [])) != 5:
                raise ValueError('Modelo inesperado: deve conter cinco regras.')
            profile = copy.deepcopy(profile)
            for index, rule in enumerate(profile['rules']):
                destination_name = Path(rule['destinationFolderPath']).name
                if destination_name not in FOLDERS:
                    raise ValueError('Destino não reconhecido no modelo.')
                rule['sourceFolderPaths'] = usable_captures if index == 4 else usable_sources
                rule['destinationFolderPath'] = str(library / destination_name)
                rule['isEnabled'] = False
                rule['schedule'] = None
                if rule.get('operationMode') != 'MOVE' or rule.get('conflictPolicy') != 'RENAME_SUFFIX':
                    raise ValueError('Modelo com operação inesperada.')
            profile['settings'], profile['history'] = None, []
            for name in FOLDERS:
                (library / name).mkdir(parents=True, exist_ok=True)
            output = (Path(args.saida).expanduser() if args.saida else
                      kit_root / 'gerados' / args.aparelho)
            output.mkdir(parents=True, exist_ok=True)
            generated = write_unique(output, f'filepipe-{args.aparelho}-LOCAL.json', profile)
            report['generated_profile'] = str(generated)
            report['created_folders'] = [str(library / name) for name in FOLDERS]
            saved_report = write_unique(output, f'inventario-{args.aparelho}.json', report)
            report['saved_inventory'] = str(saved_report)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({'error': str(error), 'personal_files_moved': 0,
                          'personal_files_deleted': 0}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
