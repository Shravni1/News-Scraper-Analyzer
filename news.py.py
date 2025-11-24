import streamlit as st
import requests
from bs4 import BeautifulSoup
import newspaper
from collections import Counter
import re
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Merged News Scraper + Analyzer", page_icon="📰", layout="wide")

st.title("📰 News Scraper & Analyzer")

mode = st.radio("Select Mode:", ["Analyze Single URL", "Scrape by Date"])

def extract_keywords(text, top_n=10):
    common = {'the','and','for','with','this','that','from','have','been','will','would','could'}
    words = re.findall(r'\b[a-z]{4,}\b', text.lower())
    words = [w for w in words if w not in common]
    return Counter(words).most_common(top_n)

if mode == "Analyze Single URL":
    url = st.text_input("Enter the article URL:")
    if st.button("Analyze"):
        if url:
            article = newspaper.Article(url)
            article.download()
            article.parse()
            try:
                article.nlp()
            except:
                pass

            st.subheader("Article Info")
            st.write("**Title:**", article.title)
            st.write("**Authors:**", ", ".join(article.authors) if article.authors else "Unknown")
            st.write("**Publish Date:**", article.publish_date)
            st.write("**Word Count:**", len(article.text.split()))

            st.subheader("Top Keywords")
            keywords = extract_keywords(article.text, 15)
            dfk = pd.DataFrame(keywords, columns=["Keyword","Count"])
            st.dataframe(dfk, use_container_width=True)

            st.subheader("Summary")
            st.write(article.summary)

            st.subheader("Full Content")
            st.write(article.text)

            st.download_button(
                "Download Article",
                data=article.text,
                file_name=f"{article.title[:50]}.txt",
                mime="text/plain"
            )
        else:
            st.error("Please enter a valid URL.")

else:
    st.header("Scrape News by Date")
    year = st.number_input("Year:", min_value=2000, max_value=datetime.now().year, value=2025)
    month = st.number_input("Month:", min_value=1, max_value=12, value=1)
    day = st.number_input("Day:", min_value=1, max_value=31, value=1)
    lang = st.selectbox("Language:", ["English", "Hindi"])
    if st.button("Scrape"):
        # This part depends on the specific news website Tanay used.
        # For demo: I'll show a dummy way.
        url = f"https://example-news-site.com/{lang.lower()}/{year}/{month:02d}/{day:02d}/"
        resp = requests.get(url)
        if resp.status_code == 200:
            soup = BeautifulSoup(resp.content, 'html.parser')
            # This part needs to be adapted to the **actual HTML structure** of the target site.
            articles = []
            for item in soup.select(".news-article"):
                link = item.find("a")["href"]
                title = item.get_text()
                articles.append({"title": title, "url": link})
            
            st.success(f"Found {len(articles)} articles")

            for a in articles:
                st.markdown(f"- [{a['title']}]({a['url']})")
                # You can add analysis here:
                art = newspaper.Article(a['url'])
                art.download(); art.parse()
                kws = extract_keywords(art.text, 10)
                st.write("**Keywords:**", kws)

        else:
            st.error("Could not fetch for that date/language.")

