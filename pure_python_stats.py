import csv
import sys
import math
from collections import Counter


def load_data(filepath):
    rows = []
    with open(filepath, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        for row in reader:
            rows.append(row)
    return rows, columns


def is_blank(value):
    return value is None or str(value).strip() == ""


def try_float(value):
    if is_blank(value):
        return None
    try:
        return float(value)
    except ValueError:
        return None


def infer_column_type(col_values):
    non_blank = [v for v in col_values if not is_blank(v)]
    if len(non_blank) == 0:
        return "empty"

    sample = non_blank[:200]

    # numeric check
    num_hits = sum(1 for v in sample if try_float(v) is not None)
    if num_hits > len(sample) * 0.8:
        return "numeric"

    # boolean check (TRUE/FALSE)
    bool_hits = sum(1 for v in sample if str(v).strip().upper() in ("TRUE", "FALSE"))
    if bool_hits > len(sample) * 0.8:
        return "boolean"

    # date check
    date_hits = 0
    for v in sample:
        s = str(v).strip()
        if len(s.split("/")) == 3 or len(s.split("-")) == 3:
            date_hits += 1
    if date_hits > len(sample) * 0.8:
        return "date"

    return "categorical"


# ---- stats functions ----

def compute_numeric_stats(col_values):
    numbers = []
    for v in col_values:
        parsed = try_float(v)
        if parsed is not None:
            numbers.append(parsed)

    if len(numbers) == 0:
        return {"count": 0, "mean": None, "min": None, "max": None,
                "std_dev": None, "median": None}

    n = len(numbers)
    mean = sum(numbers) / n
    min_val = min(numbers)
    max_val = max(numbers)

    variance = sum((x - mean) ** 2 for x in numbers) / n
    std_dev = math.sqrt(variance)

    sorted_nums = sorted(numbers)
    mid = n // 2
    if n % 2 == 0:
        median = (sorted_nums[mid - 1] + sorted_nums[mid]) / 2
    else:
        median = sorted_nums[mid]

    return {"count": n, "mean": round(mean, 4), "min": min_val,
            "max": max_val, "std_dev": round(std_dev, 4), "median": median}


def compute_boolean_stats(col_values):
    # convert TRUE/FALSE to 1/0 then compute numeric stats
    converted = []
    for v in col_values:
        if is_blank(v):
            continue
        s = str(v).strip().upper()
        if s == "TRUE":
            converted.append("1")
        elif s == "FALSE":
            converted.append("0")
    return compute_numeric_stats(converted)


def compute_categorical_stats(col_values):
    non_blank = [str(v).strip() for v in col_values if not is_blank(v)]

    if len(non_blank) == 0:
        return {"count": 0, "unique": 0, "mode": None,
                "mode_freq": 0, "top_5": []}

    freq = Counter(non_blank)
    most_common = freq.most_common(5)
    mode_val, mode_freq = most_common[0]

    return {"count": len(non_blank), "unique": len(freq),
            "mode": mode_val, "mode_freq": mode_freq, "top_5": most_common}


# ---- grouping ----

def find_group_columns(columns):
    # look for columns that could be good grouping keys
    candidates = []
    for col in columns:
        col_lower = col.lower()
        if "id" in col_lower and col_lower not in ("ad_id", "post_id"):
            candidates.append(col)
    # also check for specific known grouping columns
    for col in columns:
        if col in ("source", "Page Category", "lang"):
            candidates.append(col)
    return candidates


def group_rows(rows, group_keys):
    groups = {}
    for row in rows:
        key = tuple(row.get(k, "") for k in group_keys)
        if key not in groups:
            groups[key] = []
        groups[key].append(row)
    return groups


def print_grouped_summary(groups, columns, type_map, group_keys, max_groups=10):
    sorted_groups = sorted(groups.items(), key=lambda x: len(x[1]), reverse=True)

    total_groups = len(sorted_groups)
    print(f"\n  Total groups: {total_groups}")
    print(f"  Showing top {min(max_groups, total_groups)} groups by row count:\n")

    for i, (key, group_rows_list) in enumerate(sorted_groups[:max_groups]):
        key_str = " | ".join(f"{k}={v}" for k, v in zip(group_keys, key))
        if len(key_str) > 80:
            key_str = key_str[:77] + "..."
        print(f"  --- Group {i+1}: {key_str} ({len(group_rows_list)} rows) ---")

        numeric_cols = [c for c in columns if type_map[c] in ("numeric", "boolean")]
        for col in numeric_cols[:5]:
            col_values = [row.get(col, "") for row in group_rows_list]
            if type_map[col] == "boolean":
                stats = compute_boolean_stats(col_values)
            else:
                stats = compute_numeric_stats(col_values)
            if stats["count"] > 0:
                print(f"    {col}: mean={stats['mean']}, min={stats['min']}, max={stats['max']}")
        print()


def print_section(title):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)


