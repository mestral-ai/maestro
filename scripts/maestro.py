#!/usr/bin/env python3
"""Maestro CLI — Orquestração simples por PLANO.md, ESTADO.md e FILA.md (stdlib puro)."""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
from datetime import datetime
from pathlib import Path

STALE_MINUTES = 45
DEFAULT_LIMIT = 5
MAX_FAILURES = 2
ROT_ESTADO_BYTES = 15_000
ROT_DONE_COUNT = 20

_STATUS_RE = re.compile(r"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?status(?:\*\*)?\s*:\s*(?:\*\*)?\s*(aprovado|rascunho)\b")
_CONT_RE = re.compile(r"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?modo\s+cont[ií]nuo(?:\*\*)?\s*:\s*(?:\*\*)?\s*(sim|nao|não|true|false|on|off)\b")
_LIMIT_RE = re.compile(r"(?im)^\s*(?:[-*]\s*)?(?:\*\*)?limite\s+seguido(?:\*\*)?\s*:\s*(?:\*\*)?\s*(\d+)\b")
_ITEM_RE = re.compile(r"^\s*-\s*\[([ xX~])\]\s*(.+?)\s*$")
_TAG_RE = re.compile(r"^\s*`?\[(AUTO|REVISAO|CODEX|NAVEGADOR|MUSE|HUMANO)\]`?", re.IGNORECASE)
_LOCK_RE = re.compile(r"`?\[EM_ANDAMENTO\s+(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2})\]`?")
_RISK_L1_RE = re.compile(r"`?\[L1\]`?|\b(deploy|dns|pagamento|billing|produ[cç][aã]o|git\s+push|chave|otp|senha|excluir|drop)\b", re.IGNORECASE)

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"


def _state_file(project: Path) -> Path:
    return project / ".maestro_state.json"


def _load_state(project: Path) -> dict:
    p = _state_file(project)
    if not p.is_file():
        return {"streak": 0, "consecutive_failures": 0}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return {
                "streak": int(data.get("streak") or 0),
                "consecutive_failures": int(data.get("consecutive_failures") or 0),
            }
    except (OSError, ValueError):
        pass
    return {"streak": 0, "consecutive_failures": 0}


def _atomic_write(path: Path, text: str, mode: int = 0o644) -> None:
    if path.exists():
        try:
            mode = stat.S_IMODE(path.stat().st_mode) or mode
        except OSError:
            pass
    tmp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    fd = os.open(str(tmp), os.O_WRONLY | os.O_CREAT | os.O_TRUNC | os.O_NOFOLLOW, mode)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
    except Exception:
        tmp.unlink(missing_ok=True)
        raise


