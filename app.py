import os
import sys
import random
import requests
import pickle
import numpy as np
import streamlit as st
import streamlit.components.v1 as components
import urllib.request
import xml.etree.ElementTree as ET
from groq import Groq
from dotenv import load_dotenv

from books_recommender.logger.log import logging
from books_recommender.config.configuration import AppConfiguration
from books_recommender.pipeline.training_pipeline import TrainingPipeline
from books_recommender.exception.exception_handler import AppException

# ══════════════════════════════════════════════════════════════════
# PAGE CONFIG (MUST BE FIRST)
# ══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Libris Intelligence — AI-Powered Discovery Engine",
    page_icon="🏛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Load local .env if present
load_dotenv()

# ══════════════════════════════════════════════════════════════════
# CONFIG (Robust Env & Secret Loading)
# ══════════════════════════════════════════════════════════════════
def get_secret(key, default=""):
    """Robust secret loader: 1. Env Var, 2. st.secrets (safely), 3. Default."""
    val = os.getenv(key)
    if val: return val
    try:
        if hasattr(st, "secrets") and key in st.secrets: 
            return st.secrets[key]
    except Exception: pass
    return default

GROQ_API_KEY = get_secret("GROQ_API_KEY", "")
GROQ_MODEL   = "llama-3.1-8b-instant"

# ══════════════════════════════════════════════════════════════════
# MOOD & GENRE CONFIG
# ══════════════════════════════════════════════════════════════════
MOODS = {
    "mystery":    {"emoji": "🕵️‍♂️", "label": "Mystery",   "query": "mystery thriller", "color": "#1e293b", "desc": "Solve the puzzle"},
    "romance":    {"emoji": "💖", "label": "Romance",   "query": "romance love story", "color": "#e11d48", "desc": "Love and whispers"},
    "fantasy":    {"emoji": "🧙‍♂️", "label": "Fantasy",   "query": "epic fantasy magic", "color": "#7c3aed", "desc": "Other worlds"},
    "scifi":      {"emoji": "🚀", "label": "Sci-Fi",    "query": "science fiction space", "color": "#2563eb", "desc": "Future frontiers"},
    "horror":     {"emoji": "👹", "label": "Horror",    "query": "horror scary", "color": "#000000", "desc": "Don't turn off lights"},
    "classics":   {"emoji": "📜", "label": "Classics",  "query": "classic literature", "color": "#92400e", "desc": "Time-tested gems"},
}

MOOD_INTROS = {
    "mystery": [
        "Shhh... 🕵️‍♂️ I've gathered some files on the most puzzling cases. Ready to crack the code?",
        "Mystery mode! 🧩 Expect plot twists that will make you question your own identity.",
        "Dark alleys and hidden clues... 🕯️ These books are for the truly observant. Let's find a case.",
    ],
    "romance": [
        "Aww... 💕 Love is in the air. Let me find a story that will make your heart skip a beat.",
        "Romance time! 🌹 Whether it's slow-burn or star-crossed, prepare for all the feels.",
        "Setting the mood... 💌 Here are stories that prove love is the greatest adventure of all.",
    ],
    "fantasy": [
        "Grab your sword! ⚔️ We're heading to worlds where magic is real and dragons are the least of your problems.",
        "Epic fantasy loading... 🧙‍♂️ These tales are larger than life. Prepare to get lost in a new realm.",
        "Magic detected! ✨ Here are stories that defy the laws of physics and the limits of imagination.",
    ],
    "scifi": [
        "To the stars and beyond! 🚀 Exploring the future, space, and the strange biology of tomorrow.",
        "High-tech, low-life... 📡 Or maybe just high-concept. These books will expand your mind.",
        "Time travel and AI... 🌌 Let's see what the future holds (or what it forgot in the past).",
    ],
    "horror": [
        "Are you sure? 👹 These books are best read with a flashlight and a locked door. Good luck.",
        "Fear factor high! 🦇 I've found some stories that make the shadows feel just a bit too heavy.",
        "Nightmares incoming... 😱 Don't say I didn't warn you. Horror fans, step this way.",
    ],
    "classics": [
        "Timeless beauty... 📜 These are the foundations of literature. Sophisticated choices only.",
        "Classic mode! 🏛️ Stories that have survived centuries for a reason. Let's rediscover them.",
        "Refining the palate... 🥂 Here are the greats. Prepare for prose that sings and themes that endure.",
    ],
}

