import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from PIL import Image
import os
os.makedirs("output", exist_ok=True)

# ---- 1. LOAD ----
df = pd.read_excel("12600637.xlsx", sheet_name="Daily Log", header=4)
df.columns = ["Date","Sleep","Fitness","Study","Coding","Class","Attended",
              "Other","Total","Free","Feeling","Satisfaction","Energy","Notes"]

# ---- 2. CLEAN ----
df = df.drop_duplicates("Date")          # remove repeated dates
df = df.sort_values("Date")              # sort by date
df = df[df["Total"] <= 1440].copy()      # keep valid days

words = {"very unsatisfied":1, "unsatisfied":2, "neutral":3, "satisfied":4,
         "very satisfied":5, "low":1, "medium":3, "high":5}
for col in ["Satisfaction", "Energy"]:
    df[col] = df[col].str.lower().str.strip().str.replace("satish", "satis")
    df[col] = df[col].map(words)         # words -> numbers

print("Valid days:", len(df), "| DCI:", round(len(df) / 110 * 100, 1), "%")

# ---- 3. INDICES ----
df["SRI"] = df["Sleep"] / 480 * 100
df["FI"]  = df["Fitness"] / 45 * 100
df["STI"] = df["Study"] / 120 * 100
df["TPI"] = df["Coding"] / 120 * 100
df["CLI"] = df["Class"] / 1440 * 100
df["AAI"] = df["Attended"] / 7 * 100
df["OAI"] = df["Other"] / 1440 * 100
df["ABI"] = df["Free"] / 1440 * 100
df["EI"]  = df["Energy"] / 5 * 100
df["PAI"] = (df["SRI"] + df["FI"] + df["STI"] + df["TPI"] + df["AAI"] + df["EI"]) / 6

# ---- 4. PHASE AND WEEKDAY/WEEKEND ----
df["Phase"] = "Phase 2"
df.loc[df["Date"] <= "2026-09-21", "Phase"] = "Phase 1"
df["Day"] = "Weekday"
df.loc[df["Date"].dt.dayofweek >= 5, "Day"] = "Weekend"

idx = ["SRI","FI","STI","TPI","CLI","AAI","OAI","ABI","EI","PAI"]
print(df.groupby("Phase")[idx].mean().round(1).T)
print(df.groupby("Day")[idx].mean().round(1).T)
print("Sleep vs Energy:", round(df["Sleep"].corr(df["Energy"]), 2))
print("Coding vs Satisfaction:", round(df["Coding"].corr(df["Satisfaction"]), 2))

# ---- 5. CHARTS ----
acts = ["Sleep","Study","Coding","Class","Fitness","Other","Free"]

# 1 Line plot
plt.plot(df["Date"], df["PAI"].rolling(7).mean(), label="PAI")
plt.plot(df["Date"], df["TPI"].rolling(7).mean(), label="TPI")
plt.plot(df["Date"], df["AAI"].rolling(7).mean(), label="AAI")
plt.axvline(pd.Timestamp("2026-09-21"), color="red", linestyle="--")
plt.title("Trend (7-day average)"); plt.legend(); plt.xticks(rotation=30)
plt.savefig("output/1_line.png"); plt.show()

# 2 Stacked bar
df["Week"] = df["Date"].dt.isocalendar().week
df.groupby("Week")[acts].mean().plot(kind="bar", stacked=True)
plt.title("Weekly time split")
plt.savefig("output/2_bar.png"); plt.show()

# 3 Pie
plt.pie(df[acts].mean(), labels=acts, autopct="%1.1f%%")
plt.title("Share of the day")
plt.savefig("output/3_pie.png"); plt.show()

# 4 Box plot
sns.boxplot(data=df, x="Day", y="Sleep")
plt.title("Sleep")
plt.savefig("output/4_box.png"); plt.show()

# 5 Histogram
sns.histplot(data=df, x="Coding", hue="Day")
plt.title("Coding")
plt.savefig("output/5_hist.png"); plt.show()

# 6 Scatter
sns.regplot(data=df, x="Sleep", y="Energy")
plt.title("Sleep vs Energy")
plt.savefig("output/6_scatter.png"); plt.show()

# 7 Heatmap
sns.heatmap(df[acts + ["Energy", "Satisfaction"]].corr(), annot=True)
plt.title("Heatmap")
plt.savefig("output/7_heatmap.png"); plt.show()

# 8 Four charts in one figure
fig, ax = plt.subplots(2, 2, figsize=(12, 8))
ax[0, 0].plot(df["Date"], df["PAI"].rolling(7).mean())
df.groupby("Phase")[acts].mean().T.plot(kind="bar", ax=ax[0, 1])
sns.boxplot(data=df, x="Day", y="Sleep", ax=ax[1, 0])
sns.regplot(data=df, x="Sleep", y="Energy", ax=ax[1, 1])
plt.tight_layout()
plt.savefig("output/8_four.png"); plt.show()

# ---- 6. IMAGE BOARD ----
board = Image.new("RGB", (1200, 720), "white")
names = ["1_line", "2_bar", "4_box", "6_scatter"]
for i in range(4):
    img = Image.open("output/" + names[i] + ".png").convert("RGB")
    img = img.resize((580, 340))
    board.paste(img, ((i % 2) * 600, (i // 2) * 360))
board.save("output/board.png")