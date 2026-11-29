# %%

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


# %%

root = Path(__file__).resolve().parent.parent
analysis_dir = root/"data"/"processed"/"analysis"  # 資料讀取位置
figures_dir = root/"outputs"/"figures"  # 圖表存放位置
figures_dir.mkdir(parents=True, exist_ok=True)

# %%

def save_fig(fig, name):
    fig.savefig(figures_dir/f"{name}.png", dpi=200, bbox_inches="tight", transparent=True)

# %%

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei"]
plt.rcParams["axes.unicode_minus"] = False  # 改負號格式
plt.rcParams["font.size"] = 18

BLUE, RED, BERRY, GRAY, DARK = "#072D59", "#FD6E88", "#B5294E", "#7f8c8d", "#5B6B7B"

# %% fig1

df1 = pd.read_csv(analysis_dir/"fig1_cumulative.csv", index_col=0).loc[:"2025Q1"]  # 只取2025Q1以前的數據

fig1, ax1 = plt.subplots(figsize=(16, 9))  # 建fig畫布和ax繪圖區

ax1.axhline(0, color=DARK, linewidth=0.8)  # 畫水平0線
colors1 = {"累計淨利": DARK, "累計融資現金流": RED,
           "累計營業現金流": BLUE, "累計投資現金流": BERRY}

# 每圈取一欄和一色，畫一條線
for col, color in colors1.items():
    ax1.plot(df1.index, df1[col], color=color, linewidth=2.5)  # (季度、欄位、顏色、線粗細)
    last = df1[col].iloc[-1]  # 取2025Q1累計
    ax1.text(14.1, last, f"{col}{last:+.1f}億", color=color, va="center")  # 在最右邊寫字，帶正負符號與一位小數(+.1f)

ax1.set_xlim(-0.3, len(df1)+3) # x軸顯示範圍
ax1.tick_params(axis="x", rotation=45)  # 旋轉x軸文字
ax1.set_ylabel("累計金額(億元)")  # y軸標題
# fig1.text(0.75, 0.01, "統計期間：2021Q3-2025Q1(虧損前)", fontsize=11, color=GRAY)  # 在畫布上寫字
ax1.spines[["top", "right"]].set_visible(False)  # 不顯示右上的框

save_fig(fig1, "fig1_cumulative")  # 存圖

# %% fig2

df2 = pd.read_csv(analysis_dir/"fig2_current-ratio.csv", index_col=0)

before = df2.loc[:"2025Q2", "流動比率"]
after = df2.loc["2025Q2":, "流動比率"]

# 兩列、一欄、sharex共用x軸、height_ratios讓流動比佔三分之二高度
fig2, (ax2, ax2b) = plt.subplots(2, 1, sharex=True, figsize=(16, 9), height_ratios=[2, 1])

ax2.axhline(100, color=GRAY, linestyle="--")  # 畫水平100%線
ax2.text(0, 108, "聯貸合約門檻100%", color=GRAY) # 在水平線的最左邊寫字
ax2.plot(before.index, before, color=BLUE, linewidth=2.5, marker="o")
ax2.plot(after.index, after, color=GRAY, linewidth=2.5, marker="o")

ax2.annotate("流動比率340%",
            xy=("2024Q3", 340), xytext=("2023Q4", 390),
            arrowprops=dict(arrowstyle="->"))  # 畫箭頭標註，箭頭指向xy，文字在xytext，箭頭樣式是->

ax2.annotate("流動比率139%",
            xy=("2025Q1", 130), xytext=("2024Q2", 20),
            arrowprops=dict(arrowstyle="->"))

ax2.axvspan(14.5, 19.5, color=GRAY, alpha=0.1)  # 畫虧損期範圍
# ax2.text("2023Q2", 260, "短期借款墊付工程款", ha="center")
ax2.text("2025Q4", 400, "虧損期", color=GRAY, ha="center")  # 寫虧損期
ax2.set_ylim(0, 430)
ax2.set_ylabel("流動比率（%）")

ax2.spines[["top", "right"]].set_visible(False)

# ===============================================
df2b = pd.read_csv(analysis_dir/"fig2b_current-liabilities.csv", index_col=0)

colors2b = {"短期借款與票券": RED, "一年內到期長期借款等": BERRY, "其他": GRAY}
periods = [(df2b.loc[:"2025Q1"], 1.0),     # 虧損前：原色
           (df2b.loc["2025Q2":], 0.5)]    # 虧損期：變淡

for part, alpha in periods:
    base = pd.Series(0.0, index=part.index)
    for col, color in colors2b.items():
        ax2b.bar(part.index, part[col], bottom=base, color=color, alpha=alpha,
                 label=col if alpha == 1.0 else None)   # 圖例只標一次
        base = base + part[col]

ax2b.axvspan(14.5, 19.5, color=GRAY, alpha=0.1)  # 畫虧損期
ax2b.set_ylabel("流動負債（億元）")
ax2b.legend(loc="upper left", frameon=False, fontsize=14)
ax2b.tick_params(axis="x", rotation=45)
ax2b.spines[["top", "right"]].set_visible(False)

save_fig(fig2, "fig2_current-ratio")

# %% fig3

df3 = pd.read_csv(analysis_dir/"fig3_equity-bridge.csv", index_col=0)["value"].rename(index={"2025Q1淨值": "2025Q1"})   # 只取欄位
bottom = df3.cumsum().shift(1).fillna(0)  # 每根柱子的起點是前面的累計，累加-整體往下一格(拿前一個淨值)-下移後幫前格補0

fig3, ax3 = plt.subplots(figsize=(16, 9))

ax3.axhline(0, color=GRAY, linewidth=1, linestyle="--")  # 畫淨值0線
colors3 = [BLUE, RED, RED, RED, BERRY, BERRY]  # 先定義好顏色順序
ax3.bar(df3.index, df3.values, bottom=bottom.values, color=colors3)  # 畫長條圖，bottom是起點，高度是df3.values

for i, (value, base) in enumerate(zip(df3.values, bottom.values)):
    if i == 0:   # 期初淨值：寫在柱子上方
        ax3.text(i, value + 3, f"{value:.1f}（淨值）", ha="center")
    else:        # 每季的變化：寫在柱子下方
        ax3.text(i, base + value - 3, f"{value:+.1f}", ha="center", va="top", color=BERRY)

# 期末淨值：接在最後一根柱子的變化量下面
last = len(df3) - 1
end = df3.sum()                     # 期初 + 所有變化 = 期末淨值 -42.6
ax3.text(last, end - 16, f"{end:.1f}（淨值）", ha="center", va="top")
ax3.text(2, 200, "工程虧損期-160億", color=RED, ha="center", fontweight="bold")  # 寫工程虧多少
ax3.axvspan(0.55, 3.45, color=RED, alpha=0.1)  # 畫範圍
ax3.text(4.5, 200, "銀行撤資期-57億", color=BERRY, ha="center", fontweight="bold")  # 寫資金斷了多少
ax3.axvspan(3.55, 5.55, color=BERRY, alpha=0.2)  # 畫範圍
ax3.set_ylabel("淨值（億元）")
ax3.set_ylim(-80, 215)
ax3.spines[["top", "right"]].set_visible(False)

save_fig(fig3, "fig3_equity-bridge")
