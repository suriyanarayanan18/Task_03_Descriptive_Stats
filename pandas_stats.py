import sys
import pandas as pd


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
        print("Usage: python pandas_stats.py <filename.csv>")
        return

    filepath = sys.argv[1]

    print(f"Loading {filepath}...")
    df = pd.read_csv(filepath, low_memory=False)
    print(f"Done. {df.shape[0]} rows, {df.shape[1]} columns.\n")

    # ---- dataset overview ----
    print("=" * 65)
    print("DATASET OVERVIEW")
    print("=" * 65)
    print(f"Shape: {df.shape[0]} rows x {df.shape[1]} columns\n")

    print("Column data types:")
    print("-" * 40)
    print(df.dtypes.to_string())

    print(f"\nDataset info:")
    print("-" * 40)
    df.info()

    # ---- missing values ----
    print("\n" + "=" * 65)
    print("MISSING VALUES")
    print("=" * 65)
    missing = df.isnull().sum()
    missing = missing[missing > 0]
    if len(missing) == 0:
        print("No missing values found.")
    else:
        missing_pct = round(missing / len(df) * 100, 2)
        missing_df = pd.DataFrame({"count": missing, "percentage": missing_pct})
        print(missing_df.to_string())

    # ---- summary statistics ----
    print("\n" + "=" * 65)
    print("SUMMARY STATISTICS - NUMERIC COLUMNS")
    print("=" * 65)
    numeric_df = df.select_dtypes(include="number")
    if len(numeric_df.columns) > 0:
        print(numeric_df.describe().to_string())

    print("\n" + "=" * 65)
    print("SUMMARY STATISTICS - CATEGORICAL COLUMNS")
    print("=" * 65)
    cat_df = df.select_dtypes(include="object")
    if len(cat_df.columns) > 0:
        print(cat_df.describe().to_string())

    # ---- boolean columns (convert to 0/1) ----
    bool_cols = df.select_dtypes(include="bool").columns
    if len(bool_cols) > 0:
        print("\n" + "=" * 65)
        print("BOOLEAN COLUMNS (converted to 0/1)")
        print("=" * 65)
        for col in bool_cols:
            s = df[col].astype(int)
            print(f"\n  {col}")
            print(f"    Count:    {s.count()}")
            print(f"    Mean:     {round(s.mean(), 4)}")
            print(f"    Min:      {s.min()}")
            print(f"    Max:      {s.max()}")
            print(f"    Std Dev:  {round(s.std(ddof=0), 4)}")
            print(f"    Median:   {s.median()}")

    # ---- categorical detail ----
    print("\n" + "=" * 65)
    print("CATEGORICAL COLUMNS - DETAILED")
    print("=" * 65)
    cat_cols = df.select_dtypes(include="object").columns
    for col in cat_cols:
        print(f"\n  {col}")
        print(f"    Count (non-null):  {df[col].count()}")
        print(f"    Unique values:     {df[col].nunique()}")
        top_5 = df[col].value_counts().head(5)
        print(f"    Top 5 values:")
        for val, freq in top_5.items():
            if len(str(val)) > 55:
                val = str(val)[:52] + "..."
            print(f"      {val}: {freq}")

    # ---- grouped analysis ----
    group_cols = find_group_columns(df)
    if group_cols:
        primary_group = group_cols[0]
        print("\n" + "=" * 65)
        print(f"GROUPED ANALYSIS: by {primary_group}")
        print("=" * 65)

        grouped = df.groupby(primary_group)
        print(f"\n  Total groups: {grouped.ngroups}")
        print(f"  Showing top 10 groups by row count:\n")

        top_groups = df[primary_group].value_counts().head(10).index
        numeric_cols = df.select_dtypes(include="number").columns[:5]

        for grp in top_groups:
            group = grouped.get_group(grp)
            grp_display = str(grp)[:60]
            print(f"  --- {primary_group}={grp_display} ({len(group)} rows) ---")
            for col in numeric_cols:
                print(f"    {col}: mean={round(group[col].mean(), 4)}, "
                      f"min={group[col].min()}, max={group[col].max()}")
            print()

    print("\n" + "=" * 65)
    print("ANALYSIS COMPLETE")
    print("=" * 65)


if __name__ == "__main__":
    main()