import streamlit as st
import pandas as pd
from io import BytesIO
from ofxparse import OfxParser


def split_ofx_header_and_body(raw_bytes: bytes):
    """
    Many OFX v1 files have:
      HEADER lines (key:value)
      blank line
      <OFX> ... body
    This tries to find the first '<' and treats everything before as header text.
    """
    # Decode as best-effort (banks vary)
    text = raw_bytes.decode("utf-8", errors="ignore")

    # Find first tag
    first_tag = text.find("<")
    if first_tag == -1:
        return "", text

    header = text[:first_tag].strip()
    body = text[first_tag:].strip()
    return header, body


def parse_ofx(raw_bytes: bytes):
    """
    Parse OFX (SGML or XML-ish) using ofxparse.
    We pass a file-like bytes object.
    """
    # ofxparse works best with bytes IO directly
    return OfxParser.parse(BytesIO(raw_bytes))


def ofx_to_dataframe(ofx):
    rows = []
    for acct in ofx.accounts:
        stmt = acct.statement
        post = acct.statement.positions
        for i, txn in enumerate(stmt.transactions, start=1):
            print(txn.__dict__)
            # Try multiple possible date fields
            date_val = getattr(txn, "tradeDate", None)
            
            if date_val is not None and hasattr(date_val, "date"):
              date_val = date_val.date()

            rows.append({
                # "row": i,  # always present (keeps stable ordering)
                # "account_id": getattr(acct, "account_id", None),
                "date": date_val,                 # may be None
                "type": getattr(txn, "type", None),
                "units": float(getattr(txn, "units", 0) or 0),
                "total": getattr(txn, "total", "") or "",
                "memo": getattr(txn, "memo", "") or "",
                "fitid": getattr(txn, "id", None),
            })

    df = pd.DataFrame(rows)

    df["type"] = df["type"].astype(str).str[:-2]

    df.sort_values(by=["date"], inplace=True)

    return df,post


st.set_page_config(page_title="OFX Reader", layout="wide")
st.title("John Hancock OFX Reader")

st.divider()



uploaded = st.sidebar.file_uploader("Upload an OFX/QFX file", type=["ofx", "qfx"])

if uploaded:
    raw = uploaded.getvalue()

    header, body_preview = split_ofx_header_and_body(raw)

    # with st.expander("Show OFX header (debug)"):
    #     st.code(header if header else "(No header detected)")

    # with st.expander("Show first ~80 lines of OFX body (debug)"):
    #     st.code("\n".join(body_preview.splitlines()[:80]))

    try:
        ofx = parse_ofx(raw)
        df, post = ofx_to_dataframe(ofx)
        post_df = pd.DataFrame([p.__dict__ for p in post])


        if df.empty:
            st.warning("Parsed successfully, but no transactions were found.")
        else:
            st.subheader("Accounts Summary")

            col1, col2, col3, col4 = st.columns(4, border=True)

            df["type"] = df["type"].astype(str).str.upper().str.strip()
            counts = df["type"].value_counts()

            buy_count  = counts.get("BUY", 0)
            sell_count = counts.get("SELL", 0)
            
            with col1:
                st.metric("Buy Transactions", buy_count)
                st.write("Units bought:", round(df.loc[df["type"] == "BUY", "units"].sum(), 4))
            with col2:
                st.metric("Sell Transactions", sell_count)
                st.write("Units sold:", round(df.loc[df["type"] == "SELL", "units"].sum(), 4))

            with col3:
                st.metric("Total Transactions", len(df))
                st.write("Total Units Held:", round(post_df["units"].sum(), 4))


            with col4:
                st.metric("Account Balance", post_df["market_value"].sum())
                st.write(
                    "As of:",
                    post_df["date"].max().strftime("%B %d, %Y") if not post_df.empty else "N/A"
                )

            st.divider()

            st.subheader("Transactions")
            st.dataframe(df, use_container_width=True)

            st.subheader("Positions")
            st.dataframe(post_df, use_container_width=True)

            st.download_button(
                "Download CSV",
                df.to_csv(index=False).encode("utf-8"),
                file_name="transactions.csv",
                mime="text/csv",
            )


            
            

    except Exception as e:
        st.error("Failed to parse this OFX file.")
        st.exception(e)
else:
    st.info("Upload an OFX/QFX file to begin.")
