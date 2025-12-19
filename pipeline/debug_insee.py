import pandas as pd
from pipeline.config import POP_LOCAL_XLS, POP_XLS_URL
from utils.io import download_if_missing

def main():
    path = download_if_missing(POP_XLS_URL, POP_LOCAL_XLS)
    xls = pd.ExcelFile(path)
    print("Sheets:", xls.sheet_names)

    for s in xls.sheet_names:
        try:
            preview = pd.read_excel(xls, sheet_name=s, header=None, nrows=12)
            print("\n=== Sheet:", s, "===")
            print(preview.head(12).to_string(index=False))
        except Exception as e:
            print("\n=== Sheet:", s, "ERROR:", e, "===")

if __name__ == "__main__":
    main()
