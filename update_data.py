import yfinance as yf
import pandas as pd

data = yf.download(["EGP=X", "GC=F"], period="5y")["Close"]
df = data.rename(columns={"EGP=X": "usd_egp", "GC=F": "gold_usd_oz"})

# الأيام المقفولة بس
df = df[df.index < pd.Timestamp.today().normalize()].copy()

# لو المصدر وقع، ما نكتبش فوق الملف القديم
if len(df) < 1000 or df.tail(5).isna().all().any():
    raise SystemExit("Download failed, old files kept")

df.to_csv("raw_data.csv")

df["gold_filled"] = df["gold_usd_oz"].isna()
df["usd_filled"] = df["usd_egp"].isna()
df[["usd_egp", "gold_usd_oz"]] = df[["usd_egp", "gold_usd_oz"]].ffill()
df["gold24_egp_gram"] = df["gold_usd_oz"] / 31.1035 * df["usd_egp"]
df["usd_daily_pct"] = df["usd_egp"].pct_change() * 100
df["gold_daily_pct"] = df["gold24_egp_gram"].pct_change() * 100
df["usd_ma30"] = df["usd_egp"].rolling(30).mean()
df["usd_volatility30"] = df["usd_daily_pct"].rolling(30).std()

# قفزة أكبر من 2% ورجعت تاني يوم
c = df["usd_daily_pct"]
df["usd_suspect"] = (c.abs() > 2) & (c.shift(-1).abs() > 2) & (c * c.shift(-1) < 0)

df.to_csv("clean_data.csv")
print("Updated to", df.index.max().date())
