#!/usr/bin/env python3
"""Generate the predefined model YAMLs from the live CLoD catalog.

Sources:
  https://app.clod.io/models.json   (display names, capabilities, prices)
  https://api.clod.io/v1/models     (modality, context length)

Usage:
  python scripts/generate_models.py          # rewrite models/*/*.yaml
  python scripts/generate_models.py --check  # exit 1 if files drift from live catalog
"""

import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG_URL = "https://app.clod.io/models.json"
API_MODELS_URL = "https://api.clod.io/v1/models"


def fetch(url: str):
    req = urllib.request.Request(
        url, headers={"User-Agent": "dify-clod-plugin-generator"}
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def q(s: str) -> str:
    return "'" + str(s).replace("'", "''") + "'"


def price(model: dict, key: str):
    for p in model["pricing"]["prices"]:
        if p["key"] == key:
            return p["price"]
    return None


def fmt_price(v) -> str:
    return q(f"{float(v):g}")


def llm_yaml(m: dict, api: dict) -> str:
    caps = m["capabilities"]
    ctx = m.get("context_size") or api.get("context_length")
    features = []
    if caps.get("tools"):
        features += ["tool-call", "multi-tool-call", "stream-tool-call"]
    if caps.get("vision"):
        features.append("vision")
    label = m["display_name"] + (" (free tier)" if m.get("free") else "")
    out = [f"model: {m['id']}", "label:", f"  en_US: {q(label)}", "model_type: llm"]
    if features:
        out.append("features:")
        out += [f"  - {f}" for f in features]
    out += [
        "model_properties:",
        "  mode: chat",
        f"  context_size: {int(ctx)}",
        "parameter_rules:",
    ]
    out += [
        "  - name: temperature",
        "    use_template: temperature",
        "  - name: top_p",
        "    use_template: top_p",
        "  - name: presence_penalty",
        "    use_template: presence_penalty",
        "  - name: frequency_penalty",
        "    use_template: frequency_penalty",
        "  - name: max_tokens",
        "    use_template: max_tokens",
        "    default: 4096",
        "    min: 1",
    ]
    max_out = m.get("max_output_tokens") or (
        api.get("max_output_tokens")
        if (api.get("max_output_tokens") or 0) > 0
        else None
    )
    if max_out:
        out.append(f"    max: {int(max_out)}")
    if caps.get("json_mode"):
        out += [
            "  - name: response_format",
            "    label:",
            "      en_US: Response Format",
            "    type: string",
            "    required: false",
            "    options:",
            "      - text",
            "      - json_object",
        ]
    inp, outp = price(m, "input_per_1m_tokens"), price(m, "output_per_1m_tokens")
    out += [
        "pricing:",
        f"  input: {fmt_price(inp)}",
        f"  output: {fmt_price(outp)}",
        "  unit: '0.000001'",
        "  currency: USD",
    ]
    return "\n".join(out) + "\n"


def embedding_yaml(m: dict) -> str:
    out = [
        f"model: {m['id']}",
        "label:",
        f"  en_US: {q(m['display_name'])}",
        "model_type: text-embedding",
        "model_properties:",
        f"  context_size: {int(m.get('context_size') or 8192)}",
        "  max_chunks: 32",
        "pricing:",
        f"  input: {fmt_price(price(m, 'input_per_1m_tokens'))}",
        "  unit: '0.000001'",
        "  currency: USD",
    ]
    return "\n".join(out) + "\n"


def filename(model_id: str) -> str:
    return model_id.replace("/", "__") + ".yaml"


def build() -> dict[Path, str]:
    catalog = fetch(CATALOG_URL)["models"]
    api = {m["id"]: m for m in fetch(API_MODELS_URL)["data"]}
    files: dict[Path, str] = {}
    order = []
    for m in sorted(catalog, key=lambda x: x["id"]):
        a = api.get(m["id"])
        if a is None or m.get("deprecated"):
            continue
        if a.get("modality") == "chat":
            files[ROOT / "models" / "llm" / filename(m["id"])] = llm_yaml(m, a)
            order.append(m["id"])
        elif a.get("modality") == "embedding":
            files[ROOT / "models" / "text_embedding" / filename(m["id"])] = (
                embedding_yaml(m)
            )
    # Free models first in the picker, then alphabetical.
    free = {m["id"] for m in catalog if m.get("free")}
    order = sorted(order, key=lambda i: (i not in free, i))
    files[ROOT / "models" / "llm" / "_position.yaml"] = "".join(
        f"- {q(i)}\n" for i in order
    )
    return files


def main() -> int:
    check = "--check" in sys.argv
    files = build()
    drift = []
    for d in (ROOT / "models" / "llm", ROOT / "models" / "text_embedding"):
        for p in d.glob("*.yaml"):
            if p not in files:
                drift.append(f"stale file: {p.relative_to(ROOT)}")
                if not check:
                    p.unlink()
    for p, content in files.items():
        if not p.exists() or p.read_text() != content:
            drift.append(f"changed: {p.relative_to(ROOT)}")
            if not check:
                p.write_text(content)
    if check and drift:
        print("\n".join(drift))
        return 1
    print(f"{len(files)} model files {'checked, in sync' if check else 'written'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
