
import streamlit as st
import requests
import pandas as pd
from datetime import date, timedelta

st.set_page_config(
    page_title="RateFlow",
    page_icon="💱",
    layout="wide"
)

API = "https://api.frankfurter.dev/v2"

CURRENCIES = {
    "MNT": "Монгол төгрөг",
    "USD": "АНУ-ын доллар",
    "EUR": "Евро",
    "CNY": "Хятадын юань",
    "KRW": "БНСУ-ын вон",
    "JPY": "Японы иен",
    "GBP": "Британийн фунт",
    "AUD": "Австралийн доллар",
    "CAD": "Канадын доллар",
    "SGD": "Сингапурын доллар",
    "CHF": "Швейцарийн франк",
    "INR": "Энэтхэгийн рупи",
    "THB": "Тайландын бат",
    "RUB": "Оросын рубль"
}

FLAGS = {
    "MNT": "🇲🇳",
    "USD": "🇺🇸",
    "EUR": "🇪🇺",
    "CNY": "🇨🇳",
    "KRW": "🇰🇷",
    "JPY": "🇯🇵",
    "GBP": "🇬🇧",
    "AUD": "🇦🇺",
    "CAD": "🇨🇦",
    "SGD": "🇸🇬",
    "CHF": "🇨🇭",
    "INR": "🇮🇳",
    "THB": "🇹🇭",
    "RUB": "🇷🇺"
}

def currency_label(code):
    return f"{FLAGS.get(code, '💱')} {code} - {CURRENCIES[code]}"

@st.cache_data(ttl=3600)
def get_rate(base, quote):
    if base == quote:
        return 1.0, str(date.today())

    url = f"{API}/rate/{base}/{quote}"
    response = requests.get(url, timeout=15)
    response.raise_for_status()

    data = response.json()
    return data["rate"], data["date"]

@st.cache_data(ttl=3600)
def get_mnt_rates():
    url = f"{API}/rates"
    params = {
        "base": "MNT",
        "quotes": ",".join(CURRENCIES.keys())
    }

    response = requests.get(
        url, params=params, timeout=20
    )
    response.raise_for_status()

    return response.json()

@st.cache_data(ttl=3600)
def get_history(base, quote, start, end):
    url = f"{API}/rates"
    params = {
        "base": base,
        "quotes": quote,
        "from": start,
        "to": end
    }

    response = requests.get(
        url, params=params, timeout=20
    )
    response.raise_for_status()

    return response.json()

# ---------------- DESIGN ----------------

st.markdown("""
<style>
.stApp {
    background-color: #f5f8ff;
}
h1, h2, h3 {
    color: #163b70;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #e2eaf7;
}
</style>
""", unsafe_allow_html=True)

st.title("💱 RateFlow")
st.caption("Валютын ханш • Хөрвүүлэлт • Ханшийн түүх")

