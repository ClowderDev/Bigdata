"""
Step 1b: Lấy dữ liệu thực từ Wikidata SPARQL endpoint
======================================================
Thay thế dữ liệu synthetic bằng dữ liệu Person thực từ Wikidata.
Wikidata được chọn vì endpoint ổn định hơn DBpedia.
- Fetch theo batch nhỏ để phù hợp internet không ổn định
- Tự động resume nếu bị ngắt giữa chừng (dùng cache)
- Lưu cùng format CSV → các bước sau không cần đổi

Output: data/rdf_triples.csv  (ghi đè synthetic nếu có)
        data/dbpedia_raw.json (cache)
"""

import os
import json
import csv
import time
import urllib.request
import urllib.parse
import urllib.error

OUTPUT_TRIPLES  = os.path.join("data", "rdf_triples.csv")
CACHE_FILE      = os.path.join("data", "dbpedia_raw.json")

# Wikidata SPARQL endpoint (ổn định, public, không cần API key)
SPARQL_ENDPOINT = "https://query.wikidata.org/sparql"

# Số entity mỗi batch (Wikidata giới hạn 10000 row/query)
BATCH_SIZE      = 500
REQUEST_TIMEOUT = 55            # Wikidata timeout 60s, ta dùng 55s

# Wikidata property IDs tương đương DBpedia predicates
# Mỗi nhóm là 1 query riêng để tránh query quá phức tạp
WD_PROPERTY_GROUPS = {
    # Scientist-like: birthPlace, almaMater, field, institution
    "scientist": [
        ("P19",  "dbo:birthPlace"),
        ("P69",  "dbo:almaMater"),
        ("P101", "dbo:field"),
        ("P108", "dbo:institution"),
        ("P166", "dbo:award"),
        ("P27",  "dbo:nationality"),
    ],
    # Athlete-like: sport, team, position, league
    "athlete": [
        ("P641", "dbo:sport"),
        ("P54",  "dbo:team"),
        ("P413", "dbo:position"),
        ("P118", "dbo:league"),
        ("P27",  "dbo:nationality"),
        ("P19",  "dbo:birthPlace"),
    ],
    # Politician-like: party, office, country
    "politician": [
        ("P102", "dbo:party"),
        ("P39",  "dbo:office"),
        ("P27",  "dbo:nationality"),
        ("P19",  "dbo:birthPlace"),
        ("P69",  "dbo:education"),
    ],
    # Artist-like: genre, instrument, label
    "artist": [
        ("P136", "dbo:genre"),
        ("P1303","dbo:instrument"),
        ("P264", "dbo:label"),
        ("P27",  "dbo:nationality"),
        ("P19",  "dbo:birthPlace"),
        ("P166", "dbo:award"),
    ],
    # Businessman-like: employer, industry
    "businessman": [
        ("P108", "dbo:company"),
        ("P452", "dbo:industry"),
        ("P69",  "dbo:almaMater"),
        ("P27",  "dbo:nationality"),
        ("P19",  "dbo:birthPlace"),
        ("P39",  "dbo:title"),
    ],
}

# Occupation filter cho từng nhóm (Wikidata Q-IDs)
OCCUPATION_FILTERS = {
    "scientist":   "wd:Q901",       # scientist
    "athlete":     "wd:Q2066131",   # athlete
    "politician":  "wd:Q82955",     # politician
    "artist":      "wd:Q483501",    # artist
    "businessman": "wd:Q43845",     # businessperson
}


def make_query(group_name: str, properties: list, occupation_qid: str,
               offset: int = 0, limit: int = BATCH_SIZE) -> str:
    """
    Tạo Wikidata SPARQL query cho 1 nhóm occupation.
    Mỗi row = 1 triple (person, predicate_alias, object_label).
    """
    # Tạo optional clauses cho từng property
    optional_blocks = []
    select_vars = ["?person_uri ?person_label"]
    for prop_id, pred_alias in properties:
        var = pred_alias.replace("dbo:", "")
        optional_blocks.append(
            f"  OPTIONAL {{ ?person_uri wdt:{prop_id} ?{var}_raw .\n"
            f"    ?{var}_raw rdfs:label ?{var}_label .\n"
            f"    FILTER(LANG(?{var}_label) = 'en') }}"
        )
        select_vars.append(f"?{var}_label")

    optionals_str = "\n".join(optional_blocks)
    select_str = " ".join(select_vars)

    return f"""
SELECT DISTINCT {select_str} WHERE {{
  ?person_uri wdt:P31 wd:Q5 .                     # human
  ?person_uri wdt:P106 {occupation_qid} .         # occupation filter
  ?person_uri rdfs:label ?person_label .
  FILTER(LANG(?person_label) = 'en')
{optionals_str}
}}
LIMIT {limit}
OFFSET {offset}
"""


