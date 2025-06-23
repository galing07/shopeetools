import streamlit as st
import requests
import pandas as pd

def fetch_products(keyword, max_pages=1):
    results = []
    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    for page in range(max_pages):
        url = f"https://shopee.co.id/api/v4/search/search_items?by=relevancy&keyword={keyword}&limit=50&newest={page * 50}&order=desc&page_type=search"
        res = requests.get(url, headers=headers)

        if res.status_code == 200:
            data = res.json()
            for item in data.get("items", []):
                product = item["item_basic"]
                has_video = product.get("has_video", False)
                if not has_video:
                    results.append({
                        "Nama Produk": product["name"],
                        "Harga": product["price"] / 100000,
                        "Terjual": product.get("sold", 0),
                        "Toko": product["shopid"],
                        "Link": f"https://shopee.co.id/product/{product['shopid']}/{product['itemid']}"
                    })
        else:
            st.warning("Gagal mengambil data dari Shopee. Coba lagi nanti.")
            break

    return pd.DataFrame(results)

# UI Streamlit
st.title("🔍 Riset Produk Shopee Affiliate Tanpa Video")
keyword = st.text_input("Masukkan Kata Kunci Produk")

if st.button("Cari"):
    if keyword:
        with st.spinner("Mengambil data dari Shopee..."):
            df = fetch_products(keyword, max_pages=3)
        if not df.empty:
            st.success(f"Ditemukan {len(df)} produk tanpa video promosi.")
            st.dataframe(df)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download hasil dalam CSV",
                data=csv,
                file_name="produk_tanpa_video.csv",
                mime="text/csv",
            )
        else:
            st.info("Tidak ditemukan produk tanpa video untuk kata kunci tersebut.")
    else:
        st.warning("Masukkan kata kunci terlebih dahulu.")
