#!/usr/bin/env python3
"""Personaliza o nome e a credencial de um APK descompilado."""

import pathlib
import re
import sys

if len(sys.argv) != 4:
    raise SystemExit(
        "Uso: customize.py DIRETORIO NOME_APP CREDENCIAL"
    )

root = pathlib.Path(sys.argv[1]).resolve()
app_name = sys.argv[2]
credential = sys.argv[3].strip()

manifest = root / "AndroidManifest.xml"
credential_file = root / "assets" / "config" / "credential.txt"

if not app_name.strip():
    raise SystemExit("Nome do app vazio")

if "\n" in app_name or "\r" in app_name:
    raise SystemExit("Nome do app inválido")

if credential:
    if "\n" in credential or "\r" in credential or "\x00" in credential:
        raise SystemExit("Credencial inválida")

    if len(credential) > 200:
        raise SystemExit("Credencial longa demais")

    if not re.fullmatch(r"[A-Za-z0-9_\-.=]+", credential):
        raise SystemExit("Credencial contém caracteres não permitidos")

if not manifest.is_file():
    raise SystemExit("AndroidManifest.xml não encontrado")

def xml_escape(value):
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )

manifest_text = manifest.read_text(encoding="utf-8")

pattern = re.compile(
    r'(android:label=")((?!@string/)[^"]*)(")'
)

new_text, count = pattern.subn(
    lambda match: match.group(1)
    + xml_escape(app_name)
    + match.group(3),
    manifest_text
)

if count == 0:
    raise SystemExit(
        "Nenhum android:label literal foi encontrado"
    )

manifest.write_text(new_text, encoding="utf-8")

print(f"OK: nome alterado para {app_name}")

if credential and credential_file.is_file():
    credential_file.write_text(
        credential,
        encoding="utf-8"
    )
    print("OK: credencial atualizada")
elif credential:
    print("AVISO: arquivo de credencial não encontrado")
else:
    print("OK: nenhuma credencial informada")
