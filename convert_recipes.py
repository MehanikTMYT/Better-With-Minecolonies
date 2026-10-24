#!/usr/bin/env python3
"""Convert Better With Minecolonies recipes from 1.21.1 format to MC 26.1.2 format.

Mapping (verified against vanilla 26.1.2 codecs in mc-sources-26.1.2 and
NeoForge 26.1.2.122 sources):
 - ingredient objects {"item": "x"} -> plain string "x"   (HolderSetCodec compact list)
 - ingredient objects {"tag": "x"} -> plain string "#x"   (TagKey.hashedCodec)
 - ingredient arrays -> arrays of strings (holderset homogenous list)
 - result {"item":..} -> {"id":..} (ItemStackTemplate MAP_CODEC)
 - smelting "cookingTime" -> "cookingtime" (AbstractCookingRecipe codec)
 - condition {"type": "neoforge:item_exists", "item": X} -> {"type": "neoforge:registered", "value": X}
   (ItemExistsCondition was removed; RegisteredCondition defaults registry=ITEM)
"""
import json
import os
import sys

ROOT = "src/main/resources/data/betterwithminecolonies/recipe"
ALLOWED_CONDITION_TYPES = {
    "neoforge:and", "neoforge:never", "neoforge:registered", "neoforge:mod_loaded",
    "neoforge:not", "neoforge:or", "neoforge:tag_empty", "neoforge:always",
    "neoforge:feature_flags_enabled",
}
ALLOWED_TOP_FIELDS = {
    "type", "result", "category", "group", "show_notification", "pattern", "key",
    "ingredients", "ingredient", "experience", "cookingtime", "neoforge:conditions",
}

totals = {"files": 0, "item_str": 0, "tag_str": 0, "result_id": 0, "conditions": 0, "cookingtime": 0}
errors = []


def conv_ingredient(v, ctx):
    if isinstance(v, dict):
        if "item" in v and "tag" in v:
            errors.append((ctx, "mixed item+tag ingredient: " + json.dumps(v)))
            return v
        if "item" in v:
            extra = {k: v[k] for k in v if k not in ("item",)}
            if extra:
                errors.append((ctx, "item ingredient with extra keys: " + json.dumps(v)))
                return v
            totals["item_str"] += 1
            return v["item"]
        if "tag" in v:
            extra = {k: v[k] for k in v if k not in ("tag",)}
            if extra:
                errors.append((ctx, "tag ingredient with extra keys: " + json.dumps(v)))
                return v
            totals["tag_str"] += 1
            return "#" + v["tag"]
        return v
    if isinstance(v, list):
        return [conv_ingredient(x, ctx) for x in v]
    return v


def conv_result(r, ctx):
    if isinstance(r, dict):
        if "item" in r and "id" not in r:
            totals["result_id"] += 1
            nr = {"id": r["item"]}
            for k in ("count", "components", "nbt"):
                if k in r:
                    nr[k] = r[k]
            return nr
        if "id" in r:
            return r
        # bare dict without hdr id, e.g. {"item","count"}? covered above; else flag
        errors.append((ctx, "result without id: " + json.dumps(r)))
        return r
    if isinstance(r, str):
        return r
    errors.append((ctx, "result of bad type: " + json.dumps(r)))
    return r


def conv_conditions(conds, ctx):
    out = []
    for c in conds:
        if not isinstance(c, dict) or "type" not in c:
            errors.append((ctx, "malformed condition: " + json.dumps(c)))
            out.append(c)
            continue
        t = c["type"]
        if t == "neoforge:item_exists":
            if "item" in c and set(c.keys()) <= {"type", "item"}:
                totals["conditions"] += 1
                out.append({"type": "neoforge:registered", "value": c["item"]})
            else:
                errors.append((ctx, "item_exists with extra keys: " + json.dumps(c)))
                out.append(c)
        elif t not in ALLOWED_CONDITION_TYPES:
            errors.append((ctx, "unknown condition type: " + t))
            out.append(c)
        else:
            out.append(c)
    return out


