from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from fastapi.openapi.docs import get_swagger_ui_html, get_redoc_html
from fastapi.responses import RedirectResponse
import secrets

app = FastAPI(docs_url=None, redoc_url=None) # Disable default docs

security = HTTPBasic()

USERNAME = "admin"
PASSWORD = "secret123"


def check_credentials(credentials: HTTPBasicCredentials = Depends(security)):
    correct_username = secrets.compare_digest(credentials.username, USERNAME)
    correct_password = secrets.compare_digest(credentials.password, PASSWORD)
    if not (correct_username and correct_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials.username


@app.get("/docs", include_in_schema=False)
def get_documentation(credentials: HTTPBasicCredentials = Depends(check_credentials)):
    """Swagger UI with auth"""
    return get_swagger_ui_html(openapi_url="/openapi.json", title="Secure Docs")


@app.get("/redoc", include_in_schema=False)
def get_redoc(credentials: HTTPBasicCredentials = Depends(check_credentials)):
    """Redoc UI with auth"""
    return get_redoc_html(openapi_url="/openapi.json", title="Secure Redoc")


@app.get("/")
def root():
    return {"message": "Hello Bingo!"}
