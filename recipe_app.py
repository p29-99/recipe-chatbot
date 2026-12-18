import streamlit as st
from dotenv import load_dotenv
from google import genai

load_dotenv()

MODEL = "gemini-3.1-flash-lite"

st.set_page_config(page_title="Recipe Studio", page_icon="🍳", layout="wide")

# ---------- Styling ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@600;700&family=Inter:wght@400;500;600&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp { background: #000000; color: #f2e8e1; }

    .hero { text-align: center; padding: 2.2rem 1rem 1.4rem; }
    .hero h1 {
        font-family: 'Playfair Display', serif;
        font-size: 3.2rem;
        color: #ff8a4c;
        margin-bottom: 0.2rem;
    }
    .hero p { color: #b8a59a; font-size: 1.1rem; }

    .section-header {
        font-family: 'Playfair Display', serif;
        font-size: 1.35rem;
        color: #ff8a4c;
        margin: 1.2rem 0 0.4rem;
        padding-bottom: 0.3rem;
        border-bottom: 1px solid #3a2a22;
    }

    .chip {
        display: inline-block;
        background: #1a1a1a;
        border: 1px solid #5a3420;
        color: #ffb38a;
        padding: 0.3rem 0.85rem;
        border-radius: 999px;
        margin: 0.2rem;
        font-size: 0.9rem;
        font-weight: 500;
    }

    .st-key-recipe_card {
        background: #121212;
        border-radius: 18px;
        padding: 2rem 2.2rem;
        border: 1px solid #2a2a2a;
        border-top: 6px solid #e2672b;
        box-shadow: 0 10px 40px rgba(226, 103, 43, 0.15);
    }
    .recipe-meta { display: flex; gap: 0.6rem; flex-wrap: wrap; margin-bottom: 1rem; }
    .badge {
        background: #2a1810; color: #ffb38a;
        padding: 0.25rem 0.75rem; border-radius: 8px;
        font-size: 0.85rem; font-weight: 600;
    }

    .empty {
        text-align: center; color: #9a8a80;
        padding: 3rem 1rem; border: 2px dashed #3a2a22;
        border-radius: 18px; background: #0d0d0d;
    }

    div.stButton > button {
        background: linear-gradient(90deg, #e2672b, #c4471a);
        color: white; border: none; border-radius: 12px;
        padding: 0.7rem 1rem; font-weight: 600; font-size: 1.05rem;
        width: 100%; margin-top: 1rem;
        transition: transform .1s ease, box-shadow .2s ease;
    }
    div.stButton > button:hover {
        color: white; transform: translateY(-1px);
        box-shadow: 0 6px 18px rgba(226, 103, 43, 0.4);
    }

    section[data-testid="stSidebar"] {
        background: #0a0a0a;
        border-right: 1px solid #222;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def header(text):
    st.markdown(f'<div class="section-header">{text}</div>', unsafe_allow_html=True)


# ---------- LLM ----------
@st.cache_resource
def get_client():
    return genai.Client()


def generate_recipe(ingredients, cuisine, diet):
    prompt = f"""
    Generate one food recipe using true ingredient: {', '.join(ingredients)}
    Recipe should not be more than 100 words
    Cuisine: {cuisine}
    Diet: {diet}
    """
    response = get_client().models.generate_content(model=MODEL, contents=prompt)
    return response.text


# ---------- Sidebar inputs ----------
with st.sidebar:
    header("🧺 Ingredients")
    ingredients_text = st.text_area(
        "Ingredients",
        value="Tomatoes, Lentils, Onion, Jeera, Salt",
        height=110,
        label_visibility="collapsed",
        help="Separate ingredients with commas",
    )

    header("🌍 Cuisine")
    cuisine = st.selectbox(
        "Cuisine",
        ["Any", "Indian", "Italian", "Mexican", "Chinese", "Thai",
         "Japanese", "Mediterranean", "French", "American"],
        index=1,
        label_visibility="collapsed",
    )

    header("🥗 Diet")
    diet = st.selectbox(
        "Diet",
        ["Any", "Vegan", "Vegetarian", "Jain", "Keto", "Gluten-free", "High-protein"],
        index=1,
        label_visibility="collapsed",
    )

    go = st.button("🍳 Generate Recipe")

ingredients = [i.strip() for i in ingredients_text.split(",") if i.strip()]

# ---------- Main ----------
st.markdown(
    """
    <div class="hero">
        <h1>🍲 Recipe Studio</h1>
        <p>Tell us what's in your kitchen — we'll cook up something delicious.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

if ingredients:
    chips = "".join(f'<span class="chip">{i}</span>' for i in ingredients)
    st.markdown(f'<div style="text-align:center;margin-bottom:1.5rem">{chips}</div>',
                unsafe_allow_html=True)

if "history" not in st.session_state:
    st.session_state.history = []

if go:
    if not ingredients:
        st.warning("Please add at least one ingredient.")
    else:
        with st.spinner("Chef is cooking... 👩‍🍳"):
            try:
                recipe = generate_recipe(ingredients, cuisine, diet)
                st.session_state.history.insert(
                    0, {"recipe": recipe, "cuisine": cuisine, "diet": diet}
                )
            except Exception as e:
                st.error(f"Something went wrong: {e}")

_, center, _ = st.columns([1, 3, 1])
with center:
    if st.session_state.history:
        latest = st.session_state.history[0]
        with st.container(key="recipe_card"):
            st.markdown(
                f"""
                <div class="recipe-meta">
                  <span class="badge">🌍 {latest['cuisine']}</span>
                  <span class="badge">🥗 {latest['diet']}</span>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(latest["recipe"])
            st.download_button(
                "⬇️ Download recipe",
                latest["recipe"],
                file_name="recipe.md",
                mime="text/markdown",
            )

        if len(st.session_state.history) > 1:
            st.markdown("### 📚 Previous recipes")
            for item in st.session_state.history[1:]:
                title = item["recipe"].strip().splitlines()[0].strip("*# ")
                with st.expander(f"{title}  ·  {item['cuisine']} / {item['diet']}"):
                    st.markdown(item["recipe"])
    else:
        st.markdown(
            """
            <div class="empty">
              <div style="font-size:3rem">🥘</div>
              <h3>No recipe yet</h3>
              <p>Add your ingredients in the sidebar and hit <b>Generate Recipe</b>.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
