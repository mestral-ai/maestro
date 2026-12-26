#!/usr/bin/env python3
"""Instala o Maestro para o usuário atual, sem baixar dependências."""
import argparse
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
import zipapp
import zipfile

ROOT = Path(__file__).resolve().parent
OPTIONS = {
    "GPT / Codex": ("gpt", "codex", "chatgpt", "gpt / codex"),
    "Claude": ("claude", "claude code"),
    "Antigravity": ("antigravity",),
    "Muse": ("muse",),
    "Gemini": ("gemini", "gemini cli"),
    "Cursor": ("cursor",),
    "Copilot": ("copilot", "github copilot"),
    "Ollama": ("ollama",),
}
MARKER = "mestral-ai/maestro-v1"
ENTRY = """import sys
import zipfile
import maestro
with zipfile.ZipFile(sys.argv[0]) as archive:
    maestro.TEMPLATES_DIR = zipfile.Path(archive, 'templates/')
    raise SystemExit(maestro.main())
"""


def select(answer):
    aliases = {alias: name for i, (name, names) in enumerate(OPTIONS.items(), 1)
               for alias in (str(i), *names)}
    result = []
    for item in answer.split(","):
        name = aliases.get(item.strip().casefold())
        if not name:
            raise ValueError("Escolha números ou nomes da lista, separados por vírgulas.")
        if name not in result:
            result.append(name)
    return result


def install(folder, agents):
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / ("maestro.pyz" if os.name == "nt" else "maestro")
    if target.is_symlink():
        raise ValueError(f"Atalho existente preservado em {target}")
    if target.exists():
        try:
            with zipfile.ZipFile(target) as old:
                own = old.read("maestro-id").decode() == MARKER
        except (KeyError, zipfile.BadZipFile, UnicodeError):
            own = False
        if not own:
            raise ValueError(f"Outro programa já usa {target}. Escolha outra pasta com --bin.")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        build = Path(tmp) / "pacote"
        build.mkdir()
        shutil.copyfile(ROOT / "scripts/maestro.py", build / "maestro.py")
        templates = build / "templates"
        templates.mkdir()
        for filename in ["PLANO.md", "FILA.md", "ESTADO.md", "AGENTS.md", "CLAUDE.md"]:
            shutil.copyfile(ROOT / "templates" / filename, templates / filename)
        with (templates / "AGENTS.md").open("a", encoding="utf-8") as file:
            file.write("\n## Equipe configurada\n\n" + ", ".join(agents) + ".\n")
            file.write("Confirme a disponibilidade antes de delegar. Reserve cada tarefa para um único executor. "
                       "Peça revisão a outra IA selecionada ou a uma pessoa. Preserve as aprovações humanas.\n")
        (build / "__main__.py").write_text(ENTRY, encoding="utf-8")
        (build / "maestro-id").write_text(MARKER, encoding="utf-8")
        (build / "ias.json").write_text(json.dumps(agents), encoding="utf-8")
        artifact = Path(tmp) / "maestro.pyz"
        zipapp.create_archive(build, artifact, interpreter="/usr/bin/env python3")
        os.replace(artifact, target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ias", help="Exemplo: gpt,claude,antigravity,muse")
    parser.add_argument("--bin", type=Path, default=Path.home() / ".local/bin")
    args = parser.parse_args()
    try:
        if args.ias is None:
            print("Quais IAs você usa?")
            for i, name in enumerate(OPTIONS, 1):
                print(f"  {i}. {name}")
            while True:
                try:
                    agents = select(input("Nomes ou números separados por vírgula: "))
                    break
                except ValueError as exc:
                    print(exc)
        else:
            agents = select(args.ias)
        target = install(args.bin.expanduser().resolve(), agents)
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "Instalação cancelada.\n")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Maestro instalado em", target)
    print("IAs selecionadas:", ", ".join(agents))
    print("Para iniciar um projeto, na pasta desejada execute:")
    print(('python ' if os.name == 'nt' else '') + f'"{target}" init .')


if __name__ == "__main__":
    main()
