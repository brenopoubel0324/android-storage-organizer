import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'termux/preparar_android.py'


def snapshot(folder):
    result = {}
    for path in folder.rglob('*'):
        relative = str(path.relative_to(folder))
        if path.is_symlink():
            result[relative] = ('link', str(path.readlink()))
        elif path.is_dir():
            result[relative] = ('directory',)
        else:
            result[relative] = ('file', hashlib.sha256(path.read_bytes()).hexdigest())
    return result


class PreparationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.shared = self.base / 'shared'
        self.shared.mkdir()
        for relative in ('Download', 'Documents', 'Pictures/Screenshots', 'DCIM/Screenshots'):
            (self.shared / relative).mkdir(parents=True)
        name = 'comprovante_ação_loja.pdf' if sys.platform == 'win32' else 'comprovante_ação\nloja.pdf'
        (self.shared / 'Download' / name).write_text('PRIVATE_CONTENT_FIXTURE')
        (self.shared / 'Download' / 'parcial.tmp').write_text('temporary fixture')
        (self.shared / 'Documents' / 'aula.txt').write_text('course fixture')
        (self.shared / 'Documents' / 'curso').mkdir()
        self.output = self.base / 'output'

    def run_helper(self, *extra, role='celular', storage=None, expected=0):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), '--aparelho', role,
             '--raiz', str(storage or self.shared), *map(str, extra)],
            capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return json.loads(result.stdout if expected == 0 else result.stderr)

    def prepare(self, **kwargs):
        return self.run_helper('--preparar', '--saida', self.output, **kwargs)

    def test_inventory_does_not_write_or_read_document_contents(self):
        before = snapshot(self.shared)
        report = self.run_helper()
        self.assertEqual(snapshot(self.shared), before)
        self.assertIsNone(report['generated_profile'])
        self.assertNotIn('PRIVATE_CONTENT_FIXTURE', json.dumps(report))
        self.assertFalse((self.shared / '00_Biblioteca').exists())

    def test_prepare_preserves_acervo_and_generates_disabled_local_profile(self):
        before = snapshot(self.shared)
        report = self.prepare()
        profile = json.loads(Path(report['generated_profile']).read_text())
        self.assertIsNone(profile['settings'])
        self.assertEqual(profile['history'], [])
        self.assertEqual(len(profile['rules']), 5)
        for index, rule in enumerate(profile['rules']):
            with self.subTest(rule=rule['name']):
                self.assertFalse(rule['isEnabled'])
                self.assertIsNone(rule['schedule'])
                self.assertEqual(rule['operationMode'], 'MOVE')
                self.assertEqual(rule['conflictPolicy'], 'RENAME_SUFFIX')
                self.assertEqual(rule['minAgeDays'], 1)
                self.assertFalse(rule['scanSubdirectories'])
                self.assertTrue(Path(rule['destinationFolderPath']).is_dir())
                expected = ('Pictures/Screenshots', 'DCIM/Screenshots') if index == 4 else ('Download', 'Documents')
                self.assertEqual(set(rule['sourceFolderPaths']),
                                 {str(self.shared / name) for name in expected})
        after = snapshot(self.shared)
        for relative, value in before.items():
            self.assertEqual(after[relative], value)
        self.assertEqual(len(report['created_folders']), 6)
        self.assertEqual(report['personal_files_moved'], 0)
        self.assertEqual(report['personal_files_deleted'], 0)

    def test_rerun_preserves_previously_edited_profile(self):
        first = Path(self.prepare()['generated_profile'])
        edited = first.read_text() + '\n'
        first.write_text(edited)
        second = Path(self.prepare()['generated_profile'])
        self.assertNotEqual(first, second)
        self.assertEqual(first.read_text(), edited)

    def test_tablet_model_is_selected(self):
        profile = json.loads(Path(self.prepare(role='tablet')['generated_profile']).read_text())
        self.assertTrue(all('Tablet' in rule['name'] for rule in profile['rules']))

    def test_destination_file_conflict_causes_no_changes(self):
        library = self.shared / '00_Biblioteca'
        library.mkdir()
        (library / '01_Documentos').write_text('preserve')
        before = snapshot(self.shared)
        self.run_helper('--preparar', '--saida', self.output, expected=1)
        self.assertEqual(snapshot(self.shared), before)
        self.assertFalse(self.output.exists())

    def test_symlink_library_cannot_write_outside_storage(self):
        external = self.base / 'external'
        external.mkdir()
        try:
            (self.shared / '00_Biblioteca').symlink_to(external, target_is_directory=True)
        except OSError as exc:
            if getattr(exc, 'winerror', None) == 1314:
                self.skipTest('Windows sem permissão para criar links simbólicos.')
            raise
        self.run_helper('--preparar', '--saida', self.output, expected=1)
        self.assertEqual(list(external.iterdir()), [])

    def test_inventory_limit_reports_truncation(self):
        report = self.run_helper('--limite', '1')
        self.assertTrue(any(row['truncated'] for row in report['sources']))

    def test_missing_sources_remain_explicitly_pending(self):
        empty = self.base / 'empty'
        empty.mkdir()
        report = self.prepare(storage=empty)
        profile = json.loads(Path(report['generated_profile']).read_text())
        self.assertTrue(all(rule['sourceFolderPaths'] == [] for rule in profile['rules']))
        self.assertEqual(len(report['pending']), 4)

    def test_missing_storage_is_not_created(self):
        missing = self.base / 'missing'
        self.run_helper(storage=missing, expected=1)
        self.assertFalse(missing.exists())

    def test_shared_storage_symlink_is_resolved(self):
        alias = self.base / 'storage-link'
        try:
            alias.symlink_to(self.shared, target_is_directory=True)
        except OSError as exc:
            if getattr(exc, 'winerror', None) == 1314:
                self.skipTest('Windows sem permissão para criar links simbólicos.')
            raise
        report = self.run_helper(storage=alias)
        self.assertEqual(report['shared_root'], str(self.shared))


