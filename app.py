import feedparser
import streamlit as st
import yfinance as yf
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai import errors, types
import urllib.parse
import pandas as pd

# Page setup
if "summaries" not in st.session_state:
  st.session_state["summaries"] = {}


st.set_page_config(
    page_title="QuantumPulse | Market & Research Tracker", layout="wide"
)

st.title("QuantumPulse: Market & Patent Intelligence")
st.markdown(
    "Tracking commercial momentum and scientific breakthroughs in the quantum"
    " computing industry."
)

#  SECTION 1: QUANTUM STOCK TRACKER 
st.header("1. Public Quantum Market Snapshot")

companies = {
    "IonQ (Trapped-Ion Quantum)": "IONQ",
    "Rigetti Computing (Superconducting)": "RGTI",
    "D-Wave Quantum (Quantum Annealing)": "QBTS",
    "IBM (Enterprise Quantum)": "IBM",
}

selected_company = st.selectbox("Select a Quantum Company:", list(companies.keys()))
ticker_symbol = companies[selected_company]

@st.cache_data(ttl=3600)
def get_stock_history(symbol: str):
   try:
      ticker = yf.Ticker(symbol)
      return ticker.history(period="3mo")
   except Exception:
      return pd.DataFrame()

hist = get_stock_history(ticker_symbol)


if not hist.empty:
  current_price = hist["Close"].iloc[-1]
  start_price = hist["Close"].iloc[0]
  pct_change = ((current_price - start_price) / start_price) * 100

  col1, col2 = st.columns(2)
  col1.metric("Latest Closing Price", f"${current_price:.2f}")
  col2.metric("3-Month Momentum", f"{pct_change:.1f}%")

  st.line_chart(hist["Close"])
else:
  st.warning("Could not load stock data right now. Try refreshing.")


#  SECTION 2: Gemini AI Business Summarizer
load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


@st.cache_data(ttl=3600)
def summerizer(text: str):
  try: 
    summary = client.models.generate_content(model="gemini-3.5-flash-lite", contents=text, config=types.GenerateContentConfig(system_instruction="You are a skeptical deep-tech venture capital analyst evaluating quantum computing research abstracts for near-term commercial viability. Analyze the provided paper title and abstract and output strictly 4 bullet points using exact labels: **Plain-English Takeaway:** State what the researchers actually achieved in 1–2 sentences without physics jargon. **Target Industry:** Name the single most relevant commercial sector (e.g., Cybersecurity, Pharmaceuticals, Finance, Hardware Infrastructure, or Pure Theory / No Near-Term Industry). **Commercial Readiness Score (1–10):** Assign an integer score using this strict rubric: 1–3 = Purely theoretical math/physics with no hardware path; 4–6 = Lab prototype or simulation requiring major error-correction breakthroughs; 7–8 = Demonstrable software/hardware improvement usable on current noisy quantum devices; 9–10 = Deployment-ready enterprise product. Include a 1-sentence justification citing specific evidence from the abstract. **Key Commercial Bottleneck:** Identify the main technical or economic barrier preventing companies from monetizing this today (1 sentence). Do not add introductory text, concluding remarks, or speculative hype beyond what the abstract supports.", temperature=0.3)).text
    return summary
  except errors.ServerError:
    return "AI service temporarily busy, try again"


#  SECTION 3: LIVE ARXIV QUANTUM RESEARCH 
st.header("2. Latest Scientific Breakthroughs (arXiv Quantum Physics)")
st.write("Live feed of newly published quantum computing papers:")

@st.cache_data(ttl=3600)
def fetch_papers(url):
    feed = feedparser.parse(url)
    return feed

prefixes = {"Title": "ti", "Author": "au"}#, "Subject Category": "cat"}

Filter = ""

with st.expander(f"Search filter*"):
    Filter = st.radio("Search By:", list(prefixes.keys()), horizontal=True)



# with st.expander(f"Search filter*"):
#     if st.button("Title"):
#      Filter = "Title"
#     if st.button("Author"):
#      Filter = "Author"
#     if st.button("Subject Category"):
#       Filter = "Subject Category"
st.markdown("Filter: " + Filter)
topic = st.text_input("Filter by Quantum Topic (optional):", placeholder="e.g. IonQ")

Clean_topic = topic.strip()
Encoded = urllib.parse.quote_plus(Clean_topic)

