import streamlit as st
import uuid
from auth import get_auth_url, get_token_from_code

st.set_page_config(page_title="Streamlit App", page_icon="👋")

# --- DEBUG MODE ---
# Set this to False when you go to production
DEBUG = True 

# --- 1. SESSION STORAGE ---
@st.cache_resource
def get_login_cache():
    return {}

# --- 2. AUTH HANDLER ---
def handle_auth():
    # If already logged in, stop.
    if "user" in st.session_state and st.session_state.user:
        return

    # Get params
    params = st.query_params
    code = params.get("code")
    state = params.get("state")

    if code and state:
        login_cache = get_login_cache()
        
        # 1. Retrieve the flow
        saved_flow = login_cache.pop(state, None)
        
        if saved_flow:
            try:
                # 2. Exchange code for token
                result = get_token_from_code(params, saved_flow)
                
                if "error" in result:
                    st.error(f"❌ Login Failed.")
                    st.write(f"**Error Description:** {result.get('error_description')}")
                    if DEBUG:
                        with st.expander("🔍 Debug Details (Show this to dev)"):
                            st.json(result)
                else:
                    # SUCCESS
                    st.session_state.user = result.get("id_token_claims")
                    st.query_params.clear()
                    st.rerun()
            except Exception as e:
                st.error(f"❌ An internal error occurred: {e}")
                if DEBUG:
                    st.write("Exception details:", e)
        else:
            st.warning("⚠️ Session expired. Please try clicking login again.")
            if DEBUG:
                st.write(f"Received State: {state}")
                st.write(f"Current Cache Keys: {list(login_cache.keys())}")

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
        
        # Generate new flow
        flow = get_auth_url()
        msal_state = flow["state"]
        
        # Save to cache
        get_login_cache()[msal_state] = flow
        
        # Link
        auth_url = flow["auth_uri"]
        st.markdown(
            f'<a href="{auth_url}" target="_self" style="text-decoration:none;">'
            f'<button style="background-color:#0078D4;color:white;border:none;padding:10px;border-radius:5px;cursor:pointer;width:100%;">'
            f'🚀 Login with Azure AD</button></a>',
            unsafe_allow_html=True
        )

# --- PAGES ---
def home_page():
    st.title("🏠 Home Page")
    st.write("Public Access.")

def details_page():
    st.title("📊 Details Page")
    if "user" not in st.session_state or not st.session_state.user:
        st.error("⛔ ACCESS DENIED")
        st.stop()
    st.write(f"Welcome **{st.session_state.user.get('name')}**")

pg = st.navigation({
    "Menu": [
        st.Page(home_page, title="Home"),
        st.Page(details_page, title="Details"),
    ]
})
pg.run()