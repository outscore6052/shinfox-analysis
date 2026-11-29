# %%

from pathlib import Path
import pandas as pd

# %%

def save(df, directory, name, decimals=2):
    df.round(decimals).to_csv(directory/f"{name}.csv", encoding="utf-8-sig")

# %% 讀取

root = Path(__file__).resolve().parent.parent
goodinfo_dir = root/"data"/"processed"/"goodinfo"

full = pd.read_csv(goodinfo_dir/"full.csv", index_col=0)

# %% Figure 1 (Cumulative Sum)

fig1_cols = ["稅後淨利", "融資活動之淨現金流入(出)", "營業活動之淨現金流入(出)", "投資活動之淨現金流入(出)"]
fig1_names = {"稅後淨利": "累計淨利",
              "融資活動之淨現金流入(出)": "累計融資現金流",
              "營業活動之淨現金流入(出)": "累計營業現金流",
              "投資活動之淨現金流入(出)": "累計投資現金流"}
fig1 = full[fig1_cols].cumsum().rename(columns=fig1_names)
# print(fig1)

# %% Figure 2

ca = full["流動資產合計"]  # Current Assets
cl = full["流動負債合計"]  # Current Liabilities
fig2 = (ca/cl*100).rename("流動比率").rename_axis("quarter")  # Current Ratio
# print(fig2)

# %% Figure 2b

short = full["短期借款"] + full["應付短期票券"]
due = full["其他流動負債"]  # 一年內到期的長期借款
rest = cl - short - due  # 剩下的流動負債
fig2b = pd.DataFrame({"短期借款與票券": short, "一年內到期長期借款等": due, "其他": rest}).rename_axis("quarter")

# %% Figure 3

equity = full.loc["2025Q1":"2026Q2", "歸屬於母公司業主之權益合計"]
fig3 = (pd.concat([pd.Series({"2025Q1淨值": equity.iloc[0]}),
                   equity.diff().iloc[1:]])
        .rename_axis("label")
        .rename("value"))

# %% 輸出

analysis_dir = root/"data"/"processed"/"analysis"
analysis_dir.mkdir(parents=True, exist_ok=True)  # 確認資料夾是否存在

save(fig1, analysis_dir, "fig1_cumulative")
save(fig2, analysis_dir, "fig2_current-ratio", decimals=1)
save(fig2b, analysis_dir, "fig2b_current-liabilities")
save(fig3, analysis_dir, "fig3_equity-bridge")

# %% 驗證

print(fig1.loc["2025Q1"].round(1))  # 20.2/439.9/-159.3/-241.1
print(fig2.loc[["2025Q4", "2026Q1", "2026Q2"]].round(1))  # 56/54/49
print(round((fig2b.sum(axis=1) - cl).abs().max(), 2))  # 0
print(fig2b.loc[["2022Q3", "2024Q2", "2024Q3", "2025Q1"]].round(1))
print(round(fig3.sum() - equity.iloc[-1], 2))