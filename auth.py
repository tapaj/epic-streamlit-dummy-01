import os
import msal
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("AAD_CLIENT_ID")
CLIENT_SECRET = os.getenv("AAD_CLIENT_SECRET")
TENANT_ID = os.getenv("AAD_TENANT_ID")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
REDIRECT_URI = os.getenv("AAD_REDIRECT_URI")
SCOPE = ["User.Read"]

def get_msal_app():
    return msal.ConfidentialClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
        client_credential=CLIENT_SECRET,
    )

# CHANGED: Now accepts a 'state' parameter
def get_auth_url(state_token):
    app = get_msal_app()
    auth_url = app.get_authorization_request_url(
        SCOPE,
        state=state_token, # <--- We inject our unique ID here
        redirect_uri=REDIRECT_URI
    )
    return auth_url

def get_token_from_code(code):
    app = get_msal_app()
    result = app.acquire_token_by_authorization_code(
        code,
        scopes=SCOPE,
        redirect_uri=REDIRECT_URI
    )
    return result