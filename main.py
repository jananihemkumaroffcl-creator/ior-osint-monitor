import argparse, json
from datetime import datetime, timezone
from pathlib import Path
from osint.analyze import analyze, dedupe, relevant
from osint.collect import collect
from osint.report import tactical, strategic

def main():
    ap = argparse.ArgumentParser(description="OSINT monitor")
    ap.add_argument("--demo", action="store_true", help="use synthetic sample data, no network")
    args = ap.parse_args()
    root = Path(__file__).parent
    cfg = json.loads((root / "config.json").read_text())
    store = root / "data" / ("sample.jsonl" if args.demo else "items.jsonl")
    old = [json.loads(l) for l in store.read_text().splitlines()] if store.exists() else []
    if args.demo:
        raw, now = old, datetime(2026, 12, 23, 6, tzinfo=timezone.utc)
    else:
        raw, now = old + collect(cfg), datetime.now(timezone.utc)
    items = [i for i in (analyze(x, cfg) for x in dedupe(raw)) if relevant(i)]
    if not args.demo:
        store.write_text("".join(json.dumps(i) + "\n" for i in items))
    out = root / "reports" / ("demo" if args.demo else "latest")
    out.mkdir(parents=True, exist_ok=True)
    for name, fn in (("tactical", tactical), ("strategic", strategic)):
        (out / f"{name}.md").write_text(fn(items, cfg["region"], now))
    print(f"{len(items)} relevant items -> {out}")

if __name__ == "__main__":
    main()