def check_names(s, ctx, ids):
    if isinstance(s, str) and s:
        ids.add(s[1:] if s.startswith("#") else s)


def main():
    if not os.path.isdir(ROOT):
        print("FATAL: missing " + ROOT, file=sys.stderr)
        sys.exit(2)
    files = []
    for dirpath, _, filenames in os.walk(ROOT):
        for fn in sorted(filenames):
            if fn.endswith(".json"):
                files.append(os.path.join(dirpath, fn))
    ids = set()
    for path in files:
        ctx = os.path.relpath(path, "src/main/resources/data/betterwithminecolonies")
        with open(path, "r", encoding="utf-8") as fp:
            d = json.load(fp)
        t = d.get("type", "")
        if t == "minecraft:crafting_shaped":
            key = d.get("key", {})
            if not isinstance(key, dict):
                errors.append((ctx, "key not a dict"))
            else:
                d["key"] = {k: conv_ingredient(v, ctx + ":key." + k) for k, v in key.items()}
                for k, v in d["key"].items():
                    check_names(v, ctx + ":key." + k, ids)
            pat = d.get("pattern")
            if isinstance(pat, list):
                widths = {len(row) for row in pat if isinstance(row, str)}
                if len(widths) > 1:
                    errors.append((ctx, "pattern rows differ in width"))
                if max(len(r) for r in pat if isinstance(r, str)) > 3:
                    errors.append((ctx, "pattern too wide"))
                if len(pat) > 3:
                    errors.append((ctx, "pattern too tall"))
                for row in pat:
                    if not isinstance(row, str):
                        errors.append((ctx, "pattern row not string"))
        elif t == "minecraft:crafting_shapeless":
            if "ingredients" in d:
                d["ingredients"] = conv_ingredient(d["ingredients"], ctx + ":ingredients")
                for v in d["ingredients"]:
                    check_names(v, ctx + ":ingredients", ids)
                if isinstance(d["ingredients"], list) and len(d["ingredients"]) > 9:
                    errors.append((ctx, "shapeless with >9 ingredients"))
        elif t.startswith("minecraft:") and t in ("minecraft:smelting", "minecraft:blasting", "minecraft:smoking", "minecraft:campfire_cooking"):
            if "ingredient" in d:
                d["ingredient"] = conv_ingredient(d["ingredient"], ctx + ":ingredient")
                check_names(d["ingredient"], ctx + ":ingredient", ids)
            if "cookingTime" in d:
                totals["cookingtime"] += 1
                d["cookingtime"] = d.pop("cookingTime")
        elif t:
            errors.append((ctx, "unhandled recipe type: " + t))
        if "result" in d:
            d["result"] = conv_result(d["result"], ctx + ":result")
            check_names(d["result"].get("id") if isinstance(d["result"], dict) else d["result"], ctx + ":result", ids)
        if "neoforge:conditions" in d:
            d["neoforge:conditions"] = conv_conditions(d["neoforge:conditions"], ctx + ":conditions")
        unknown = set(d.keys()) - ALLOWED_TOP_FIELDS
        if unknown:
            errors.append((ctx, "unknown top-level fields: " + ", ".join(sorted(unknown))))
        with open(path, "w", encoding="utf-8", newline="\n") as fp:
            json.dump(d, fp, indent=2, ensure_ascii=False)
            fp.write("\n")
        totals["files"] += 1
    print("converted files:", totals["files"])
    print("item->string:", totals["item_str"])
    print("tag->#string:", totals["tag_str"])
    print("result item->id:", totals["result_id"])
    print("conditions item_exists->registered:", totals["conditions"])
    print("cookingTime->cookingtime:", totals["cookingtime"])
    print("distinct referenced ids:", len(ids))
    if errors:
        print("ERRORS:")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("OK")


if __name__ == "__main__":
    main()
