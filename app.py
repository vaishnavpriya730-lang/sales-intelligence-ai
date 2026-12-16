import numpy as np
import pandas as pd
import streamlit as st


# ---------------------------------------------------------------
# PART 1: Calculation functions
# ---------------------------------------------------------------

def load_data(file):
    """CSV padhta hai aur saaf karta hai."""
    data = pd.read_csv(file)
    data.columns = [c.strip() for c in data.columns]
    data["Sales"] = pd.to_numeric(data["Sales"], errors="coerce")
    if "Date" in data.columns:
        data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data = data.dropna(subset=["Sales"]).reset_index(drop=True)
    return data


def daily_sales(data):
    """Har din ki total sales (agar Date column ho)."""
    return data.groupby("Date", as_index=False)["Sales"].sum().sort_values("Date")


def analyze_sales(data):
    """Overall summary. Growth = aakhri din ki sale ko pichle din se compare."""
    total = data["Sales"].sum()
    average = data["Sales"].mean()
    orders = len(data)

    growth = 0.0
    if "Date" in data.columns and data["Date"].notna().any():
        days = daily_sales(data)["Sales"].values
        if len(days) >= 2 and days[-2] != 0:
            growth = (days[-1] - days[-2]) / days[-2] * 100

    return {
        "Total Sales": round(float(total), 2),
        "Average Sales": round(float(average), 2),
        "Total Orders": int(orders),
        "Sales Growth": round(float(growth), 2),
    }


def product_summary(data):
    """Har product ki total sales, quantity aur share."""
    if "Product" not in data.columns:
        return None
    summary = (
        data.groupby("Product", as_index=False)
        .agg(Total_Sales=("Sales", "sum"))
        .sort_values("Total_Sales", ascending=False)
    )
    if "Quantity" in data.columns:
        qty = data.groupby("Product")["Quantity"].sum().rename("Quantity")
        summary = summary.merge(qty, left_on="Product", right_index=True)
    total = summary["Total_Sales"].sum()
    summary["Share %"] = (summary["Total_Sales"] / total * 100).round(1)
    summary["Total_Sales"] = summary["Total_Sales"].round(2)
    return summary.rename(columns={"Total_Sales": "Total Sales"})


def predict_sales(values, steps=1):
    """Seedhi trend line se agle steps ka andaza."""
    values = np.asarray(values, dtype=float)
    if len(values) == 0:
        return [0.0] * steps
    if len(values) < 2:
        return [round(float(values[-1]), 2)] * steps

    x = np.arange(len(values))
    slope, intercept = np.polyfit(x, values, 1)
    future_x = np.arange(len(values), len(values) + steps)
    future = slope * future_x + intercept
    return [round(max(float(v), 0.0), 2) for v in future]


def monthly_summary(data):
    """Har mahine ki total sales aur pichle mahine se growth %."""
    if "Date" not in data.columns or data["Date"].isna().all():
        return None
    monthly = (
        data.dropna(subset=["Date"])
        .assign(Month=lambda d: d["Date"].dt.to_period("M").astype(str))
        .groupby("Month", as_index=False)["Sales"]
        .sum()
        .rename(columns={"Sales": "Total Sales"})
    )
    monthly["Growth %"] = monthly["Total Sales"].pct_change() * 100
    monthly["Growth %"] = monthly["Growth %"].round(1)
    monthly["Total Sales"] = monthly["Total Sales"].round(2)
    return monthly


def product_alerts(data, days=7, drop_limit=15):
    """Last 7 din ki average sale ko pichle 7 din se compare karta hai.
    Agar kisi product ki sale 15% se zyada gir gayi, to alert deta hai."""
    if "Product" not in data.columns or "Date" not in data.columns:
        return []
    dated = data.dropna(subset=["Date"])
    if dated.empty:
        return []

    last_day = dated["Date"].max()
    recent_start = last_day - pd.Timedelta(days=days - 1)
    previous_start = recent_start - pd.Timedelta(days=days)

    alerts = []
    for product, grp in dated.groupby("Product"):
        recent = grp[grp["Date"] >= recent_start]["Sales"].sum()
        previous = grp[(grp["Date"] >= previous_start) & (grp["Date"] < recent_start)]["Sales"].sum()
        if previous <= 0:
            continue
        change = (recent - previous) / previous * 100
        if change <= -drop_limit:
            alerts.append(
                f"{product}: pichle {days} din me sale {abs(round(change, 1))}% gir gayi."
            )
    return alerts


def backtest_accuracy(values, test_size=3):
    """Purane data ke aakhri din chhodkar model ko sikhata hai,
    phir un chhode hue dinon par andaza laga kar galti nikalta hai.
    MAE = average galti (rupaye me)
    MAPE = average galti (percent me). Jitna kam, utna accurate."""
    values = np.asarray(values, dtype=float)
    if len(values) < test_size + 3:
        return None

    train = values[:-test_size]
    actual = values[-test_size:]

    x = np.arange(len(train))
    slope, intercept = np.polyfit(x, train, 1)
    future_x = np.arange(len(train), len(train) + test_size)
    predicted = slope * future_x + intercept

    mae = np.mean(np.abs(actual - predicted))
    nonzero = actual != 0
    mape = np.mean(np.abs((actual[nonzero] - predicted[nonzero]) / actual[nonzero])) * 100

    return {
        "MAE": round(float(mae), 2),
        "MAPE": round(float(mape), 2),
        "Test days": int(test_size),
    }


