
import streamlit as st
import requests

st.set_page_config(
    page_title="RateFlow",
    page_icon="💱",
    layout="centered"
)

st.title("💱 RateFlow")
st.subheader("Currency Exchange & Converter")

st.write("Валютын ханшийг хөрвүүлэх")

currencies = {
    "MNT - Mongolian Tugrik": "MNT",
    "USD - US Dollar": "USD",
    "EUR - Euro": "EUR",
    "CNY - Chinese Yuan": "CNY",
    "KRW - Korean Won": "KRW",
    "JPY - Japanese Yen": "JPY"
}

currency_names = list(currencies.keys())

from_currency = st.selectbox(
    "From currency",
    currency_names
)

to_currency = st.selectbox(
    "To currency",
    currency_names,
    index=0
)

amount = st.number_input(
    "Amount",
    min_value=0.0,
    value=1.0
)

if st.button("Convert"):
    from_code = currencies[from_currency]
    to_code = currencies[to_currency]

    try:
        url = (
            f"https://api.frankfurter.dev/v2/rate/"
            f"{from_code}/{to_code}"
        )

        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()
        rate = data["rate"]

        result = amount * rate

        st.success(
            f"{amount:,.2f} {from_code} = "
            f"{result:,.2f} {to_code}"
        )

        st.caption(
            f"1 {from_code} = {rate:,.4f} {to_code}"
        )

        st.caption(
            f"Rate date: {data['date']}"
        )

    except Exception:
        st.error(
            "Ханш авахад алдаа гарлаа. "
            "Дахин оролдоно уу."
        )
