"""
Step 1: Tạo dữ liệu RDF giả lập (offline)
=========================================
Tạo ~5000 thực thể kiểu DBpedia Person với các predicate thực tế.
Mỗi thực thể có từ 3-10 predicate, phân bố theo 5 nhóm ngữ nghĩa rõ ràng
để việc phân cụm có ý nghĩa.

Output: data/rdf_triples.csv
"""

import os
import random
import csv

random.seed(42)

# ==============================================================
# Cấu hình dataset
# ==============================================================
NUM_ENTITIES = 5000
OUTPUT_PATH = os.path.join("data", "rdf_triples.csv")

# 5 nhóm thực thể – mỗi nhóm có bộ predicate đặc trưng riêng
# Giống như DBpedia: Scientist, Athlete, Politician, Artist, Businessman
GROUPS = {
    "Scientist": {
        "required": [
            "dbo:field",
            "dbo:almaMater",
            "dbo:institution",
            "dbo:knownFor",
        ],
        "optional": [
            "dbo:award",
            "dbo:doctoralAdvisor",
            "dbo:academicDiscipline",
            "dbo:birthPlace",
            "dbo:nationality",
        ],
    },
    "Athlete": {
        "required": [
            "dbo:sport",
            "dbo:team",
            "dbo:position",
            "dbo:league",
        ],
        "optional": [
            "dbo:award",
            "dbo:nationality",
            "dbo:birthPlace",
            "dbo:height",
            "dbo:weight",
        ],
    },
    "Politician": {
        "required": [
            "dbo:party",
            "dbo:office",
            "dbo:country",
            "dbo:termPeriod",
        ],
        "optional": [
            "dbo:predecessor",
            "dbo:successor",
            "dbo:education",
            "dbo:birthPlace",
            "dbo:nationality",
        ],
    },
    "Artist": {
        "required": [
            "dbo:genre",
            "dbo:instrument",
            "dbo:label",
            "dbo:activeYears",
        ],
        "optional": [
            "dbo:award",
            "dbo:influenced",
            "dbo:influencedBy",
            "dbo:birthPlace",
            "dbo:nationality",
        ],
    },
    "Businessman": {
        "required": [
            "dbo:company",
            "dbo:industry",
            "dbo:netWorth",
            "dbo:title",
        ],
        "optional": [
            "dbo:education",
            "dbo:almaMater",
            "dbo:birthPlace",
            "dbo:nationality",
            "dbo:board",
        ],
    },
}