def get_insights(data, result, products):
    """Simple bhasha me suggestions."""
    tips = []
    growth = result["Sales Growth"]

    if growth > 0:
        tips.append(f"Achhi khabar: aakhri din ki sale pichle din se {growth}% badhi hai.")
    elif growth < 0:
        tips.append(f"Dhyan do: aakhri din ki sale pichle din se {abs(growth)}% ghati hai.")
    else:
        tips.append("Aakhri din ki sale pichle din jitni hi rahi.")

    if products is not None and len(products) > 0:
        best = products.iloc[0]
        worst = products.iloc[-1]
        tips.append(
            f"Sabse zyada bikne wala product: {best['Product']} "
            f"(kul sale {best['Total Sales']})."
        )
        tips.append(
            f"Sabse kam bikne wala product: {worst['Product']}. "
            "Iske liye offer ya price check karna chahiye."
        )
    return tips


# ---------------------------------------------------------------
# PART 2: Screen
# ---------------------------------------------------------------

st.set_page_config(page_title="Sales Intelligence AI", page_icon="📈", layout="wide")

st.title("📈 Sales Intelligence AI")
st.subheader("Don't just track sales. Predict, prevent and grow.")

uploaded_file = st.file_uploader("Upload Your Sales CSV File", type=["csv"])

if uploaded_file is not None:
    data = load_data(uploaded_file)
else:
    st.info("Koi file upload nahi hui, isliye sample data dikh raha hai.")
    sample = pd.DataFrame({"Sales": [1000, 1200, 1500, 1800, 2000]})
    data = sample

if "Sales" not in data.columns:
    st.error("CSV me 'Sales' column nahi mila.")
    st.stop()

if data.empty:
    st.error("Sales column me koi sahi number nahi mila.")
    st.stop()

has_date = "Date" in data.columns and data["Date"].notna().any()
has_product = "Product" in data.columns

# Filter: product chuno (sirf agar Product column ho)
if has_product:
    all_products = sorted(data["Product"].dropna().unique().tolist())
    chosen = st.multiselect("Product chuno (khali chhodo to sab dikhenge)", all_products)
    if chosen:
        data = data[data["Product"].isin(chosen)].reset_index(drop=True)

result = analyze_sales(data)
products = product_summary(data)

# Upar ke 4 dabbe
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Sales", result["Total Sales"])
c2.metric("Average Sales", result["Average Sales"])
c3.metric("Total Orders", result["Total Orders"])
c4.metric("Sales Growth", f'{result["Sales Growth"]}%')

# Din ke hisaab se trend
st.subheader("Sales Trend (din ke hisaab se)")
if has_date:
    trend = daily_sales(data).set_index("Date")["Sales"]
    st.line_chart(trend)
else:
    st.line_chart(data["Sales"])
    st.caption("Date column nahi mila, isliye row ke hisaab se chart bana.")

# Product analysis
if products is not None:
    st.subheader("Product wise Sales")
    left, right = st.columns([2, 1])
    with left:
        st.bar_chart(products.set_index("Product")["Total Sales"])
    with right:
        st.dataframe(products, hide_index=True)

# Prediction
st.subheader("Next Sales Prediction")
steps = st.slider("Kitne agle din/step ka andaza chahiye?", 1, 10, 3)

if has_date:
    series = daily_sales(data)["Sales"].values
    label = "din"
else:
    series = data["Sales"].values
    label = "row"

future = predict_sales(series, steps)
st.success(f"Agla {label} ka predicted sales: ₹{future[0]}")

future_df = pd.DataFrame(
    {"Step": [f"Next {i + 1} {label}" for i in range(steps)], "Predicted Sales": future}
)
st.table(future_df)

# Prediction ki accuracy
st.subheader("Prediction ki Accuracy")
if has_date:
    acc_series = daily_sales(data)["Sales"].values
    acc_label = "din"
else:
    acc_series = data["Sales"].values
    acc_label = "row"

acc = backtest_accuracy(acc_series, test_size=3)
if acc is None:
    st.info(f"Accuracy nikalne ke liye kam se kam 6 {acc_label} ka data chahiye.")
else:
    a1, a2 = st.columns(2)
    a1.metric("Average galti (MAE)", f"₹{acc['MAE']}")
    a2.metric("Galti percent me (MAPE)", f"{acc['MAPE']}%")
    st.caption(
        f"Model ne aakhri {acc['Test days']} {acc_label} chhodkar sikha, "
        "phir unka andaza laga kar check kiya. MAPE jitna kam, prediction utna sahi."
    )

# Mahine ke hisaab se analysis
monthly = monthly_summary(data)
if monthly is not None:
    st.subheader("Mahine ke hisaab se Sales")
    st.dataframe(monthly, hide_index=True)
    if len(monthly) >= 2:
        st.bar_chart(monthly.set_index("Month")["Total Sales"])

# Chetavani (alerts)
st.subheader("⚠️ Chetavani (Alerts)")
alerts = product_alerts(data)
if alerts:
    for a in alerts:
        st.warning(a)
else:
    st.success("Koi bada giravat nahi mila. Sab products theek chal rahe hain.")

# Insights
st.subheader("AI Insights")
for tip in get_insights(data, result, products):
    st.write("• " + tip)

# Data dekhna aur download
with st.expander("Apna data dekho"):
    st.dataframe(data)

st.download_button(
    "Prediction download karo (CSV)",
    future_df.to_csv(index=False).encode("utf-8"),
    file_name="prediction.csv",
    mime="text/csv",
)
