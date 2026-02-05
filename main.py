import streamlit as st
import uuid
from auth import get_auth_url, get_token_from_code

st.set_page_config(page_title="Streamlit Web App")

# --- 1. GLOBAL STATE CACHE (The Fix) ---
# This dictionary survives page reloads.
# We use it to remember valid login attempts.
@st.cache_resource
def get_state_cache():
    return {}

# --- 2. AUTH HANDLER ---
def handle_auth():
    if "user" in st.session_state and st.session_state.user:
        return

    # Capture return params
    query_params = st.query_params
    code = query_params.get("code")
    returned_state = query_params.get("state")

    if code and returned_state:
        # Access the global cache
        state_cache = get_state_cache()
        
        # VALIDATION: Check if this state exists in our cache
        if returned_state in state_cache:
            # It's valid! Remove it to prevent replay attacks
            del state_cache[returned_state]
            
            try:
                # Exchange code for token
                result = get_token_from_code(code)
                
                if "error" in result:
                    st.error(f"Login Failed: {result.get('error_description')}")
                else:
                    st.session_state.user = result.get("id_token_claims")
                    st.query_params.clear()
                    st.rerun()
            except Exception as e:
                st.error(f"Internal Error: {e}")
        else:
            # If the state isn't in our cache, it's either an attack or a lost session
            st.error("❌ Process Error: No login flow initiated (Session mismatch).")
            st.warning("Please try clicking 'Login' again.")

handle_auth()

# --- SIDEBAR ---
with st.sidebar:
    if "user" in st.session_state and st.session_state.user:
        st.success(f"👤 {st.session_state.user.get('name')}")
        if st.button("Logout"):
            st.session_state.user = None
            st.rerun()
    else:
        st.write("🔴 Not Authenticated")
        
        # 1. Generate a random unique ID
        new_state = str(uuid.uuid4())
        
        # 2. Save it to GLOBAL cache (not session state)
        get_state_cache()[new_state] = True
        
        # 3. Generate URL with this state
        auth_url = get_auth_url(new_state)
        
        st.markdown(
            f'<a href="{auth_url}" target="_self">'
            f'<button style="padding:10px; width:100%;">🚀 Login with Azure AD</button></a>',
            unsafe_allow_html=True
        )

# --- PAGES ---
def home():
    st.title("🏠 Public Home")

def protected():
    st.title("🔒 Protected Data")
    if not st.session_state.get("user"):
        st.error("Access Denied")
        st.stop()
    st.success("Authorized!")
    st.json(st.session_state.user)

pg = st.navigation([st.Page(home, title="Home"), st.Page(protected, title="Secret")])
pg.run()