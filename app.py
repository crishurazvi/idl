import streamlit as st
import instaloader
import requests
import re

# Setări pentru pagina Streamlit (design modern)
st.set_page_config(
    page_title="IG Fast Downloader",
    page_icon="📸",
    layout="centered"
)

# CSS personalizat pentru un aspect mai curat și modern
st.markdown("""
    <style>
    /* Ascunde meniul implicit Streamlit pentru un aspect de app nativă */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    
    /* Stilizare butoane */
    .stButton>button {
        width: 100%;
        border-radius: 8px;
        font-weight: bold;
        background-color: #E1306C; /* Culoare specifică Instagram */
        color: white;
        border: none;
        transition: all 0.3s ease;
    }
    .stButton>button:hover {
        background-color: #C13584;
        color: white;
        transform: scale(1.02);
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_instaloader():
    # Inițializăm instaloader o singură dată pentru o încărcare ultra-rapidă
    L = instaloader.Instaloader(quiet=True)
    return L

def extract_shortcode(url):
    """Extrage codul unic (shortcode) din link-ul de Instagram."""
    try:
        # Caută pattern-ul /p/SHORTCODE/ sau /reel/SHORTCODE/
        match = re.search(r'/(?:p|reel)/([^/?#&]+)', url)
        if match:
            return match.group(1)
        return None
    except Exception:
        return None

def fetch_image(shortcode):
    """Extrage imaginea folosind shortcode-ul."""
    L = get_instaloader()
    try:
        post = instaloader.Post.from_shortcode(L.context, shortcode)
        img_url = post.url
        
        # Descărcare super-rapidă a imaginii în memorie
        response = requests.get(img_url, timeout=10)
        if response.status_code == 200:
            return response.content, None
        else:
            return None, "Nu am putut descărca imaginea de pe server."
    except Exception as e:
        return None, f"A apărut o eroare sau contul este privat. Detalii: {e}"

# --- Interfața Utilizatorului ---

st.title("📸 IG Fast Downloader")
st.write("Lipește link-ul postării de pe Instagram mai jos pentru a descărca imaginea instantaneu.")

# Input pentru URL
ig_url = st.text_input("Link Instagram:", placeholder="https://www.instagram.com/p/DV8qasfDWXx/...")

if st.button("🚀 Procesează și Descarcă"):
    if ig_url:
        shortcode = extract_shortcode(ig_url)
        
        if shortcode:
            with st.spinner("Se extrage imaginea..."):
                img_bytes, error = fetch_image(shortcode)
                
                if img_bytes:
                    st.success("Imaginea a fost extrasă cu succes!")
                    
                    # Afișăm imaginea
                    st.image(img_bytes, use_column_width=True, caption="Imaginea extrasă")
                    
                    # Butonul real de Download care salvează pe device
                    st.download_button(
                        label="⬇️ Salvează Imaginea (JPG)",
                        data=img_bytes,
                        file_name=f"ig_{shortcode}.jpg",
                        mime="image/jpeg"
                    )
                else:
                    st.error(error)
        else:
            st.error("Link invalid. Te rog asigură-te că este un link valid de la o postare Instagram.")
    else:
        st.warning("Te rog să introduci un link mai întâi!")
      