def sparql_request(query: str, timeout: int = REQUEST_TIMEOUT):
    """Gửi SPARQL query tới Wikidata, trả về list of bindings hoặc None."""
    params = urllib.parse.urlencode({
        "query": query,
        "format": "json",          # Wikidata dùng "json" không phải MIME type
    })
    url = f"{SPARQL_ENDPOINT}?{params}"

    try:
        req = urllib.request.Request(
            url,
            headers={
                "Accept": "application/sparql-results+json",
                # Wikidata yêu cầu User-Agent rõ ràng, không dùng default
                "User-Agent": "LOD-Clustering-Research/1.0 (educational project)",
            }
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("results", {}).get("bindings", [])
    except urllib.error.HTTPError as e:
        print(f"    HTTP Error {e.code}: {e.reason}")
        return None
    except urllib.error.URLError as e:
        print(f"    Connection Error: {e.reason}")
        return None
    except TimeoutError:
        print(f"    Timeout sau {timeout}s")
        return None
    except Exception as e:
        print(f"    Lỗi: {type(e).__name__}: {e}")
        return None


def bindings_to_triples(bindings, group_name, properties):
    """
    Chuyển kết quả Wikidata SPARQL → list of (subject, predicate, object).
    Mỗi row chứa nhiều optional property → tạo nhiều triple từ 1 row.
    """
    triples = []
    for row in bindings:
        try:
            person_label = row.get("person_label", {}).get("value", "")
            person_uri   = row.get("person_uri", {}).get("value", "")
            if not person_uri:
                continue
            # Dùng URI Wikidata làm subject
            subj = person_uri.replace("http://www.wikidata.org/entity/", "wd:")

            # rdf:type triple
            triples.append((subj, "rdf:type", f"dbo:{group_name.capitalize()}"))

            # Tạo triple cho từng property có giá trị
            for prop_id, pred_alias in properties:
                var_name = pred_alias.replace("dbo:", "") + "_label"
                if var_name in row:
                    obj = row[var_name].get("value", "").strip()
                    if obj:
                        # Rút gọn nếu quá dài
                        obj = obj[:60]
                        triples.append((subj, pred_alias, obj))
        except (KeyError, AttributeError):
            continue
    return triples


def load_cache():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {"triples": [], "fetched_offsets": []}


def save_cache(cache):
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f)


def fetch_all_data():
    """
    Fetch dữ liệu từ Wikidata theo từng nhóm occupation.
    Resume từ cache nếu bị ngắt giữa chừng.
    """
    os.makedirs("data", exist_ok=True)

    cache = load_cache()
    all_triples = [tuple(t) for t in cache["triples"]]
    fetched_groups = set(cache.get("fetched_offsets", []))  # tái dùng key

    n_cached = len(set(t[0] for t in all_triples))
    print(f"  Cache: {n_cached} entity, {len(all_triples)} triple")

    groups_todo = [
        g for g in WD_PROPERTY_GROUPS if g not in fetched_groups
    ]
    if not groups_todo:
        print("  Đã fetch đủ dữ liệu từ cache.")
        return all_triples

    total = len(groups_todo)
    print(f"  Cần fetch: {total} nhóm × {BATCH_SIZE} entity/nhóm")
    print()

    for i, group_name in enumerate(groups_todo):
        occ_qid    = OCCUPATION_FILTERS[group_name]
        properties = WD_PROPERTY_GROUPS[group_name]

        print(f"  [{i+1}/{total}] Nhóm '{group_name}' ({occ_qid}) ...",
              end=" ", flush=True)
        t0 = time.time()

        query    = make_query(group_name, properties, occ_qid,
                              offset=0, limit=BATCH_SIZE)
        bindings = sparql_request(query)

        if bindings is None:
            print("FAILED – bỏ qua")
            # Thử lại 1 lần sau 3s
            time.sleep(3)
            bindings = sparql_request(query)
            if bindings is None:
                print("  Retry cũng FAILED, bỏ qua nhóm này")
                continue

        batch_triples = bindings_to_triples(bindings, group_name, properties)

        if not batch_triples:
            print("0 triple")
        else:
            all_triples.extend(batch_triples)
            elapsed = time.time() - t0
            n_ent = len(set(t[0] for t in batch_triples))
            print(f"{len(batch_triples)} triple, {n_ent} entity  ({elapsed:.1f}s)")

        fetched_groups.add(group_name)
        cache["triples"]         = [list(t) for t in all_triples]
        cache["fetched_offsets"] = list(fetched_groups)
        save_cache(cache)

        # Rate-limit: Wikidata khuyến nghị >= 1s giữa các request
        if i < total - 1:
            time.sleep(1.5)

    return all_triples


def write_csv(triples):
    """Ghi triple ra CSV cùng format với step1_generate_data.py."""
    with open(OUTPUT_TRIPLES, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "predicate", "object"])
        writer.writerows(triples)


def main():
    print("=" * 55)
    print("Step 1b: Fetch dữ liệu thực từ Wikidata")
    print("=" * 55)
    print(f"  Endpoint: {SPARQL_ENDPOINT}")
    print(f"  Batch size: {BATCH_SIZE} entity/nhóm")
    print(f"  Số nhóm: {len(WD_PROPERTY_GROUPS)} (" +
          ", ".join(WD_PROPERTY_GROUPS.keys()) + ")")
    print()

    triples = fetch_all_data()

    if not triples:
        print()
        print("  [!] Không lấy được dữ liệu từ DBpedia.")
        print("  → Kiểm tra kết nối internet và thử lại.")
        print("  → Hoặc tiếp tục dùng dữ liệu synthetic từ step1.")
        return

    # Deduplicate
    triples = list(set(triples))

    n_entities = len(set(t[0] for t in triples))
    n_predicates = len(set(t[1] for t in triples))

    write_csv(triples)

    print()
    print("=" * 55)
    print("Kết quả fetch:")
    print(f"  Tổng triple        : {len(triples):,}")
    print(f"  Số entity          : {n_entities:,}")
    print(f"  Số predicate khác  : {n_predicates}")
    print(f"  Output             : {OUTPUT_TRIPLES}")
    print()
    print("  Top predicates theo tần suất:")
    from collections import Counter
    pred_counts = Counter(t[1] for t in triples)
    for pred, cnt in pred_counts.most_common(10):
        print(f"    {pred:<30} {cnt:>5} triple")
    print()
    print("Chạy tiếp: python src\\step2_preprocess.py")


if __name__ == "__main__":
    main()
