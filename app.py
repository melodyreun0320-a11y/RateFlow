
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
    "MNT": "🇲🇳", "USD": "🇺🇸",
    "EUR": "🇪🇺", "CNY": "🇨🇳",
    "KRW": "🇰🇷", "JPY": "🇯🇵",
    "GBP": "🇬🇧", "AUD": "🇦🇺",
    "CAD": "🇨🇦", "SGD": "🇸🇬",
    "CHF": "🇨🇭", "INR": "🇮🇳",
    "THB": "🇹🇭", "RUB": "🇷🇺"
}

def label(code):
    return f"{FLAGS[code]} {code} - {CURRENCIES[code]}"

@st.cache_data(ttl=3600)
def get_rate(base, quote):
    if base == quote:
        return 1.0, str(date.today())

    url = f"{API}/rate/{base}/{quote}"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    data = r.json()
    return data["rate"], data["date"]

@st.cache_data(ttl=3600)
def get_history(base, quote, start, end):
    url = f"{API}/rates"
    params = {
        "base": base,
        "quotes": quote,
        "from": start,
        "to": end
    }
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

@st.cache_data(ttl=3600)
def get_mongolbank():
    url = "https://www.mongolbank.mn/api/v1/currencyrate"
    r = requests.get(url, timeout=15)
    r.raise_for_status()
    return r.json()

# DESIGN

st.markdown("""
<style>
.stApp {
    background-color: #f4f7fc;
}
h1, h2, h3 {
    color: #173b70;
}
div[data-testid="stMetric"] {
    background: white;
    padding: 18px;
    border-radius: 15px;
    border: 1px solid #e1e9f5;
}
</style>
""", unsafe_allow_html=True)

st.title("💱 RateFlow")
st.caption("Валютын ханш • Хөрвүүлэлт • Санхүүгийн мэдээлэл")

# MENU

st.sidebar.title("💱 RateFlow")
st.sidebar.caption("Таны валютын туслах")

page = st.sidebar.radio(
    "Үндсэн цэс",
    [
        "🏠 Нүүр хуудас",
        "💱 Валют хөрвүүлэх",
        "📊 Ханшийн график",
        "🏦 Монголбанкны ханш",
        "🏛️ Арилжааны банкнууд",
        "⭐ Миний валютууд"
    ]
)

st.sidebar.markdown("---")
st.sidebar.caption("RateFlow © 2026")

# HOME

if page == "🏠 Нүүр хуудас":

    st.header("Өнөөдрийн валютын ханш")
    st.write("Олон улсын валютын лавлах ханш")

    try:
        popular = ["USD", "EUR", "CNY", "KRW"]
        cols = st.columns(4)

        for i, code in enumerate(popular):
            rate, rate_date = get_rate(code, "MNT")
            cols[i].metric(
                f"{FLAGS[code]} {code}",
                f"{rate:,.2f} ₮"
            )

        st.caption(f"Мэдээллийн огноо: {rate_date}")

        st.subheader("Бүх валютын ханш")

        search = st.text_input(
            "Валют хайх",
            placeholder="USD, EUR, CNY..."
        ).upper().strip()

        rows = []

        for code in CURRENCIES:
            if code == "MNT":
                continue

            if search and search not in code:
                continue

            try:
                rate, _ = get_rate(code, "MNT")
                rows.append({
                    "Валют": code,
                    "Нэр": CURRENCIES[code],
                    "Ханш (₮)": round(rate, 2)
                })
            except Exception:
                continue

        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True
        )

        st.info(
            "Энэ хэсэгт олон улсын лавлах ханш харагдана. "
            "Банкны авах, зарах ханш биш."
        )

    except Exception:
        st.error("Ханш татахад алдаа гарлаа.")

# CONVERTER

elif page == "💱 Валют хөрвүүлэх":

    st.header("💱 Валют хөрвүүлэгч")
    st.write("Өөрийн хүссэн мөнгөн дүнг хөрвүүлээрэй.")

    col1, col2 = st.columns(2)

    with col1:
        amount = st.number_input(
            "Мөнгөн дүн",
            min_value=0.0,
            value=10000.0
        )

        base = st.selectbox(
            "Эх валют",
            list(CURRENCIES.keys()),
            index=0,
            format_func=label
        )

    with col2:
        quote = st.selectbox(
            "Хөрвүүлэх валют",
            list(CURRENCIES.keys()),
            index=1,
            format_func=label
        )

    if st.button("Хөрвүүлэх", type="primary"):
        try:
            rate, rate_date = get_rate(base, quote)
            result = amount * rate

            st.success(
                f"{amount:,.2f} {base} = "
                f"{result:,.2f} {quote}"
            )

            st.metric("Хөрвүүлсэн дүн", f"{result:,.2f} {quote}")
            st.write(f"1 {base} = {rate:,.6f} {quote}")
            st.caption(f"Ханшийн огноо: {rate_date}")

        except Exception:
            st.error("Ханш авахад алдаа гарлаа.")