def inspect_project(project: Path) -> dict:
    plano_p = project / "PLANO.md"
    estado_p = project / "ESTADO.md"
    fila_p = project / "FILA.md"

    plano_txt = plano_p.read_text(encoding="utf-8") if plano_p.is_file() else ""
    st_m = _STATUS_RE.search(plano_txt)
    status = st_m.group(1).lower() if st_m else ("ausente" if not plano_p.is_file() else "desconhecido")
    ct_m = _CONT_RE.search(plano_txt)
    continuous = bool(ct_m and ct_m.group(1).lower() in {"sim", "true", "on"})
    lm_m = _LIMIT_RE.search(plano_txt)
    limit = max(1, min(20, int(lm_m.group(1)))) if lm_m else DEFAULT_LIMIT

    counts = {"auto": 0, "revisao": 0, "navegador": 0, "humano": 0, "l1": 0, "running": 0, "stale": 0, "done": 0}
    now = datetime.now()
    next_auto = None

    if fila_p.is_file():
        for i, raw in enumerate(fila_p.read_text(encoding="utf-8").splitlines(), 1):
            m = _ITEM_RE.match(raw)
            if not m:
                continue
            marker, body = m.group(1), m.group(2).strip()
            if marker.lower() == "x":
                counts["done"] += 1
                continue
            tm = _TAG_RE.search(body)
            tag = tm.group(1).upper() if tm else "AUTO"
            if marker == "~":
                counts["running"] += 1
                lm = _LOCK_RE.search(body)
                if lm:
                    try:
                        age = int((now - datetime.strptime(lm.group(1), "%Y-%m-%d %H:%M")).total_seconds() // 60)
                        if age >= STALE_MINUTES:
                            counts["stale"] += 1
                    except ValueError:
                        pass
                continue
            if tag == "AUTO":
                counts["auto"] += 1
                if next_auto is None:
                    next_auto = {"line": i, "text": body}
            elif tag in {"REVISAO", "CODEX"}:
                counts["revisao"] += 1
            elif tag in {"NAVEGADOR", "MUSE"}:
                counts["navegador"] += 1
            elif tag == "HUMANO":
                counts["humano"] += 1
                if _RISK_L1_RE.search(body):
                    counts["l1"] += 1

    estado_bytes = estado_p.stat().st_size if estado_p.is_file() else 0
    return {
        "project": str(project),
        "plano_status": status,
        "approved": status == "aprovado",
        "continuous": continuous,
        "limit": limit,
        "counts": counts,
        "next_auto": next_auto,
        "estado_bytes": estado_bytes,
        "context_rot_warning": estado_bytes > ROT_ESTADO_BYTES or counts["done"] > ROT_DONE_COUNT,
    }


def cmd_init(project: Path) -> int:
    project.mkdir(parents=True, exist_ok=True)
    for fname in ("AGENTS.md", "CLAUDE.md", "PLANO.md", "ESTADO.md", "FILA.md"):
        dst = project / fname
        if dst.exists() or dst.is_symlink():
            print(f"Mantido (já existe): {dst}")
        else:
            with dst.open("xb") as file:
                file.write((TEMPLATES_DIR / fname).read_bytes())
            print(f"Criado: {dst}")
    print("\nPróximo passo: abra sua IA na pasta, preencha PLANO.md e mude para 'Status: aprovado' quando revisar.")
    return 0


def cmd_status(project: Path) -> int:
    print(json.dumps(inspect_project(project), ensure_ascii=False, indent=2))
    return 0


def cmd_gate(project: Path) -> int:
    info = inspect_project(project)
    st = _load_state(project)
    if not info["approved"]:
        out = {"allowed": False, "reason": "PLANO.md não aprovado."}
    elif not info["continuous"]:
        out = {"allowed": False, "reason": "Modo contínuo desligado no PLANO.md."}
    elif info["counts"]["running"] > 0:
        out = {"allowed": False, "reason": "Existe tarefa [~] em andamento."}
    elif st["consecutive_failures"] >= MAX_FAILURES:
        out = {"allowed": False, "reason": f"Pausado após {st['consecutive_failures']} falhas seguidas."}
    elif st["streak"] >= info["limit"]:
        out = {"allowed": False, "reason": f"Limite seguido atingido ({st['streak']}/{info['limit']})."}
    elif info["next_auto"] is None:
        out = {"allowed": False, "reason": "Nenhuma tarefa [AUTO] livre na FILA.md."}
    else:
        out = {"allowed": True, "reason": "Liberado.", "next_auto": info["next_auto"]}
    out.update({"streak": st["streak"], "limit": info["limit"], "failures": st["consecutive_failures"]})
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0 if out["allowed"] else 2


def cmd_compactar(project: Path, keep_done: int, dry_run: bool) -> int:
    fila_p = project / "FILA.md"
    hist_p = project / "FILA-HISTORICO.md"
    if not fila_p.is_file():
        print("FILA.md não encontrada.")
        return 1
    lines = fila_p.read_text(encoding="utf-8").splitlines()
    done_idxs = []
    in_done = False
    for i, ln in enumerate(lines):
        if ln.strip().startswith("## "):
            in_done = "conclu" in ln.casefold()
            continue
        if in_done and re.match(r"^\s*-\s*\[[xX]\]\s+", ln):
            done_idxs.append(i)
    keep_n = max(1, keep_done)
    if len(done_idxs) <= keep_n:
        print(json.dumps({"ok": True, "archived_count": 0, "kept_done": len(done_idxs)}, indent=2))
        return 0
    to_archive = set(done_idxs[keep_n:])
    archived = [lines[i] for i in done_idxs[keep_n:]]
    kept = [ln for i, ln in enumerate(lines) if i not in to_archive]
    if not dry_run:
        stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
        base_hist = hist_p.read_text(encoding="utf-8") if hist_p.is_file() else "# Histórico da Fila\n"
        _atomic_write(hist_p, base_hist.rstrip() + f"\n\n## Arquivado em {stamp} ({len(archived)} itens)\n" + "\n".join(archived) + "\n")
        _atomic_write(fila_p, "\n".join(kept).rstrip() + "\n")
    print(json.dumps({"ok": True, "archived_count": len(archived), "kept_done": keep_n, "dry_run": dry_run}, indent=2))
    return 0


def main() -> int:
    p = argparse.ArgumentParser(prog="maestro", description="Orquestração simples de agentes por Markdown.")
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in ("init", "status", "gate"):
        sp = sub.add_parser(name)
        sp.add_argument("pasta", nargs="?", default=".")
    cp = sub.add_parser("compactar")
    cp.add_argument("pasta", nargs="?", default=".")
    cp.add_argument("--manter", type=int, default=10)
    cp.add_argument("--dry-run", action="store_true")
    args = p.parse_args()
    folder = Path(args.pasta).expanduser().resolve()
    if args.cmd == "init":
        return cmd_init(folder)
    if args.cmd == "status":
        return cmd_status(folder)
    if args.cmd == "gate":
        return cmd_gate(folder)
    return cmd_compactar(folder, args.manter, bool(args.dry_run))


if __name__ == "__main__":
    raise SystemExit(main())
