# Android Storage Organizer

[Português do Brasil](#português-do-brasil)

**Prototype 0.1.0** · Organize files on a phone or tablet using a file manager and FilePipe. The optional Python helper runs in Termux. The workflow requires neither a computer nor root access.

## How the workflow works

1. Review the [Android walkthrough](docs/ROTEIRO-ANDROID.md) and choose a template for the device.
2. Start with an inventory. The helper reads file metadata by default. With `--preparar`, it creates folders and a disabled profile. Your files stay in place.
3. Review the [FilePipe rules](docs/FILEPIPE.md) and preview the proposed moves before enabling anything. FilePipe handles the moves and keeps the history.

The templates separate screenshots from general sources, skip files less than a day old and use a suffix to handle name collisions. Rules start disabled with no schedule. Keep project folders and app data out of automated moves.

## Verify a change

Run these commands from a source checkout with Python installed.

~~~sh
python -m unittest discover -s tests -v
python scripts/build_package.py
~~~

The ZIP contains generic templates and documentation. Keep personal inventories and device-specific profiles outside Git. See the [checklist](docs/CHECKLIST.md) before using a profile on a device.

## Português do Brasil

[Guia completo no GitHub](https://github.com/brenopoubel0324/android-storage-organizer/blob/main/README.pt-BR.md) · [Roteiro offline](docs/ROTEIRO-ANDROID.md) · [FilePipe](docs/FILEPIPE.md) · [Checklist](docs/CHECKLIST.md)

Este kit funciona no Android, sem exigir computador ou root. Comece pelo inventário no Termux ou consulte os modelos do FilePipe. A opção `--preparar` cria pastas e um perfil desativado. Confira origens, exceções e destinos antes de habilitar qualquer regra. A movimentação ocorre depois, no FilePipe. Preserve os dados internos dos aplicativos e as pastas de cursos e projetos. Os modelos vêm sem agendamento. Guarde inventários e perfis locais fora do repositório.