# CHART

elif page == "📊 Ханшийн график":

    st.header("📊 Ханшийн өөрчлөлт")

    col1, col2 = st.columns(2)

    with col1:
        base = st.selectbox(
            "Эх валют",
            list(CURRENCIES.keys()),
            index=1,
            format_func=label
        )

    with col2:
        quote = st.selectbox(
            "Харьцуулах валют",
            list(CURRENCIES.keys()),
            index=0,
            format_func=label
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
                    base, quote,
                    start.isoformat(),
                    end.isoformat()
                )

                if history:
                    df = pd.DataFrame(history)
                    df["date"] = pd.to_datetime(df["date"])
                    df = df.sort_values("date")
                    df = df.set_index("date")

                    st.line_chart(df["rate"])
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("Ханшийн мэдээлэл олдсонгүй.")

            except Exception:
                st.error("График татахад алдаа гарлаа.")

# MONGOLBANK

elif page == "🏦 Монголбанкны ханш":

    st.header("🏦 Монголбанкны албан ханш")

    st.write(
        "Монголбанкны зарласан валютын лавлах ханш."
    )

    if st.button("Монголбанкны ханш татах"):
        try:
            data = get_mongolbank()

            if data.get("success"):
                result = data.get("result", {})

                rows = []

                for code, value in result.items():
                    if code == "RATE_DATE":
                        continue

                    try:
                        rows.append({
                            "Валют": code,
                            "Ханш (₮)": float(value)
                        })
                    except (ValueError, TypeError):
                        continue

                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    f"Ханшийн огноо: "
                    f"{result.get('RATE_DATE', 'Тодорхойгүй')}"
                )

            else:
                st.warning("Мэдээлэл олдсонгүй.")

        except Exception:
            st.error(
                "Монголбанкны мэдээллийг татаж чадсангүй. "
                "API-ийн хариу өөрчлөгдсөн байж болно."
            )

    st.markdown(
        "[Монголбанкны албан ёсны сайт](https://www.mongolbank.mn/)"
    )

# COMMERCIAL BANKS

elif page == "🏛️ Арилжааны банкнууд":

    st.header("🏛️ Монголын арилжааны банкнууд")

    st.write(
        "Банк бүрийн валютын авах, зарах ханш "
        "өөр өөр байдаг."
    )

    banks = {
        "Хаан банк": "https://www.khanbank.com/",
        "Голомт банк": "https://www.golomtbank.com/",
        "Төрийн банк": "https://www.statebank.mn/",
        "Хас банк": "https://www.xacbank.mn/",
        "Худалдаа хөгжлийн банк": "https://www.tdbm.mn/",
        "Капитрон банк": "https://www.capitronbank.mn/"
    }

    for bank, url in banks.items():
        with st.expander(bank):
            st.write("Албан ёсны сайтаас ханшийг шалгана уу.")
            st.link_button(
                f"{bank} сайт руу орох",
                url
            )

    st.warning(
        "Энэ хувилбарт банкны авах, зарах ханшийг "
        "автоматаар татаж байгаа биш. "
        "Банкны албан ёсны мэдээллийн холбоосыг харуулж байна."
    )

# FAVORITES

elif page == "⭐ Миний валютууд":

    st.header("⭐ Миний дуртай валютууд")

    if "favorites" not in st.session_state:
        st.session_state.favorites = [
            "USD", "CNY", "KRW"
        ]

    selected = st.multiselect(
        "Валютуудаа сонгоно уу",
        list(CURRENCIES.keys()),
        default=st.session_state.favorites,
        format_func=label
    )

    st.session_state.favorites = selected

    if st.button("Ханш харах"):
        for code in selected:
            try:
                rate, rate_date = get_rate(code, "MNT")
                st.metric(
                    label(code),
                    f"{rate:,.2f} ₮"
                )
                st.caption(f"Огноо: {rate_date}")
            except Exception:
                st.warning(f"{code} ханш олдсонгүй.")

# FOOTER

st.markdown("---")

st.caption(
    "💱 RateFlow © 2026 | "
    "Валютын ханшийн лавлах болон хөрвүүлэгч"
)
