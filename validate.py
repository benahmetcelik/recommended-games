#!/usr/bin/env python3
"""Checks games.json before it is pushed. Every game reads this file at runtime, so a broken feed hides all promos.
Run: python3 validate.py   (exit code 1 and a list of problems when something is wrong)"""
import json
import os
import re
import struct
import sys
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED = {"id": str, "active": bool, "weight": int, "bundleId": str, "playStore": bool, "appStoreId": str,
            "icon": str, "title": dict, "tagline": dict}
OPTIONAL = {"countries": list, "languages": list, "startsAt": str, "endsAt": str, "maxImpressions": int,
            "minHours": (int, float)}
ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]{1,39}$")  # the backend counts promo events by this id
BUNDLE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$")
TEXT_LANGS = {"en", "tr"}  # languages the games' own UI has
REWARD_RE = re.compile(r"\b(free coins?|reward|bonus|gift|prize|bedava|ödül|hediye)\b", re.I)


def png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def day(s):
    try:
        return datetime.strptime(s, "%Y-%m-%d")
    except ValueError:
        return None


def check(feed):
    errors = []
    if not isinstance(feed, dict) or not isinstance(feed.get("version"), int) or not isinstance(feed.get("games"), list):
        return ['top level must be {"version": <int>, "games": [...]}']
    seen = {"id": set(), "bundleId": set(), "appStoreId": set()}
    for i, g in enumerate(feed["games"]):
        name = g.get("id", f"#{i}") if isinstance(g, dict) else f"#{i}"

        def err(msg):
            errors.append(f"{name}: {msg}")
        if not isinstance(g, dict):
            err("entry must be an object")
            continue
        for k, t in REQUIRED.items():
            if k not in g:
                err(f"missing {k}")
            elif not isinstance(g[k], t) or (t is int and isinstance(g[k], bool)):
                err(f"{k} has the wrong type")
        for k in g:
            if k not in REQUIRED and k not in OPTIONAL:
                err(f"unknown key {k} (typo?)")
            elif k in OPTIONAL and (not isinstance(g[k], OPTIONAL[k]) or isinstance(g[k], bool)):
                err(f"{k} has the wrong type")
        if any(e.startswith(name + ":") for e in errors):
            continue
        if not ID_RE.match(g["id"]):
            err("id must be lower-case letters, digits and dashes (2-40)")
        if not BUNDLE_RE.match(g["bundleId"]):
            err("bundleId is not a valid application id")
        if g["appStoreId"] and not g["appStoreId"].isdigit():
            err("appStoreId must be digits or empty")
        if g["weight"] < 1:
            err("weight must be 1 or more")
        if g["active"] and not g["playStore"] and not g["appStoreId"]:
            err("active but on neither store")
        for k in seen:
            if g[k] and g[k] in seen[k]:
                err(f"duplicate {k} {g[k]}")
            seen[k].add(g[k])
        if not g["icon"].startswith("https://"):
            path = os.path.join(HERE, g["icon"])
            if not os.path.isfile(path):
                err(f"icon file {g['icon']} is missing")
            elif png_size(path) != (256, 256):
                err(f"icon must be a 256x256 PNG, got {png_size(path)}")
        for k, limit in (("title", 30), ("tagline", 50)):
            text = g[k]
            if not isinstance(text.get("en"), str) or not text["en"].strip():
                err(f"{k}.en is required")
            for lang, v in text.items():
                if lang not in TEXT_LANGS:
                    err(f"{k}.{lang}: the games only show {sorted(TEXT_LANGS)}")
                elif not isinstance(v, str):
                    err(f"{k}.{lang} must be text")
                elif len(v) > limit:
                    err(f"{k}.{lang} is {len(v)} characters (max {limit})")
                elif REWARD_RE.search(v):
                    err(f"{k}.{lang} sounds like a reward for installing; that is not allowed")
        for c in g.get("countries", []):
            if not isinstance(c, str) or not re.match(r"^[A-Z]{2}$", c):
                err(f"country {c!r} must be two capital letters (TR, US)")
        for c in g.get("languages", []):
            if not isinstance(c, str) or not re.match(r"^[a-z]{2}$", c):
                err(f"language {c!r} must be two small letters (tr, en)")
        dates = {k: day(g[k]) for k in ("startsAt", "endsAt") if g.get(k)}
        for k, v in dates.items():
            if v is None:
                err(f"{k} must look like 2026-12-24")
        if dates.get("startsAt") and dates.get("endsAt") and dates["endsAt"] < dates["startsAt"]:
            err("endsAt is before startsAt")
        if g.get("maxImpressions", 0) < 0 or g.get("minHours", 0) < 0:
            err("maxImpressions and minHours cannot be negative")
    return errors


def main():
    try:
        feed = json.load(open(os.path.join(HERE, "games.json"), encoding="utf-8"))
    except ValueError as e:
        print("games.json is not valid JSON:", e)
        return 1
    errors = check(feed)
    for e in errors:
        print("ERROR", e)
    if not errors:
        print(f"valid: {len(feed['games'])} games, {sum(1 for g in feed['games'] if g['active'])} active")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