class ModelTests(unittest.TestCase):
    def profiles(self):
        return [json.loads(path.read_text()) for path in sorted((ROOT / 'modelos').glob('*.json'))]

    def test_generic_profiles_have_no_personal_sources_or_active_automations(self):
        profiles = self.profiles()
        self.assertEqual(len(profiles), 2)
        for profile in profiles:
            self.assertIsNone(profile['settings'])
            self.assertEqual(profile['history'], [])
            self.assertEqual(len(profile['rules']), 5)
            for rule in profile['rules']:
                self.assertEqual(rule['sourceFolderPaths'], [])
                self.assertFalse(rule['isEnabled'])
                self.assertIsNone(rule['schedule'])
                self.assertEqual(rule['operationMode'], 'MOVE')
                self.assertEqual(rule['conflictPolicy'], 'RENAME_SUFFIX')
                self.assertEqual(rule['minAgeDays'], 1)

    @unittest.skipUnless(shutil.which('java'), 'Java 11+ é necessário para validar o RegEx usado pelo FilePipe.')
    def test_java_filters_classify_without_overlap(self):
        cases = [
            ('entrada','comprovante_aluguel.PDF',1.5,'02_Financeiro'),
            ('entrada','fatura_cartao.jpg',1.5,'02_Financeiro'),
            ('entrada','RECIBO_loja.WEBP',1.5,'02_Financeiro'),
            ('entrada','fatura\ncartao.pdf',1.5,'02_Financeiro'),
            ('entrada','aula_03.pdf',1.5,'01_Documentos'),
            ('entrada','documento.docx',1.5,'01_Documentos'),
            ('entrada','relatório_saúde.ODT',1.5,'01_Documentos'),
            ('entrada','fatura_texto.docx',1.5,'01_Documentos'),
            ('entrada','boleto.mp3',1.5,'05_Midia'),
            ('entrada','foto.png',1.5,'05_Midia'),
            ('entrada','férias.MP4',1.5,'05_Midia'),
            ('entrada','pacote.zip',1.5,'00_Entrada'),
            ('entrada','LEIAME',1.5,'00_Entrada'),
            ('entrada','nome.',1.5,'00_Entrada'),
            ('entrada','arquivo.pdf\n',1.5,'00_Entrada'),
            ('entrada','comprovante.pdf.crdownload',1.5,None),
            ('entrada','arquivo.PART',1.5,None),
            ('entrada','arquivo.partial',1.5,None),
            ('entrada','arquivo.tmp',1.5,None),
            ('entrada','arquivo.temp',1.5,None),
            ('entrada','arquivo.download',1.5,None),
            ('entrada','.pending-123-video.mp4',1.5,None),
            ('entrada','.nomedia',1.5,None),
            ('entrada','novo.pdf',0.99,None),
            ('entrada','no_limite.pdf',1.0,'01_Documentos'),
            ('capturas','Screenshot.png',1.5,'04_Referencias'),
            ('capturas','Screenshot.png.tmp',1.5,None),
            ('capturas','captura_recibo.JPG',1.5,'04_Referencias'),
            ('capturas','outro.pdf',1.5,None),
            ('biblioteca','aula_03.pdf',1.5,None),
            ('fora','comprovante.pdf',1.5,None),
            ('entrada','COMPROVANTE_2.HEIC',1.5,'02_Financeiro'),
        ]
        profiles = self.profiles()
        patterns = sorted({pattern for profile in profiles for rule in profile['rules']
                           for pattern in rule['excludePatterns'] + ([rule['filenamePattern']] if rule['filenamePattern'] else [])})
        pairs = [(pattern, name) for pattern in patterns for _, name, _, _ in cases]
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            inputs = folder / 'patterns.tsv'
            encode = lambda value: base64.b64encode(value.encode()).decode()
            inputs.write_text(''.join(encode(p)+'\t'+encode(n)+'\n' for p,n in pairs))
            java = folder / 'RegexCheck.java'
            java.write_text('''import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.regex.Pattern;
public class RegexCheck {
 public static void main(String[] args) throws Exception {
  for (String line : Files.readAllLines(Path.of(args[0]), StandardCharsets.UTF_8)) {
   String[] parts=line.split("\\t",-1);
   String regex=new String(Base64.getDecoder().decode(parts[0]),StandardCharsets.UTF_8);
   String name=new String(Base64.getDecoder().decode(parts[1]),StandardCharsets.UTF_8);
   System.out.println(Pattern.compile(regex,Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE).matcher(name).find() ? "1" : "0");
  }
 }
}''')
            result = subprocess.run(['java', str(java), str(inputs)], capture_output=True, text=True, check=True)
        answers = result.stdout.splitlines()
        self.assertEqual(len(answers), len(pairs))
        matches = {pair: value == '1' for pair, value in zip(pairs, answers)}
        for profile in profiles:
            for source, name, age, expected in cases:
                with self.subTest(model=profile['rules'][0]['name'], name=repr(name), source=source):
                    hits = []
                    dot = name.rfind('.')
                    extension = '' if dot <= 0 or name.endswith('.') else name[dot+1:].lower()
                    for index, rule in enumerate(profile['rules']):
                        if source != ('capturas' if index == 4 else 'entrada'):
                            continue
                        if age < rule['minAgeDays']:
                            continue
                        if '*' not in rule['fileExtensions'] and extension not in rule['fileExtensions']:
                            continue
                        if rule['filenamePattern'] and not matches[(rule['filenamePattern'], name)]:
                            continue
                        if any(matches[(pattern, name)] for pattern in rule['excludePatterns']):
                            continue
                        hits.append(Path(rule['destinationFolderPath']).name)
                    self.assertLessEqual(len(hits), 1)
                    self.assertEqual(hits, [] if expected is None else [expected])