# ══════════════════════════════════════════════════════════════════
# FULL CSS — DARK LIBRARY DESIGN SYSTEM
# ══════════════════════════════════════════════════════════════════
STYLES = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Playfair+Display:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
    --bg-base:#0d0c0a; --bg-surf:#141310; --bg-card:#1c1b17;
    --bg-card2:#24231e; --bg-in:#12110e;
    --tx:#f2f1ed; --tx2:rgba(242,241,237,.60); --tx3:rgba(242,241,237,.35);
    --acc:#c08532; --acc2:#d9a24d; --acc-glow:rgba(192,133,50,.18);
    --gold:#c08532; --err:#cf2d56; --ok:#1f8a65;
    --b1:rgba(242,241,237,.08); --b2:rgba(242,241,237,.14); --b3:rgba(242,241,237,.28);
    --sh-card:0 4px 24px rgba(0,0,0,.55),0 1px 4px rgba(0,0,0,.35);
    --sh-post:0 8px 32px rgba(0,0,0,.7),0 2px 8px rgba(0,0,0,.5);
    --r4:4px;--r8:8px;--r12:12px;--r16:16px;--r24:24px;--rpill:9999px;
    --fd:'Playfair Display',Georgia,serif;
    --fu:'Inter',system-ui,sans-serif;
    --tr:150ms ease;
}

html,body,[class*="css"]{font-family:var(--fu)!important;background:var(--bg-base)!important;color:var(--tx)!important;}
.stApp{background:var(--bg-base)!important;}
#MainMenu,footer,header{visibility:hidden;}
.block-container{padding:0 2rem 7rem 2rem!important;max-width:1440px!important;}

