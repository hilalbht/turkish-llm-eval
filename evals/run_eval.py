"""Gerçek modelle değerlendirme: veri setindeki her metni servise özetletir ve kontrollerden geçirir.

Kullanım (Ollama açık olmalı):
    python -m evals.run_eval                      # varsayılan model
    python -m evals.run_eval --model llama3.1:8b  # başka bir model
    python -m evals.run_eval --limit 5            # hızlı deneme

Çıktılar results/ klasörüne yazılır:
    <tarih>_<model>_<prompt>.json  -> tüm ayrıntılar (her metin, özet, kontrol sonuçları, süre)
    latest.md                      -> okunabilir özet tablo
"""

import argparse
import json
import os
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

from fastapi.testclient import TestClient

from evals.checks import run_all_checks

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET = ROOT / "data" / "eval_set.jsonl"
RESULTS_DIR = ROOT / "results"


def load_dataset(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def evaluate(rows: list[dict]) -> dict:
    from app.main import app  # model adı ortam değişkeninden okunduğu için burada içe aktarıyoruz

    client = TestClient(app)
    items = []
    for i, row in enumerate(rows, 1):
        start = time.time()
        r = client.post("/summarize", json={"text": row["text"], "max_sentences": row["max_sentences"]})
        seconds = round(time.time() - start, 2)

        if r.status_code != 200:
            items.append({**row, "status": r.status_code, "summary": None, "seconds": seconds, "checks": []})
            print(f"[{i}/{len(rows)}] {row['id']}: HTTP {r.status_code} ✗")
            continue

        body = r.json()
        checks = run_all_checks(body["summary"], row["text"], row["max_sentences"])
        ok = all(c.passed for c in checks)
        items.append(
            {
                **row,
                "status": 200,
                "summary": body["summary"],
                "model": body["model"],
                "prompt_version": body["prompt_version"],
                "seconds": seconds,
                "passed": ok,
                "checks": [c.__dict__ for c in checks],
            }
        )
        print(f"[{i}/{len(rows)}] {row['id']}: {'✓' if ok else '✗'} ({seconds} sn)")
    return {"created_at": datetime.now().isoformat(timespec="seconds"), "items": items}


def summarize_results(run: dict) -> dict:
    items = run["items"]
    ok_items = [it for it in items if it["status"] == 200]
    per_check = defaultdict(lambda: [0, 0])  # isim -> [geçen, toplam]
    for it in ok_items:
        for c in it["checks"]:
            per_check[c["name"]][1] += 1
            per_check[c["name"]][0] += c["passed"]
    return {
        "total": len(items),
        "http_errors": len(items) - len(ok_items),
        "fully_passed": sum(it.get("passed", False) for it in items),
        "avg_seconds": round(sum(it["seconds"] for it in ok_items) / max(len(ok_items), 1), 2),
        "per_check": {k: {"passed": v[0], "total": v[1]} for k, v in per_check.items()},
    }


def to_markdown(run: dict, stats: dict) -> str:
    first = next((it for it in run["items"] if it["status"] == 200), {})
    lines = [
        f"# Değerlendirme sonucu — {run['created_at']}",
        "",
        f"- Model: `{first.get('model', '?')}` · Prompt: `{first.get('prompt_version', '?')}`",
        f"- Tüm kontrolleri geçen: **{stats['fully_passed']}/{stats['total']}**"
        f" · HTTP hatası: {stats['http_errors']} · Ortalama süre: {stats['avg_seconds']} sn",
        "",
        "| Kontrol | Geçen | Oran |",
        "|---|---|---|",
    ]
    for name, s in stats["per_check"].items():
        lines.append(f"| {name} | {s['passed']}/{s['total']} | {s['passed'] / max(s['total'], 1):.0%} |")

    failed = [it for it in run["items"] if not it.get("passed", False)]
    if failed:
        lines += ["", "## Kalan örnekler", "", "| id | Kalan kontrol | Özet |", "|---|---|---|"]
        for it in failed:
            bad = ", ".join(f"{c['name']} ({c['detail']})" for c in it["checks"] if not c["passed"])
            summary = (it["summary"] or f"HTTP {it['status']}").replace("|", "\\|").replace("\n", " ")
            lines.append(f"| {it['id']} | {bad or 'HTTP hatası'} | {summary} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Özetleyiciyi gerçek modelle değerlendir")
    parser.add_argument("--model", help="Ollama model adı (varsayılan: MODEL_NAME ya da qwen2.5:7b)")
    parser.add_argument("--dataset", type=Path, default=DEFAULT_DATASET)
    parser.add_argument("--limit", type=int, help="Sadece ilk N metni değerlendir")
    args = parser.parse_args()

    if args.model:
        os.environ["MODEL_NAME"] = args.model

    rows = load_dataset(args.dataset)[: args.limit]
    run = evaluate(rows)
    stats = summarize_results(run)
    run["stats"] = stats

    RESULTS_DIR.mkdir(exist_ok=True)
    first = next((it for it in run["items"] if it["status"] == 200), {})
    tag = f"{first.get('model', 'model')}_{first.get('prompt_version', 'v')}".replace(":", "-").replace("/", "-")
    stamp = datetime.now().strftime("%Y%m%d-%H%M")
    (RESULTS_DIR / f"{stamp}_{tag}.json").write_text(json.dumps(run, ensure_ascii=False, indent=2), encoding="utf-8")
    md = to_markdown(run, stats)
    (RESULTS_DIR / "latest.md").write_text(md, encoding="utf-8")
    print("\n" + md)


if __name__ == "__main__":
    main()
