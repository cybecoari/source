#!/usr/bin/env python3
"""Altera o identificador do pacote em um APK descompilado pelo Apktool."""

import pathlib
import re
import shutil
import sys

if len(sys.argv) != 3:
    raise SystemExit(
        "Uso: rename_package.py DIRETORIO NOVO_PACOTE"
    )

root = pathlib.Path(sys.argv[1]).resolve()
new_pkg = sys.argv[2].strip()

# Valida o novo identificador
if not re.fullmatch(
    r"[a-z][a-z0-9_]*(\.[a-z][a-z0-9_]*)+",
    new_pkg
):
    raise SystemExit("Identificador de pacote inválido")

manifest = root / "AndroidManifest.xml"

if not manifest.is_file():
    raise SystemExit("AndroidManifest.xml não encontrado")

manifest_text = manifest.read_text(encoding="utf-8")

match = re.search(
    r'\bpackage="([^"]+)"',
    manifest_text
)

if not match:
    raise SystemExit("Pacote original não encontrado")

old_pkg = match.group(1)

if old_pkg == new_pkg:
    print("O pacote já possui esse identificador.")
    sys.exit(0)

old_path = old_pkg.replace(".", "/")
new_path = new_pkg.replace(".", "/")

print(f"Pacote original: {old_pkg}")
print(f"Novo pacote: {new_pkg}")

# Atualiza o AndroidManifest.xml
manifest_text = manifest_text.replace(old_pkg, new_pkg)
manifest.write_text(manifest_text, encoding="utf-8")

print("Manifest atualizado.")

# Atualiza arquivos Smali e XML
extensions = {".smali", ".xml"}

for file in root.rglob("*"):
    if not file.is_file() or file.suffix not in extensions:
        continue

    try:
        content = file.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        continue

    updated = content.replace(
        old_path, new_path
    ).replace(
        old_pkg, new_pkg
    )

    if updated != content:
        file.write_text(updated, encoding="utf-8")

print("Referências Smali e XML atualizadas.")

# Move as pastas do pacote dentro de cada diretório Smali
for smali_dir in root.glob("smali*"):
    if not smali_dir.is_dir():
        continue

    old_folder = smali_dir / old_path
    new_folder = smali_dir / new_path

    if old_folder.is_dir():
        if new_folder.exists():
            raise SystemExit(
                f"Já existe uma pasta de destino: {new_folder}"
            )

        new_folder.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        shutil.move(
            str(old_folder),
            str(new_folder)
        )

    print(f"Verificado: {smali_dir.name}")

print("Processo concluído.")
print(f"Pacote alterado: {old_pkg} -> {new_pkg}")