/* Sidebar */
[data-testid="stSidebar"] {background: linear-gradient(180deg, #0a0907 0%, #050504 100%) !important; border-right: 1px solid var(--b2) !important;}
[data-testid="stSidebar"] div[data-testid="stMarkdownContainer"] p {color: #e8e8e8 !important; font-size: 0.9rem !important; font-weight: 500;}

/* Mood Grid */
.mood-grid{display:grid;grid-template-columns:repeat(6,1fr);gap:12px;margin:2rem 0;}
.mood-card{background:var(--bg-card);border:1px solid var(--b1);border-radius:var(--r16);
  padding:1.5rem 1rem;text-align:center;cursor:pointer;transition:all 200ms ease;
  position:relative;overflow:hidden; height: 100%;}
.mood-card:hover{border-color:var(--gold);transform:translateY(-5px);box-shadow:0 12px 32px rgba(0,0,0,.5);}
.mood-em{font-size:2.2rem;display:block;margin-bottom:.5rem;}
.mood-lb{font-size:.8rem;font-weight:700;color:var(--tx2);letter-spacing:.08em;text-transform:uppercase;}

/* Movie/Book Cards */
.mv-title{font-size:.8rem;font-weight:500;color:var(--tx2);line-height:1.3;margin-top:.5rem;
  overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;min-height:2rem;}
.stImage img{border-radius:var(--r12)!important;box-shadow:var(--sh-post)!important;transition:transform 250ms ease!important;}
.stImage img:hover{transform:scale(1.03)!important;}

/* Chat Bubble UI */
.chat-msgs{max-height: 450px; overflow-y: auto; padding: 1rem; border: 1px solid var(--b1); border-radius: var(--r16); background: var(--bg-in); margin-bottom: 1rem;}
.cmsg{display:flex;gap:.8rem;margin-bottom:1rem;align-items:flex-start;}
.cmsg.u{flex-direction:row-reverse;}
.cbub{max-width:85%;padding:.7rem .9rem;border-radius:18px;font-size:.9rem;line-height:1.5;}
.cbub.b{background:var(--bg-card);border:1px solid var(--b1);color:var(--tx2);border-bottom-left-radius:3px;}
.cbub.u{background:linear-gradient(135deg,var(--acc),var(--acc2));color:#000;font-weight:500;border-bottom-right-radius:3px;}
.cav{width:32px;height:32px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:var(--bg-card2);flex-shrink:0;}

/* Buttons */
.stButton>button{background:var(--bg-card)!important;color:var(--gold)!important;border:1px solid var(--gold)!important;
  border-radius:var(--r8)!important;transition:all .2s!important;width:100%!important;}
.stButton>button:hover{background:var(--gold)!important;color:#000!important;box-shadow:0 4px 15px rgba(192,133,50,.3)!important;}

/* Section Headers */
.sec-hdr{display:flex;align-items:center;gap:.7rem;margin:2rem 0 1rem;border-bottom:1px solid var(--b1);padding-bottom:.5rem;}
.sec-bar{width:4px;height:16px;background:var(--gold);border-radius:2px;}
.sec-txt{font-size:.75rem;font-weight:700;color:var(--tx3);text-transform:uppercase;letter-spacing:.12em;}

/* Unified Header */
.cmd-center{background:var(--bg-card); padding:1rem 2rem; border-radius:var(--r16); border:1px solid var(--b1); margin-bottom:2rem; display:flex; align-items:center; gap:1.5rem;}
.cmd-search{flex-grow:1;}

/* PDF Viewer */
.pdf-container{border-radius:var(--r16); overflow:hidden; border:1px solid var(--b1); background:var(--bg-in); margin-top:1rem;}

/* Premium Buttons & Cards */
.gold-btn{background:linear-gradient(135deg, var(--gold), var(--acc2))!important; color:#000!important; font-weight:700!important; border:none!important; padding:0.6rem 1.2rem!important; border-radius:var(--r8)!important; transition:all 0.2s ease!important; display:inline-flex; align-items:center; justify-content:center; gap:0.5rem; width:100%;}
.gold-btn:hover{transform:translateY(-2px); box-shadow:0 8px 20px rgba(192,133,50,0.4)!important;}
.paper-card{background:var(--bg-card); border:1px solid var(--b1); padding:1.2rem; border-radius:var(--r16); margin-bottom:1rem; border-left:4px solid var(--gold);}

/* Full Width Premium Button for Categories */
div[data-testid="stVerticalBlock"] > div:has(button[key^="cat_btn_"]) button {
    background: linear-gradient(135deg, var(--gold), var(--acc2)) !important;
    color: #000 !important;
    font-weight: 700 !important;
    border: none !important;
    padding: 1rem !important;
    height: 80px !important;
    border-radius: var(--r12) !important;
    font-size: 1rem !important;
    box-shadow: 0 4px 15px rgba(0,0,0,0.3) !important;
}
</style>
"""

# ══════════════════════════════════════════════════════════════════
# UTILS & API
# ══════════════════════════════════════════════════════════════════
@st.cache_data(ttl=3600)
def search_books_live(query: str, limit: int = 15):
    """Fetches books from Google Books API."""
    try:
        url = f"https://www.googleapis.com/books/v1/volumes?q={query}&maxResults={limit}"
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            items = r.json().get('items', [])
            books = []
            for item in items:
                info = item.get('volumeInfo', {})
                books.append({
                    "id": item.get('id'),
                    "title": info.get('title') or 'Unknown Title',
                    "author": ", ".join(info.get('authors') or ['Unknown Author']),
                    "poster_url": (info.get('imageLinks', {}).get('thumbnail') or '').replace('http://', 'https://'),
                    "description": info.get('description') or 'No description available.',
                    "published": info.get('publishedDate') or 'Unknown',
                    "genres": info.get('categories') or ['General'],
                })
            return books
    except Exception as e:
        st.error(f"Live search error: {e}")
    return []

def get_book_details_live(book_id: str):
    """Fetches specific book details from Google Books API."""
    try:
        url = f"https://www.googleapis.com/books/v1/volumes/{book_id}"
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            item = r.json()
            info = item.get('volumeInfo', {})
            return {
                "id": item.get('id'),
                "title": info.get('title') or 'Unknown Title',
                "author": ", ".join(info.get('authors') or ['Unknown Author']),
                "poster_url": (info.get('imageLinks', {}).get('thumbnail') or '').replace('http://', 'https://'),
                "description": info.get('description') or 'No description available.',
                "published": info.get('publishedDate') or 'Unknown',
                "genres": info.get('categories') or ['General'],
                "rating": info.get('averageRating') or 'N/A'
            }
    except Exception:
        pass
    return None

def groq_chat(prompt: str, context: str = "", history: list = []):
    """Chat with Groq AI."""
    if not GROQ_API_KEY:
        return "I'm offline! 🔌 Please add a `GROQ_API_KEY` to your secrets or `.env` file to chat."
    
    try:
        client = Groq(api_key=GROQ_API_KEY)
        messages = [
            {"role": "system", "content": f"You are Libris, a witty and expert AI librarian. Your voice is sophisticated but friendly. Context about the current book: {context}. Keep responses concise (under 4 sentences) and use book-related analogies."}
        ]
        messages.extend(history[-6:]) # Keep last few messages
        messages.append({"role": "user", "content": prompt})
        
        chat_completion = client.chat.completions.create(
            messages=messages,
            model=GROQ_MODEL,
            max_tokens=300,
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Oops, my circuits are tangled! 🧶 ({str(e)})"

@st.cache_data(ttl=3600)
def search_arxiv(query: str, limit: int = 5):
    """Fetches research papers from arXiv API."""
    try:
        url = f"http://export.arxiv.org/api/query?search_query=all:{query.replace(' ', '+')}&start=0&max_results={limit}"
        with urllib.request.urlopen(url) as response:
            xml_data = response.read()
            root = ET.fromstring(xml_data)
            namespace = {'atom': 'http://www.w3.org/2005/Atom'}
            entries = root.findall('atom:entry', namespace)
            
            papers = []
            for entry in entries:
                title = entry.find('atom:title', namespace).text.strip()
                summary = entry.find('atom:summary', namespace).text.strip()
                link = entry.find('atom:id', namespace).text.strip()
                papers.append({"title": title, "link": link, "summary": summary})
            return papers
    except Exception:
        return []

def get_ai_summary(title: str, description: str):
    """Generates 5 structured summary points using Groq."""
    if not GROQ_API_KEY:
        return [f"Key missing: Libris is offline for summary analysis."]
    
    try:
        client = Groq(api_key=GROQ_API_KEY)
        prompt = f"Analyze the book '{title}'. Description: {description}. Provide exactly 5 distinct, high-impact key takeaways or summary points. Format each point with a relevant emoji and keep them concise. No preamble."
        
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model=GROQ_MODEL,
            max_tokens=500,
        )
        content = chat_completion.choices[0].message.content
        # Split into list (assuming bullet points or numbered)
        points = [p.strip() for p in content.split('\n') if p.strip() and (p.strip()[0] in '•-*12345' or len(p.strip()) > 10)]
        return points[:5]
    except Exception as e:
        return [f"Could not generate summary: {str(e)}"]

# ══════════════════════════════════════════════════════════════════
# REUSE EXISTING RECO ENGINE
# ══════════════════════════════════════════════════════════════════
@st.cache_resource
def load_assets(model_path, pivot_path, rating_path):
    """Loads and caches heavy ML assets."""
    try:
        model = pickle.load(open(model_path, 'rb'))
        pivot = pickle.load(open(pivot_path, 'rb'))
        rating = pickle.load(open(rating_path, 'rb'))
        return model, pivot, rating
    except Exception as e:
        st.error(f"Error loading assets: {e}")
        return None, None, None

class RecommendationEngine:
    def __init__(self, app_config=AppConfiguration()):
        try:
            self.config = app_config.get_recommendation_config()
        except: pass

    def recommend_book_local(self, book_name):
        try:
            model, book_pivot, final_rating = load_assets(
                self.config.trained_model_path,
                self.config.book_pivot_serialized_objects,
                self.config.final_rating_serialized_objects
            )
            
            if model is None: return [], []

            book_id = np.where(book_pivot.index == book_name)[0][0]
            _, suggestion = model.kneighbors(book_pivot.iloc[book_id, :].values.reshape(1, -1), n_neighbors=7)
            
            books_list = []
            posters = []
            
            for i in range(len(suggestion[0])):
                name = book_pivot.index[suggestion[0][i]]
                if name == book_name: continue
                books_list.append(name)
                
                # Fetch poster
                try:
                    p_idx = np.where(final_rating['title'] == name)[0][0]
                    url = final_rating.iloc[p_idx]['image_url']
                    posters.append(url)
                except:
                    posters.append(None)
            
            return books_list, posters
        except Exception as e:
            return [], []

# ══════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════
if "view" not in st.session_state: st.session_state.view = "home"
if "selected_book" not in st.session_state: st.session_state.selected_book = None
if "chat_history" not in st.session_state: st.session_state.chat_history = []
if "active_mood" not in st.session_state: st.session_state.active_mood = None
if "search_query" not in st.session_state: st.session_state.search_query = None
if "selected_paper" not in st.session_state: st.session_state.selected_paper = None
if "featured_categories" not in st.session_state:
    st.session_state.featured_categories = ["AI & Machine Learning", "Java Programming", "Cloud Computing", "Python Data Science", "System Design"]

def goto_details(book):
    st.session_state.selected_book = book
    st.session_state.view = "details"
    st.session_state.chat_history = [] # Reset chat for new book
    st.rerun()

def goto_home():
    st.session_state.view = "home"
    st.session_state.active_mood = None
    st.rerun()

# ══════════════════════════════════════════════════════════════════
# UI COMPONENTS
# ══════════════════════════════════════════════════════════════════
st.markdown(STYLES, unsafe_allow_html=True)

# ── Command Center (Unified Header) ──
cmds = st.container()
with cmds:
    st.markdown("<div class='cmd-center'>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns([0.4, 1.5, 0.4, 0.4])
    with c1:
        st.markdown("<h2 style='font-family:var(--fd); color:var(--gold); margin:0;'>Libris AI</h2>", unsafe_allow_html=True)
    with c2:
        search_input = st.text_input("", placeholder="🔍 Search world libraries or archives...", label_visibility="collapsed", key="global_search")
    with c3:
        if st.button("Browse", use_container_width=True):
            if search_input: st.session_state.search_query = search_input
            st.rerun()
    with c4:
        if st.button("🏠 Home", use_container_width=True): goto_home()
    
    # ── Local Quick-Select ──
    try:
        book_names = pickle.load(open(os.path.join('artifacts', 'serialized_objects', 'book_names.pkl'), 'rb'))
        local_sel = st.selectbox("", ["-- Quick Load Library Book --"] + list(book_names), label_visibility="collapsed")
        if local_sel != "-- Quick Load Library Book --":
            goto_details({"title": local_sel, "id": f"local_{local_sel}", "is_local": True})
    except: pass
    st.markdown("</div>", unsafe_allow_html=True)

# ── Sidebar removed ──

# ── Header ──
st.markdown(f"<div style='text-align:center; padding: 2rem 0;'><h1 style='font-family:var(--fd); font-size:3.5rem; letter-spacing:-0.03em;'>Libris <span style='color:var(--gold);'>Intelligence</span></h1><p style='color:var(--tx3); text-transform:uppercase; letter-spacing:0.12em; font-size:0.8rem;'>Global Discovery Engine for Literature & Scientific Research</p></div>", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════
# VIEW: HOME
# ══════════════════════════════════════════════════════════════════
# ══════════════════════════════════════════════════════════════════
# VIEW: HOME
# ══════════════════════════════════════════════════════════════════
if st.session_state.view == "home":
    
    # ── CASE 1: SEARCH ACTIVE ──
    if st.session_state.search_query:
        q = st.session_state.search_query
        st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Search Results for: {q}</div></div>", unsafe_allow_html=True)
        
        with st.spinner("Searching libraries..."):
            live_books = search_books_live(q, limit=12)
            
        if live_books:
            b_cols = st.columns(6, gap="medium")
            for idx, b in enumerate(live_books):
                with b_cols[idx % 6]:
                    if b['poster_url']: st.image(b['poster_url'], use_container_width=True)
                    else: st.markdown("<div style='aspect-ratio:2/3; background:#222; border-radius:12px; display:flex; align-items:center; justify-content:center;'>📚</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='mv-title'>{b['title']}</div>", unsafe_allow_html=True)
                    if st.button("Details", key=f"srch_det_{b['id']}"): goto_details(b)
        else:
            # ── FALLBACK SIDE-BY-SIDE ──
            st.warning("No direct book matches found in the active catalog.")
            l_fall, r_fall = st.columns([1.2, 1], gap="large")
            
            with l_fall:
                st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Related Academic Research (arXiv)</div></div>", unsafe_allow_html=True)
                papers = search_arxiv(q, limit=5)
                if papers:
                    for p in papers:
                        with st.container():
                            st.markdown(f"""<div class='paper-card'>
                                <h4 style='color:var(--gold); margin-bottom:0.5rem;'>{p['title']}</h4>
                                <p style='font-size:0.8rem; color:var(--tx2); margin-bottom:1rem;'>{p['summary'][:250]}...</p>
                            </div>""", unsafe_allow_html=True)
                            
                            c_p1, c_p2 = st.columns([1,1])
                            with c_p1:
                                if st.button(f"📖 Read Paper", key=f"read_{p['link']}"):
                                    st.session_state.selected_paper = p
                                    st.session_state.view = "paper_viewer"
                                    st.rerun()
                            with c_p2:
                                pdf_link = p['link'].replace('abs', 'pdf') + ".pdf"
                                st.link_button("📥 Direct PDF", pdf_link, use_container_width=True)
                else:
                    st.info("No research papers found for this topic.")
            
            with r_fall:
                st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Explore Library Archives</div></div>", unsafe_allow_html=True)
                # Random sample from local names
                try:
                    book_names = list(pickle.load(open(os.path.join('artifacts', 'serialized_objects', 'book_names.pkl'), 'rb')))
                    sampled = random.sample(book_names, min(6, len(book_names)))
                    f_cols = st.columns(2)
                    for i, name in enumerate(sampled):
                        with f_cols[i % 2]:
                            st.markdown(f"<div class='mood-card' style='padding:1rem;'><div style='font-size:0.7rem; color:var(--gold);'>{name[:40]}...</div></div>", unsafe_allow_html=True)
                            if st.button("Explore", key=f"fall_loc_{i}"):
                                goto_details({"title": name, "id": f"local_{name}", "is_local": True})
                except: st.info("Local library is currently processing updates.")

        if st.button("← Clear Search"):
            st.session_state.search_query = None
            st.rerun()

    # ── CASE 2: MOOD ACTIVE ──
    elif st.session_state.active_mood:
        mi = MOODS[st.session_state.active_mood]
        st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>{mi['label']} Picks</div></div>", unsafe_allow_html=True)
        with st.spinner(f"Curating {mi['label']}..."):
            books = search_books_live(mi['query'], limit=12)
        
        if books:
            b_cols = st.columns(6, gap="medium")
            for idx, b in enumerate(books):
                with b_cols[idx % 6]:
                    if b['poster_url']: st.image(b['poster_url'], use_container_width=True)
                    st.markdown(f"<div class='mv-title'>{b['title']}</div>", unsafe_allow_html=True)
                    if st.button("Details", key=f"mood_det_{b['id']}"): goto_details(b)
        
        if st.button("← Back to Home"):
            st.session_state.active_mood = None
            st.rerun()

    # ── CASE 3: DEFAULT HOME ──
    else:
        # Featured Categories
        st.markdown("<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Tech Specializations</div></div>", unsafe_allow_html=True)
        cat_cols = st.columns(len(st.session_state.featured_categories))
        for i, cat in enumerate(st.session_state.featured_categories):
            with cat_cols[i]:
                if st.button(cat.upper(), key=f"cat_btn_{i}", use_container_width=True):
                    st.session_state.search_query = cat
                    st.rerun()

        # Mood Grid
        st.markdown("<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Discover by Mood</div></div>", unsafe_allow_html=True)
        m_cols = st.columns(6)
        for i, (mk, mi) in enumerate(MOODS.items()):
            with m_cols[i]:
                st.markdown(f"<div class='mood-card'><span class='mood-em'>{mi['emoji']}</span><div class='mood-lb'>{mi['label']}</div></div>", unsafe_allow_html=True)
                if st.button(f"Explore {mi['label']}", key=f"mood_btn_{mk}"):
                    st.session_state.active_mood = mk
                    st.rerun()

        # Local Highlights
        st.markdown("<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>From the Library Archives</div></div>", unsafe_allow_html=True)
        try:
            # We sample from local books for the home screen
            engine = RecommendationEngine()
            book_names = list(pickle.load(open(os.path.join('artifacts', 'serialized_objects', 'book_names.pkl'), 'rb')))
            random_picks = random.sample(book_names, 6)
            h_cols = st.columns(6)
            for i, name in enumerate(random_picks):
                with h_cols[i]:
                    st.markdown(f"<div class='mood-card' style='height:120px; display:flex; align-items:center; justify-content:center; padding:10px;'><div style='font-size:0.7rem; color:var(--tx2);'>{name[:50]}...</div></div>", unsafe_allow_html=True)
                    if st.button("Explore Book", key=f"home_loc_{i}"):
                        goto_details({"title": name, "id": f"local_{name}", "is_local": True})
        except: pass

# ══════════════════════════════════════════════════════════════════
# VIEW: DETAILS
# ══════════════════════════════════════════════════════════════════
elif st.session_state.view == "details":
    b = st.session_state.selected_book
    
    # If it was a local book shell, fetch more info or just use placeholder
    if b.get("is_local") and b.get("id").startswith("local_"):
        # Try to search it on Google Books to get a description/poster
        search_match = search_books_live(b['title'], limit=1)
        if search_match: b.update(search_match[0])
    
    l_col, r_col = st.columns([1.2, 1], gap="large")
    
    with l_col:
        st.markdown(f"## {b['title']}")
        st.markdown(f"**By {b.get('author', 'Unknown Author')}** · {b.get('published', '')}")
        
        inner_l, inner_r = st.columns([1, 2])
        with inner_l:
            if b.get('poster_url'): st.image(b['poster_url'], use_container_width=True)
            else: st.markdown("<div style='height:300px; background:#222; border-radius:12px;'></div>", unsafe_allow_html=True)
            st.markdown(f"<div style='color:var(--tx2); line-height:1.6;'>{b.get('description', 'No summary available.')}</div>", unsafe_allow_html=True)
            if 'genres' in b:
                for g in b['genres'][:3]:
                    st.markdown(f"<span style='background:var(--b2); padding:3px 10px; border-radius:99px; font-size:0.7rem; margin-right:5px;'>{g}</span>", unsafe_allow_html=True)
            
            # ── AI SUMMARY SECTION ──
            st.markdown("<div style='margin-top:2rem;'></div>", unsafe_allow_html=True)
            st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Libris AI: 5 Key Takeaways</div></div>", unsafe_allow_html=True)
            with st.spinner("Analyzing text for insights..."):
                points = get_ai_summary(b['title'], b.get('description', ''))
                for p in points:
                    st.markdown(f"<div style='font-size:0.9rem; color:var(--gold); margin-bottom:0.5rem; border-left:2px solid var(--gold); padding-left:10px;'>{p}</div>", unsafe_allow_html=True)

        # Local Recommendations (if title exists in local dataset)
        try:
            engine = RecommendationEngine()
            rec_names, rec_posters = engine.recommend_book_local(b['title'])
            if rec_names:
                st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>From Library Archives (Similar)</div></div>", unsafe_allow_html=True)
                rc = st.columns(min(len(rec_names), 4))
                for i in range(len(rc)):
                    with rc[i]:
                        if rec_posters[i]: st.image(rec_posters[i], use_container_width=True)
                        st.markdown(f"<div style='font-size:0.7rem; color:var(--tx3);'>{rec_names[i][:40]}...</div>", unsafe_allow_html=True)
        except: pass

    with r_col:
        st.markdown("<h3 style='font-family:var(--fd); margin-bottom:1rem;'>Talk to <span style='color:var(--gold);'>Libris</span></h3>", unsafe_allow_html=True)
        
        chat_container = st.container()
        with chat_container:
            # Display chat
            st.markdown("<div class='chat-msgs'>", unsafe_allow_html=True)
            if not st.session_state.chat_history:
                st.session_state.chat_history.append({"role": "assistant", "content": f"Greetings! I see you're looking at *{b['title']}*. A fascinating choice. Would you like to know more about its themes or perhaps similar works?"})
            
            for msg in st.session_state.chat_history:
                role_class = "b" if msg["role"] == "assistant" else "u"
                role_icon = "🤖" if msg["role"] == "assistant" else "👤"
                st.markdown(f"<div class='cmsg {role_class}'><div class='cav'>{role_icon}</div><div class='cbub {role_class}'>{msg['content']}</div></div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        user_input = st.chat_input("Ask Libris anything about this book...")
        if user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})
            # Context for AI
            book_ctx = f"Title: {b.get('title') or 'Unknown'}, Author: {b.get('author') or 'Unknown'}, Description: {(b.get('description') or 'No description')[:500]}..."
            response = groq_chat(user_input, context=book_ctx, history=st.session_state.chat_history[:-1])
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.rerun()

    # ── FOOTER: RELATED IN SAME FIELD ──
    st.markdown("<div style='margin-top:5rem;'></div>", unsafe_allow_html=True)
    st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>Continue Exploring the Field</div></div>", unsafe_allow_html=True)
    try:
        # Search for similar books in the same genre/field via API
        field_query = b.get('genres', ['Tech'])[0] if b.get('genres') else b['title']
        related_books = search_books_live(field_query, limit=5)
        if related_books:
            rf_cols = st.columns(5)
            for i, rb in enumerate(related_books):
                with rf_cols[i]:
                    if rb['poster_url']: st.image(rb['poster_url'], use_container_width=True)
                    st.markdown(f"<div style='font-size:0.75rem; color:var(--tx2); line-height:1.2; margin-top:0.5rem;'>{rb['title'][:40]}...</div>", unsafe_allow_html=True)
                    if st.button("Explore", key=f"foot_rel_{rb['id']}"):
                        goto_details(rb)
    except: pass

# ══════════════════════════════════════════════════════════════════
# VIEW: PAPER VIEWER
# ══════════════════════════════════════════════════════════════════
elif st.session_state.view == "paper_viewer":
    p = st.session_state.selected_paper
    pdf_url = p['link'].replace('abs', 'pdf') + ".pdf"
    # Google Docs viewer wrapper for better compatibility
    viewer_url = f"https://docs.google.com/viewer?url={pdf_url}&embedded=true"
    
    st.markdown(f"## {p['title']}")
    v_col1, v_col2 = st.columns([3, 1])
    
    with v_col1:
        st.markdown(f"**Viewing original research from arXiv archives**")
        st.markdown(f"<div class='pdf-container'>", unsafe_allow_html=True)
        components.iframe(viewer_url, height=800, scrolling=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
    with v_col2:
        st.markdown(f"<div class='sec-hdr'><div class='sec-bar'></div><div class='sec-txt'>About this Paper</div></div>", unsafe_allow_html=True)
        st.markdown(f"<small>{p['summary']}</small>", unsafe_allow_html=True)
        st.divider()
        st.link_button("📥 Download PDF", pdf_url, use_container_width=True)
        if st.button("← Back to Results", use_container_width=True):
            st.session_state.view = "home"
            st.rerun()

# ══════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════
st.markdown("<div style='text-align:center; padding: 2rem; color:var(--tx3); font-size:0.7rem; border-top:1px solid var(--b1); margin-top:5rem;'>Powered by Libris Intelligence Core & Groq llama-3.1-8b · Data from Google Books, arXiv & Meta-Archives</div>", unsafe_allow_html=True)
