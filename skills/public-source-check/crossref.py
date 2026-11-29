"""Resolve a public DOI using Crossref registry metadata."""
import argparse
import http.client
import json
import re
import sys
from urllib.parse import quote

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("doi", help="a public DOI, e.g. 10.1038/171737a0")
    doi = parser.parse_args().doi
    if len(doi) > 255 or not re.fullmatch(r"10\.[0-9]{4,9}/[-._;()/:A-Z0-9]+", doi, re.I):
        parser.error("expected a public DOI, without a URL or query string")
    conn = http.client.HTTPSConnection("api.crossref.org", timeout=15)
    try:
        conn.request("GET", "/works/" + quote(doi, safe=""), headers={"Accept": "application/json", "User-Agent": "local-public-doi-check/1.0"})
        response = conn.getresponse()
        if response.status != 200:
            sys.exit(f"Crossref HTTP {response.status}")
        data = response.read(2_000_001)
        if len(data) > 2_000_000:
            sys.exit("Crossref record exceeds size limit")
        work = json.loads(data)["message"]
        if not isinstance(work, dict) or not isinstance(work.get("DOI"), str) or work["DOI"].casefold() != doi.casefold():
            sys.exit("Crossref returned a different DOI")
        metadata = {key: work.get(key) for key in ("DOI", "title", "type", "container-title", "published", "update-to", "relation")}
        metadata["authors"] = [" ".join(filter(None, [a.get("given"), a.get("family")])) or a.get("name") for a in work.get("author", [])]
        metadata["url"] = "https://doi.org/" + quote(doi, safe="/")
        print(json.dumps(metadata, ensure_ascii=False, indent=2))
    except (OSError, TypeError, AttributeError, ValueError, KeyError, http.client.HTTPException) as error:
        sys.exit(f"Crossref lookup failed ({type(error).__name__})")
    finally:
        conn.close()

if __name__ == "__main__":
    main()