class DistributionTests(unittest.TestCase):
    def test_package_uses_only_generic_allowlisted_files(self):
        import zipfile
        spec = importlib.util.spec_from_file_location('package_builder', ROOT / 'scripts/build_package.py')
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            source = folder / 'source'
            for name in builder.FILES + ('templates/dispositivos.csv.example',):
                destination = source / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / name, destination)
            private = source / 'gerados/tablet/inventario.json'
            private.parent.mkdir(parents=True)
            private.write_text('PRIVATE_FIXTURE')
            with patch.object(builder, 'ROOT', source):
                output = builder.build(folder / 'release.zip')
            with zipfile.ZipFile(output) as archive:
                self.assertIsNone(archive.testzip())
                names = archive.namelist()
                self.assertIn('kit-storage-share/termux/preparar_android.py', names)
                self.assertIn('kit-storage-share/LEIA-ME.md', names)
                self.assertIn('kit-storage-share/dispositivos.csv', names)
                self.assertFalse(any('gerados/' in name for name in names))
                self.assertFalse(any('PRIVATE_FIXTURE' in archive.read(name).decode() for name in names))

    @unittest.skipUnless(shutil.which('git'), 'Git é necessário para verificar os padrões de exclusão.')
    def test_gitignore_excludes_device_data_but_keeps_templates(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            subprocess.run(['git','init','--quiet',str(folder)], check=True)
            shutil.copy2(ROOT / '.gitignore', folder / '.gitignore')
            private = ['gerados/tablet/perfil.json', 'inventario-tablet.json',
                       'backup/filepipe-tablet-LOCAL-2.json', 'dispositivos.csv', '.env']
            result = subprocess.run(['git','check-ignore','-z','--stdin'], input='\0'.join(private)+'\0',
                                    cwd=folder, text=True, capture_output=True)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(set(result.stdout.rstrip('\0').split('\0')), set(private))
            generic = subprocess.run(['git','check-ignore','modelos/filepipe-tablet-MODELO.json'],
                                     cwd=folder, capture_output=True)
            self.assertEqual(generic.returncode, 1)


if __name__ == '__main__':
    unittest.main()
