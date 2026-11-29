"""Import the existing public player portraits, checking every source chunk."""
import base64
import concurrent.futures
import hashlib
import json
import struct
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = json.loads((ROOT / "scripts/photo-source.json").read_text())
INDEX = base64.b64decode(SOURCE["index_base64"], validate=True)
OUTPUT = ROOT / "photos"


def entries():
    if len(INDEX) != SOURCE["count"] * 12:
        raise ValueError("Invalid portrait index length")
    grouped = [[] for _ in SOURCE["chunks"]]
    seen = set()
    for offset in range(0, len(INDEX), 12):
        player = struct.unpack_from(">I", INDEX, offset)[0]
        chunk = INDEX[offset + 4]
        start = struct.unpack_from(">I", INDEX, offset + 5)[0]
        size = int.from_bytes(INDEX[offset + 9:offset + 12], "big")
        if player in seen or player <= 0 or chunk >= len(grouped) or size == 0:
            raise ValueError("Invalid portrait index")
        seen.add(player)
        grouped[chunk].append((player, start, size))
    return grouped


def import_chunk(item):
    chunk_number, records = item
    info = SOURCE["chunks"][chunk_number]
    request = urllib.request.Request(
        SOURCE["source"] + info["sha256"],
        headers={"User-Agent": "BFMODS-Portrait-Migration/1"},
    )
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                data = response.read(info["size"] + 1)
            if len(data) != info["size"] or hashlib.sha256(data).hexdigest() != info["sha256"]:
                raise ValueError("Source content failed integrity verification")
            break
        except (OSError, ValueError):
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)
    total = 0
    for player, start, size in records:
        portrait = data[start:start + size]
        if len(portrait) != size or not portrait.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError(f"Invalid PNG for player {player}")
        folder = OUTPUT / str(player % 100)
        folder.mkdir(parents=True, exist_ok=True)
        path = folder / f"{player}.png"
        if path.exists() and path.read_bytes() != portrait:
            raise ValueError(f"An existing photo has changed: {player}")
        path.write_bytes(portrait)
        total += len(portrait)
    print(f"Verified chunk {chunk_number + 1}/{len(SOURCE['chunks'])}", flush=True)
    return len(records), total


def main():
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(import_chunk, enumerate(entries())))
    count = sum(count for count, _ in results)
    if count != SOURCE["count"] or len(list(OUTPUT.glob("*/*.png"))) != count:
        raise ValueError("Portrait count mismatch")
    summary = {
        "count": count,
        "bytes": sum(size for _, size in results),
        "format": "png",
        "path": "photos/{player_id_mod_100}/{player_id}.png",
    }
    (OUTPUT / "catalog.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