# Các giá trị mẫu cho từng predicate
SAMPLE_VALUES = {
    "dbo:field":              ["Physics", "Chemistry", "Biology", "Computer_Science", "Mathematics"],
    "dbo:almaMater":          ["MIT", "Harvard", "Stanford", "Oxford", "Cambridge", "ETH_Zurich"],
    "dbo:institution":        ["CERN", "NASA", "Bell_Labs", "IBM_Research", "DeepMind"],
    "dbo:knownFor":           ["Theory_of_relativity", "DNA_structure", "Internet", "Penicillin"],
    "dbo:sport":              ["Football", "Basketball", "Tennis", "Swimming", "Athletics"],
    "dbo:team":               ["FC_Barcelona", "LA_Lakers", "New_York_Yankees", "Team_GB"],
    "dbo:position":           ["Forward", "Guard", "Midfielder", "Pitcher", "Sprinter"],
    "dbo:league":             ["Premier_League", "NBA", "MLB", "UEFA_Champions_League"],
    "dbo:party":              ["Democratic", "Republican", "Labour", "Conservative", "CDU"],
    "dbo:office":             ["President", "Senator", "Prime_Minister", "Governor", "Mayor"],
    "dbo:country":            ["USA", "UK", "Germany", "France", "Japan", "Vietnam"],
    "dbo:termPeriod":         ["2000-2004", "2004-2008", "2008-2012", "2012-2016", "2016-2020"],
    "dbo:genre":              ["Rock", "Jazz", "Classical", "Pop", "Hip_Hop", "Electronic"],
    "dbo:instrument":         ["Guitar", "Piano", "Violin", "Drums", "Vocals"],
    "dbo:label":              ["Sony_Music", "Warner", "Universal", "EMI", "Indie"],
    "dbo:activeYears":        ["1990s", "2000s", "2010s", "1980s", "1970s"],
    "dbo:company":            ["Apple", "Google", "Microsoft", "Amazon", "Tesla", "Meta"],
    "dbo:industry":           ["Technology", "Finance", "Retail", "Healthcare", "Energy"],
    "dbo:netWorth":           ["1B_USD", "10B_USD", "50B_USD", "100B_USD", "500M_USD"],
    "dbo:title":              ["CEO", "Chairman", "Founder", "President", "CTO"],
    "dbo:award":              ["Nobel_Prize", "Grammy", "Oscar", "Pulitzer", "Olympic_Gold"],
    "dbo:birthPlace":         ["New_York", "London", "Berlin", "Paris", "Tokyo", "Hanoi"],
    "dbo:nationality":        ["American", "British", "German", "French", "Japanese", "Vietnamese"],
    "dbo:education":          ["PhD", "MBA", "Bachelor", "Master", "JD"],
    "dbo:height":             ["180cm", "185cm", "190cm", "175cm", "195cm"],
    "dbo:weight":             ["75kg", "80kg", "90kg", "70kg", "85kg"],
    "dbo:predecessor":        ["Person_A", "Person_B", "Person_C"],
    "dbo:successor":          ["Person_D", "Person_E", "Person_F"],
    "dbo:doctoralAdvisor":    ["Prof_Smith", "Prof_Johnson", "Prof_Williams"],
    "dbo:academicDiscipline": ["Natural_Sciences", "Social_Sciences", "Humanities", "Engineering"],
    "dbo:influenced":         ["Artist_X", "Artist_Y", "Artist_Z"],
    "dbo:influencedBy":       ["Artist_P", "Artist_Q", "Artist_R"],
    "dbo:board":              ["Board_of_Directors", "Advisory_Board", "Executive_Committee"],
}

# Namespace DBpedia
DBPEDIA_NS = "http://dbpedia.org/resource/"


def generate_entity(entity_id, group_name):
    """Tạo danh sách triple cho một thực thể."""
    triples = []
    subject = f"{DBPEDIA_NS}{group_name}_{entity_id:05d}"
    group_config = GROUPS[group_name]

    # Thêm type triple
    triples.append((subject, "rdf:type", f"dbo:{group_name}"))

    # Thêm required predicates (luôn có)
    for pred in group_config["required"]:
        values = SAMPLE_VALUES.get(pred, ["unknown"])
        obj = random.choice(values)
        triples.append((subject, pred, obj))

    # Thêm optional predicates (xác suất 50%)
    for pred in group_config["optional"]:
        if random.random() < 0.5:
            values = SAMPLE_VALUES.get(pred, ["unknown"])
            obj = random.choice(values)
            triples.append((subject, pred, obj))

    return triples


def main():
    os.makedirs("data", exist_ok=True)

    group_names = list(GROUPS.keys())
    entities_per_group = NUM_ENTITIES // len(group_names)

    all_triples = []
    entity_count = 0

    for group_name in group_names:
        for i in range(entities_per_group):
            triples = generate_entity(entity_count, group_name)
            all_triples.extend(triples)
            entity_count += 1

    # Xáo trộn để không theo thứ tự nhóm
    random.shuffle(all_triples)

    with open(OUTPUT_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["subject", "predicate", "object"])
        writer.writerows(all_triples)

    num_entities = len(set(t[0] for t in all_triples))
    num_predicates = len(set(t[1] for t in all_triples))

    print("=" * 50)
    print("Step 1: Tạo dữ liệu RDF hoàn tất")
    print("=" * 50)
    print(f"  Tổng số triple     : {len(all_triples):,}")
    print(f"  Số thực thể        : {num_entities:,}")
    print(f"  Số predicate khác  : {num_predicates}")
    print(f"  Phân bố nhóm       : {entities_per_group} thực thể x {len(group_names)} nhóm")
    print(f"  Output             : {OUTPUT_PATH}")
    print()
    print("  Các nhóm thực thể  :")
    for g in group_names:
        print(f"    - {g}")
    print()
    print("Chạy tiếp: python src\\step2_preprocess.py")


if __name__ == "__main__":
    main()