st.sidebar.title("RateFlow")
page = st.sidebar.radio(
    "Үндсэн цэс",
    [
        "🏠 Нүүр хуудас",
        "💱 Валют хөрвүүлэх",
        "📊 Ханшийн график",
        "⭐ Миний валютууд"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("Ханшийн эх сурвалж: Frankfurter API")

# ---------------- HOME ----------------

if page == "🏠 Нүүр хуудас":
    st.header("Өнөөдрийн валютын ханш")
    st.write(
        "Монгол төгрөгтэй харьцуулсан "
        "валютын лавлах ханш."
    )

    try:
        data = get_mnt_rates()

        rate_map = {
            item["quote"]: item["rate"]
            for item in data
        }

        columns = st.columns(4)

        popular = ["USD", "CNY", "KRW", "EUR"]

        for i, code in enumerate(popular):
            rate = rate_map.get(code)

            if rate:
                columns[i].metric(
                    f"{FLAGS[code]} {code}",
                    f"{1 / rate:,.2f} ₮"
                )

        st.subheader("Валютын ханшийн хүснэгт")

        search = st.text_input(
            "Валют хайх",
            placeholder="USD, KRW, CNY..."
        ).upper().strip()

        rows = []

        for code in CURRENCIES:
            if code == "MNT":
                continue

            if search and search not in code:
                continue

            rate = rate_map.get(code)

            if rate:
                rows.append({
                    "Валют": code,
                    "Нэр": CURRENCIES[code],
                    "1 валютын ханш (₮)": round(1 / rate, 2)
                })

        df = pd.DataFrame(rows)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Ханш нь лавлах ханш бөгөөд "
            "банк, валют арилжааны газрын "
            "авах/зарах ханшаас ялгаатай байж болно."
        )

    except Exception as e:
        st.error(
            "Ханш татахад алдаа гарлаа. "
            "Интернэтээ шалгаад дахин оролдоно уу."
        )

# ---------------- CONVERTER ----------------

elif page == "💱 Валют хөрвүүлэх":
    st.header("Валют хөрвүүлэгч")
    st.write("Хүссэн дүнгээ өөр валют руу хөрвүүлээрэй.")

    col1, col2 = st.columns(2)

    with col1:
        amount = st.number_input(
            "Мөнгөн дүн",
            min_value=0.0,
            value=10000.0,
            step=1000.0
        )

        base = st.selectbox(
            "Эх валют",
            list(CURRENCIES.keys()),
            index=0,
            format_func=currency_label
        )

    with col2:
        quote = st.selectbox(
            "Хөрвүүлэх валют",
            list(CURRENCIES.keys()),
            index=1,
            format_func=currency_label
        )

    if st.button("Хөрвүүлэх", type="primary"):
        try:
            rate, rate_date = get_rate(base, quote)
            result = amount * rate

            st.success(
                f"{amount:,.2f} {base} = "
                f"{result:,.2f} {quote}"
            )

            st.info(
                f"1 {base} = {rate:,.6f} {quote}"
            )

            st.caption(f"Ханшийн огноо: {rate_date}")

        except Exception:
            st.error("Ханш авах боломжгүй байна.")

# ---------------- CHART ----------------

elif page == "📊 Ханшийн график":
    st.header("Ханшийн өөрчлөлтийн график")

    col1, col2 = st.columns(2)

    with col1:
        base = st.selectbox(
            "Эх валют",
            list(CURRENCIES.keys()),
            index=1,
            format_func=currency_label
        )

    with col2:
        quote = st.selectbox(
            "Харьцуулах валют",
            list(CURRENCIES.keys()),
            index=0,
            format_func=currency_label
        )

    start = st.date_input(
        "Эхлэх огноо",
        value=date.today() - timedelta(days=30)
    )

    end = st.date_input(
        "Дуусах огноо",
        value=date.today()
    )

    if st.button("График харах"):
        if start > end:
            st.warning("Огноогоо зөв сонгоно уу.")

        else:
            try:
                history = get_history(
                    base,
                    quote,
                    start.isoformat(),
                    end.isoformat()
                )

                if history:
                    df = pd.DataFrame(history)

                    df["date"] = pd.to_datetime(df["date"])

                    df = df.sort_values("date")

                    df = df.set_index("date")

                    st.line_chart(df["rate"])

                    st.dataframe(
                        df[["rate"]],
                        use_container_width=True
                    )

                else:
                    st.info("Энэ хугацаанд ханш олдсонгүй.")

            except Exception:
                st.error("График татахад алдаа гарлаа.")

# ---------------- FAVORITES ----------------

elif page == "⭐ Миний валютууд":
    st.header("Миний валютууд")

    if "favorites" not in st.session_state:
        st.session_state.favorites = [
            "USD", "CNY", "KRW"
        ]

    selected = st.multiselect(
        "Дуртай валютуудаа сонго",
        list(CURRENCIES.keys()),
        default=st.session_state.favorites,
        format_func=currency_label
    )

    st.session_state.favorites = selected

    if st.button("Ханш харах"):
        for code in selected:
            try:
                rate, rate_date = get_rate(
                    code, "MNT"
                )

                st.metric(
                    currency_label(code),
                    f"{rate:,.2f} ₮"
                )

            except Exception:
                st.warning(f"{code} ханш олдсонгүй.")

st.markdown("---")
st.caption(
    "RateFlow © 2026 | "
    "Валютын ханшийн мэдээлэл лавлах зориулалттай."
)

@st.cache_data(ttl=3600)
def get_mongolbank_rates():
    url = "https://www.mongolbank.mn/api/v1/currencyrate"

    response = requests.get(url, timeout=15)
    response.raise_for_status()

    data = response.json()

    if not data.get("success"):
        raise ValueError("Монголбанкны мэдээлэл олдсонгүй")

    return data["result"]

