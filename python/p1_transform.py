# %% 套件

from pathlib import Path
import pandas as pd

# %% 自訂函數

def read(file, name, skiprows=None, usecols=None):
    df = pd.read_csv(file, engine="python", header=None,
                     na_values="-", skipfooter=1, index_col=0,
                     skiprows=skiprows, usecols=usecols, names=name)
    return df

def transform(df, keep):
    df_clean = df.loc[keep].T.iloc[::-1].rename_axis("quarter").fillna(0)
    return df_clean

def save(df, directory, name):
    df.to_csv(directory/f"{name}.csv", encoding="utf-8-sig")

# %% 載入

root = Path(__file__).resolve().parent.parent  # 此程式碼的路徑.轉成絕對路徑.上一層資料夾.再上一層
goodinfo_dir = root/"data"/"raw"/"goodinfo"  # 即是 ..\tw6806-delisting-analysis\data\raw\goodinfo

# 原始資料路徑
cash_flow = goodinfo_dir/"goodinfo_cash-flow_2021Q3-2026Q2_20261115.csv"
comprehensive_income = goodinfo_dir/"goodinfo_comprehensive-income_2021Q3-2026Q2_20261115.csv"
financial_position = goodinfo_dir/"goodinfo_financial-position_2021Q3-2026Q2_20261115.csv"

quarters = pd.read_csv(cash_flow, nrows=0).columns[1:].tolist()  # 擷取季度
cols_name = ["item"] + quarters  # 欄位名稱
cols_amount = [0] + list(range(1, 41, 2))  # 欄位數量

cf = read(cash_flow, cols_name, skiprows=5)
ci = read(comprehensive_income, cols_name, skiprows=6, usecols=cols_amount)
fp = read(financial_position, cols_name, skiprows=6, usecols=cols_amount)

# %% 篩選


cf_keep = ["營業活動之淨現金流入(出)", "融資活動之淨現金流入(出)", "投資活動之淨現金流入(出)"]
ci_keep = ["營業收入", "營業毛利", "稅後淨利"]
fp_keep = ["流動資產合計", "資產總額", "流動負債合計", "負債總額", "股本合計",
           "歸屬於母公司業主之權益合計", "股東權益總額", "每股淨值(元)", "現金及約當現金",
           "短期借款", "應付短期票券", "其他流動負債"]

cf_clean = transform(cf, cf_keep)
ci_clean = transform(ci, ci_keep)
fp_clean = transform(fp, fp_keep)
full_clean = pd.concat([cf_clean, ci_clean, fp_clean], axis=1)

# %% 輸出

processed_dir = root/"data"/"processed"/"goodinfo"

# save(cf_clean, processed_dir, "cf")
# save(ci_clean, processed_dir, "ci")
# save(fp_clean, processed_dir, "fp")
save(full_clean, processed_dir, "full")

# %% 資料檢查

print(cf.shape)
print(cf.head())
print(ci.shape)
print(ci.head())
print(fp.shape)
print(fp.head())

print(cf.index.duplicated().any())  # 有同名但不同類的項目，暫且不影響後續作業
print(ci.index.duplicated().any())
print(fp.index.duplicated().any())
print(cf.dtypes)
print(ci.dtypes)
print(fp.dtypes)

print(fp_clean.loc["2026Q2", "資產總額"]-fp_clean.loc["2026Q2", "負債總額"]-fp_clean.loc["2026Q2", "股東權益總額"])
print(fp_clean["現金及約當現金"].diff())
print(cf_clean.loc["2026Q2", "營業活動之淨現金流入(出)"]+cf_clean.loc["2026Q2", "投資活動之淨現金流入(出)"]+cf_clean.loc["2026Q2", "融資活動之淨現金流入(出)"])