# def Chatting(content: str):
#     input = st.text_input("AI Chat Bot:", placeholder="Ask a question")
#     try: 
#         response = client.models.generate_content(model="gemini-3.5-flash-lite", contents=content, config=types.GenerateContentConfig(system_instruction="Here is a user input for you to respond to:" + input, temperature=0.3)).text
#         return response
#     except errors.ServerError:
#         return "AI service temporarily busy, try again"

if Encoded == "":
    if not fetch_papers("https://export.arxiv.org/api/query?search_query=cat:quant-ph&sortBy=submittedDate&sortOrder=descending&max_results=5").entries:
       st.info("No quantum papers matched your search.")
    for entry in fetch_papers("https://export.arxiv.org/api/query?search_query=cat:quant-ph&sortBy=submittedDate&sortOrder=descending&max_results=5").entries[:5]:
        with st.expander(f"📄 {entry.title}"):
            content = "article title:" + entry.title + ", Article abstract:" + entry.summary
            st.write(entry.summary)
            if st.button("Analysis of " + entry.title):
                Summary = summerizer(content)
                # chat_info = "article title:" + entry.title + ", Article abstract:" + entry.summary + Summary
                st.session_state["summaries"][entry.id] = Summary
                # if st.button("Chat Bot for" + entry.title):
                    # Chatting(chat_info)
            if entry.id in st.session_state["summaries"]:
                st.markdown(st.session_state["summaries"][entry.id])
            st.markdown(f"[Read Full Paper on arXiv]({entry.link})")
elif Filter == "Title":
    if not fetch_papers("https://export.arxiv.org/api/query?search_query=cat:quant-ph+AND+"+prefixes["Title"]+":"+Encoded + "&sortBy=submittedDate&sortOrder=descending&max_results=10").entries:
        st.info("No quantum papers matched your search.")
    for entry in fetch_papers("https://export.arxiv.org/api/query?search_query=cat:quant-ph+AND+"+prefixes["Title"]+":"+Encoded + "&sortBy=submittedDate&sortOrder=descending&max_results=10").entries[:10]:
        with st.expander(f"📄 {entry.title}"):
            content = "article title:" + entry.title + ", Article abstract:" + entry.summary
            st.write(entry.summary)
            if st.button("Analysis of " + entry.title):
                Summary = summerizer(content)
                # chat_info = "article title:" + entry.title + ", Article abstract:" + entry.summary + Summary
                st.session_state["summaries"][entry.id] = Summary
                # if st.button("Chat Bot for" + entry.title):
                    # Chatting(chat_info)
            if entry.id in st.session_state["summaries"]:
                st.markdown(st.session_state["summaries"][entry.id])
            st.markdown(f"[Read Full Paper on arXiv]({entry.link})")
elif Filter == "Author":
    if not fetch_papers("https://export.arxiv.org/api/query?search_query=cat:quant-ph+AND+"+prefixes["Author"]+":"+Encoded + "&sortBy=submittedDate&sortOrder=descending&max_results=10").entries:
        st.info("No quantum papers matched your search.")
    for entry in fetch_papers("https://export.arxiv.org/api/query?search_query=cat:quant-ph+AND+"+prefixes["Author"]+":"+Encoded + "&sortBy=submittedDate&sortOrder=descending&max_results=10").entries[:10]:
        with st.expander(f"📄 {entry.title}"):
            content = "article title:" + entry.title + ", Article abstract:" + entry.summary
            st.write(entry.summary)
            if st.button("Analysis of " + entry.title):
                Summary = summerizer(content)
                # chat_info = "article title:" + entry.title + ", Article abstract:" + entry.summary + Summary
                st.session_state["summaries"][entry.id] = Summary
                # if st.button("Chat Bot for" + entry.title):
                    # Chatting(chat_info)
            if entry.id in st.session_state["summaries"]:
                st.markdown(st.session_state["summaries"][entry.id])
            st.markdown(f"[Read Full Paper on arXiv]({entry.link})")
# elif Filter == "Subject Category":
#     for entry in fetch_papers("https://export.arxiv.org/api/query?search_query="+prefixes["Subject Category"]+":"+Encoded).entries[:5]:
#         with st.expander(f"📄 {entry.title}"):
#             content = "article title:" + entry.title + ", Article abstract:" + entry.summary
#             st.write(entry.summary)
#             if st.button("Analysis of " + entry.title):
#                 Summary = summerizer(content)
#                 st.session_state["summaries"][entry.id] = Summary
#             if entry.id in st.session_state["summaries"]:
#                 st.markdown(st.session_state["summaries"][entry.id])
#             st.markdown(f"[Read Full Paper on arXiv]({entry.link})")