#!/usr/bin/env python3
"""Reproducible OSD-569 CBC provenance check; stdlib only.

This tool does NOT claim authenticity until a primary NASA-hosted download is
obtained and compared byte-for-byte to a separately fetched public mirror.
Do not commit raw human-subject data or interpret NLR clinically.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import pathlib
import sys
import urllib.parse
import urllib.request

DATASET = "OSD-569"
FILENAME = "LSDS-7_Complete_Blood_Count_CBC_TRANSFORMED.csv"
NASA_FILES_API = "https://osdr.nasa.gov/osdr/data/osd/files/569"
NASA_DOWNLOAD = "https://osdr.nasa.gov/geode-py/ws/studies/OSD-569/download?" + urllib.parse.urlencode({
    "source": "datamanager", "file": FILENAME
})
MIRROR = "https://raw.githubusercontent.com/ibeastmanish/ASCLEPIUS/main/data/raw/" + FILENAME
EXPECTED_C001 = {
    "C001_whole-blood_L-92_cbc": (2349, 2241),
    "C001_whole-blood_L-44_cbc": (2998, 1859),
    "C001_whole-blood_L-3_cbc": (3570, 2667),
    "C001_whole-blood_R+1_cbc": (2685, 1640),
}
N_COL = "absolute_neutrophils_value_cells_per_microliter"
L_COL = "absolute_lymphocytes_value_cells_per_microliter"
MAX_BYTES = 3_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def get_bytes(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": "IMMUNOTRACK-source-verification/1.0", "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as reply:
        data = reply.read(MAX_BYTES + 1)
        final_url = reply.geturl()
    if len(data) > MAX_BYTES:
        raise ValueError("NASA/Mirror response larger than 3MB safety limit")
    if not final_url.startswith("https://"):
        raise ValueError("Non-HTTPS final download URL")
    return data, final_url


def find_remote_urls(value):
    """Locate named official file URL from nested NASA API JSON."""
    found = []
    def walk(node):
        if isinstance(node, dict):
            names = " ".join(str(node.get(k, "")) for k in ("file_name", "filename", "name", "file"))
            remote = node.get("remote_url")
            if isinstance(remote, str) and (FILENAME in remote or FILENAME in names):
                url = urllib.parse.urljoin("https://osdr.nasa.gov", remote)
                if urllib.parse.urlparse(url).hostname == "osdr.nasa.gov":
                    found.append(url)
            for sub in node.values():
                walk(sub)
        elif isinstance(node, list):
            for sub in node: walk(sub)
    walk(value)
    return list(dict.fromkeys(found))


def download_official():
    attempts = []
    candidates = []
    try:
        metadata_bytes, _ = get_bytes(NASA_FILES_API, timeout=15)
        candidates = find_remote_urls(json.loads(metadata_bytes.decode("utf-8-sig")))
        attempts.append({"url": NASA_FILES_API, "result": "metadata received", "matching_files": len(candidates)})
    except (Exception) as exc:
        attempts.append({"url": NASA_FILES_API, "result": type(exc).__name__ + ": " + str(exc)[:180]})
    # NASA's documented GEODE download URL pattern; use only after trying its file API.
    candidates.append(NASA_DOWNLOAD)
    for url in dict.fromkeys(candidates):
        try:
            data, final_url = get_bytes(url)
            validate_cbc(data)
            return data, url, final_url, attempts
        except (Exception) as exc:
            attempts.append({"url": url, "result": type(exc).__name__ + ": " + str(exc)[:180]})
    raise RuntimeError("Unable to retrieve and validate primary NASA CSV; attempted: " + json.dumps(attempts))


def validate_cbc(data):
    """Return exact target rows after validating source column names and nonduplicate sample IDs."""
    if len(data) > MAX_BYTES:
        raise ValueError("CSV exceeds maximum size")
    try:
        source = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("CSV is not UTF-8") from exc
    reader = csv.DictReader(io.StringIO(source, newline=""))
    if not reader.fieldnames or not {"Sample Name", N_COL, L_COL}.issubset(set(reader.fieldnames)):
        raise ValueError("Expected transformed CBC columns not present")
    values = {}
    for row in reader:
        sample_id = row.get("Sample Name")
        if sample_id in EXPECTED_C001:
            if sample_id in values:
                raise ValueError("Duplicate source sample ID: " + sample_id)
            try:
                n = float(row[N_COL])
                l = float(row[L_COL])
                if not n.is_integer() or not l.is_integer() or n < 0 or l <= 0:
                    raise ValueError("Invalid absolute differential counts")
                n, l = int(n), int(l)
            except (ValueError, TypeError) as exc:
                raise ValueError("Invalid CBC measurement for " + sample_id) from exc
            values[sample_id] = {"neutrophils_cells_per_uL": n, "lymphocytes_cells_per_uL": l, "nlr": n / l}
    if set(values) != set(EXPECTED_C001):
        raise ValueError("Missing C001 target sample(s): " + ", ".join(sorted(set(EXPECTED_C001) - set(values))))
    for sample_id, expected in EXPECTED_C001.items():
        actual = values[sample_id]
        if (actual["neutrophils_cells_per_uL"], actual["lymphocytes_cells_per_uL"]) != expected:
            raise ValueError("Source value mismatch for " + sample_id)
    return values


def perform(args):
    result = {
        "checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "dataset": DATASET,
        "filename": FILENAME,
        "status": "INCOMPLETE",
        "primary_authenticity": "NOT VERIFIED",
        "mirror_equality": "NOT CHECKED",
        "scientific_scope": "Sample counts/NLR arithmetic only; no clinical validation",
    }
    if args.nasa_file:
        primary = pathlib.Path(args.nasa_file).read_bytes()
        result["primary_acquisition"] = "LOCAL_FILE; cannot establish NASA origin by this script"
    elif args.download_official:
        primary, requested, actual_url, attempts = download_official()
        result["primary_acquisition"] = "NASA_OFFICIAL_DOWNLOAD"
        result["official_requested_url"] = requested
        # AWS redirect URLs may contain short-lived signed credentials; never put query tokens in public CI logs/artifacts.
        redirect = urllib.parse.urlsplit(actual_url)
        result["official_final_host"] = redirect.hostname
        result["official_final_path"] = redirect.path
        result["official_api_attempts"] = attempts
    else:
        raise ValueError("Choose --download-official or --nasa-file")
    result["primary_sha256"] = digest(primary)
    result["primary_bytes"] = len(primary)
    result["target_rows"] = validate_cbc(primary)
    result["primary_authenticity"] = "NASA-URL-RETRIEVED" if args.download_official else "LOCAL_ORIGIN_UNVERIFIED"
    if args.mirror_file:
        mirror = pathlib.Path(args.mirror_file).read_bytes()
        result["mirror_acquisition"] = "LOCAL_FILE"
    elif args.fetch_mirror:
        mirror, mirror_url = get_bytes(MIRROR)
        result["mirror_acquisition"] = mirror_url
    else:
        return result
    result["mirror_sha256"] = digest(mirror)
    result["mirror_bytes"] = len(mirror)
    # Require mirror sample content to parse too, so matching bytes are not just a misleading digest.
    validate_cbc(mirror)
    result["mirror_equality"] = "BYTE_FOR_BYTE_MATCH" if mirror == primary else "MISMATCH"
    if args.download_official and mirror == primary:
        result["status"] = "VERIFIED_BYTE_MATCH_FROM_OFFICIAL_NASA_ENDPOINT"
    else:
        result["status"] = "PARTIAL_ONLY"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sources = parser.add_mutually_exclusive_group(required=True)
    sources.add_argument("--download-official", action="store_true", help="Use official NASA API/GEODE HTTPS endpoints")
    sources.add_argument("--nasa-file", help="Previously downloaded local file (origin not independently verified)")
    mirrors = parser.add_mutually_exclusive_group()
    mirrors.add_argument("--fetch-mirror", action="store_true", help="Get public third-party mirror separately")
    mirrors.add_argument("--mirror-file", help="Local mirror CSV")
    parser.add_argument("--output", default="validation_evidence/nasa-source-check.json")
    args = parser.parse_args(argv)
    try:
        outcome = perform(args)
    except Exception as exc:
        outcome = {"checked_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                   "status": "INCOMPLETE", "primary_authenticity": "NOT VERIFIED",
                   "mirror_equality": "NOT CHECKED", "error": str(exc)}
    dest = pathlib.Path(args.output)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(outcome, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(outcome, ensure_ascii=False, indent=2))
    return 0 if outcome["status"] == "VERIFIED_BYTE_MATCH_FROM_OFFICIAL_NASA_ENDPOINT" else 1


if __name__ == "__main__":
    sys.exit(main())
