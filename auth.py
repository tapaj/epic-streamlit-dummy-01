import os
import msal
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("AAD_CLIENT_ID")
TENANT_ID = os.getenv("AAD_TENANT_ID")
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
REDIRECT_URI = os.getenv("AAD_REDIRECT_URI")
SCOPE = ["User.Read"]

def get_msal_app():
    """
    Creates a public client application using MSAL
    """
    return msal.PublicClientApplication(
        CLIENT_ID,
        authority=AUTHORITY
    )

def get_auth_url():
    """
    Generated the login URL and the PKCE verifier.
    """
    app = get_msal_app()

    flow = app.initiate_auth_code_flow(
        scopes=SCOPE,
        redirect_uri=REDIRECT_URI
    )

    return flow

def get_token_from_code(auth_response, flow_saved_in_session):
    """
    Exchanges the auth code and verifier for a user token.
    """
    app = get_msal_app()

    result = app.acquire_token_by_auth_code_flow(
        auth_code_flow=flow_saved_in_session,
        auth_response=dict(auth_response)
    )

    return result