# ---- main ----

def main():
    if len(sys.argv) < 2:
        print("Usage: python pure_python_stats.py <filename.csv>")
        print("No file provided.")
        return

    filepath = sys.argv[1]

    print(f"Loading {filepath}...")
    rows, columns = load_data(filepath)
    print(f"Done. {len(rows)} rows, {len(columns)} columns.\n")

    # ---- dataset overview ----
    print_section("DATASET OVERVIEW")
    print(f"Total rows:    {len(rows)}")
    print(f"Total columns: {len(columns)}")

    print(f"\nMissing values per column:")
    print("-" * 40)
    total_missing = 0
    for col in columns:
        missing = sum(1 for row in rows if is_blank(row.get(col, "")))
        if missing > 0:
            pct = round(missing / len(rows) * 100, 2)
            print(f"  {col}: {missing} ({pct}%)")
            total_missing += missing
    if total_missing == 0:
        print("  No missing values found.")

    # infer types
    print(f"\nInferred column types:")
    print("-" * 40)
    type_map = {}
    for col in columns:
        col_values = [row.get(col, "") for row in rows]
        col_type = infer_column_type(col_values)
        type_map[col] = col_type
        print(f"  {col}: {col_type}")

    # ---- numeric columns ----
    print_section("NUMERIC COLUMNS")
    for col in columns:
        if type_map[col] == "numeric":
            col_values = [row.get(col, "") for row in rows]
            stats = compute_numeric_stats(col_values)
            print(f"\n  {col}")
            print(f"    Count:    {stats['count']}")
            print(f"    Mean:     {stats['mean']}")
            print(f"    Min:      {stats['min']}")
            print(f"    Max:      {stats['max']}")
            print(f"    Std Dev:  {stats['std_dev']}")
            print(f"    Median:   {stats['median']}")

    # ---- boolean columns ----
    bool_cols = [c for c in columns if type_map[c] == "boolean"]
    if bool_cols:
        print_section("BOOLEAN COLUMNS (converted to 0/1)")
        for col in bool_cols:
            col_values = [row.get(col, "") for row in rows]
            stats = compute_boolean_stats(col_values)
            print(f"\n  {col}")
            print(f"    Count:    {stats['count']}")
            print(f"    Mean:     {stats['mean']}")
            print(f"    Min:      {stats['min']}")
            print(f"    Max:      {stats['max']}")
            print(f"    Std Dev:  {stats['std_dev']}")
            print(f"    Median:   {stats['median']}")

    # ---- categorical columns ----
    print_section("CATEGORICAL / TEXT COLUMNS")
    for col in columns:
        if type_map[col] in ("categorical", "date"):
            col_values = [row.get(col, "") for row in rows]
            stats = compute_categorical_stats(col_values)
            print(f"\n  {col}")
            print(f"    Count (non-null):  {stats['count']}")
            print(f"    Unique values:     {stats['unique']}")
            print(f"    Mode: {stats['mode']}")
            print(f"    Mode frequency:    {stats['mode_freq']}")
            print(f"    Top 5 values:")
            for val, freq in stats["top_5"]:
                if len(val) > 55:
                    val = val[:52] + "..."
                print(f"      {val}: {freq}")

    # ---- grouped analysis ----
    group_cols = find_group_columns(columns)
    if group_cols:
        primary_group = group_cols[0]
        print_section(f"GROUPED ANALYSIS: by {primary_group}")
        groups = group_rows(rows, [primary_group])
        print_grouped_summary(groups, columns, type_map, [primary_group])

    print_section("ANALYSIS COMPLETE")


if __name__ == "__main__":
    main()