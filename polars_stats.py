import sys
import polars as pl


def find_group_columns(df):
    candidates = []
    for col in df.columns:
        col_lower = col.lower()
        if "id" in col_lower and col_lower not in ("ad_id", "post_id"):
            candidates.append(col)
    for col in df.columns:
        if col in ("source", "Page Category", "lang"):
            candidates.append(col)
    return candidates


def main():
    if len(sys.argv) < 2:
        print("Usage: python polars_stats.py <filename.csv>")
        return

    filepath = sys.argv[1]

    print(f"Loading {filepath}...")
    df = pl.read_csv(filepath, ignore_errors=True)
    print(f"Done. {df.shape[0]} rows, {df.shape[1]} columns.\n")

    # ---- dataset overview ----
    print("=" * 65)
    print("DATASET OVERVIEW")
    print("=" * 65)
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns\n")

    print("Column data types:")
    print("-" * 40)
    for col in df.columns:
        print(f"  {col}: {df[col].dtype}")

    # ---- missing values ----
    print("\n" + "=" * 65)
    print("MISSING VALUES")
    print("=" * 65)
    null_counts = df.null_count()
    has_missing = False
    for col in df.columns:
        count = null_counts[col][0]
        if count > 0:
            pct = round(count / len(df) * 100, 2)
            print(f"  {col}: {count} ({pct}%)")
            has_missing = True
    if not has_missing:
        print("  No missing values found.")

    # ---- summary statistics ----
    print("\n" + "=" * 65)
    print("SUMMARY STATISTICS")
    print("=" * 65)
    print(df.describe())

    # ---- numeric columns ----
    print("\n" + "=" * 65)
    print("NUMERIC COLUMNS - DETAILED")
    print("=" * 65)
    numeric_types = (pl.Int8, pl.Int16, pl.Int32, pl.Int64,
                     pl.Float32, pl.Float64, pl.UInt8, pl.UInt16, pl.UInt32, pl.UInt64)
    numeric_cols = [col for col in df.columns if df[col].dtype in numeric_types]

    for col in numeric_cols:
        series = df[col]
        n = series.len() - series.null_count()
        mean = round(series.mean(), 4) if series.mean() is not None else None
        min_val = series.min()
        max_val = series.max()
        median = series.median()
        std = round(series.std(ddof=0), 4) if series.std() is not None else None

        print(f"\n  {col}")
        print(f"    Count:    {n}")
        print(f"    Mean:     {mean}")
        print(f"    Min:      {min_val}")
        print(f"    Max:      {max_val}")
        print(f"    Std Dev:  {std}")
        print(f"    Median:   {median}")

    # ---- boolean columns ----
    bool_cols = [col for col in df.columns if df[col].dtype == pl.Boolean]
    if bool_cols:
        print("\n" + "=" * 65)
        print("BOOLEAN COLUMNS (converted to 0/1)")
        print("=" * 65)
        for col in bool_cols:
            series = df[col].cast(pl.Int8)
            n = series.len() - series.null_count()
            mean = round(series.mean(), 4) if series.mean() is not None else None
            min_val = series.min()
            max_val = series.max()
            median = series.median()
            std = round(series.std(ddof=0), 4) if series.std() is not None else None

            print(f"\n  {col}")
            print(f"    Count:    {n}")
            print(f"    Mean:     {mean}")
            print(f"    Min:      {min_val}")
            print(f"    Max:      {max_val}")
            print(f"    Std Dev:  {std}")
            print(f"    Median:   {median}")

    # ---- categorical columns ----
    print("\n" + "=" * 65)
    print("CATEGORICAL COLUMNS - DETAILED")
    print("=" * 65)
    cat_cols = [col for col in df.columns if df[col].dtype == pl.Utf8]

    for col in cat_cols:
        series = df[col]
        non_null = series.drop_nulls()
        count = len(non_null)
        unique = non_null.n_unique()

        top_5 = non_null.value_counts().sort("count", descending=True).head(5)

        mode_val = top_5[col][0] if len(top_5) > 0 else None
        mode_freq = top_5["count"][0] if len(top_5) > 0 else 0

        print(f"\n  {col}")
        print(f"    Count (non-null):  {count}")
        print(f"    Unique values:     {unique}")
        print(f"    Mode: {mode_val}")
        print(f"    Mode frequency:    {mode_freq}")
        print(f"    Top 5 values:")
        for i in range(len(top_5)):
            val = str(top_5[col][i])
            freq = top_5["count"][i]
            if len(val) > 55:
                val = val[:52] + "..."
            print(f"      {val}: {freq}")

    # ---- grouped analysis ----
    group_cols = find_group_columns(df)
    if group_cols:
        primary_group = group_cols[0]
        print("\n" + "=" * 65)
        print(f"GROUPED ANALYSIS: by {primary_group}")
        print("=" * 65)

        page_counts = df.group_by(primary_group).len().sort("len", descending=True)
        total_groups = len(page_counts)
        print(f"\n  Total groups: {total_groups}")
        print(f"  Showing top 10 groups by row count:\n")

        top_groups = page_counts.head(10)
        numeric_show = numeric_cols[:5]

        for i in range(len(top_groups)):
            gid = top_groups[primary_group][i]
            count = top_groups["len"][i]
            group = df.filter(pl.col(primary_group) == gid)

            gid_display = str(gid)[:60]
            print(f"  --- {primary_group}={gid_display} ({count} rows) ---")
            for col in numeric_show:
                mean = round(group[col].mean(), 4)
                min_v = group[col].min()
                max_v = group[col].max()
                print(f"    {col}: mean={mean}, min={min_v}, max={max_v}")
            print()

    print("\n" + "=" * 65)
    print("ANALYSIS COMPLETE")
    print("=" * 65)


if __name__ == "__main__":
    main()