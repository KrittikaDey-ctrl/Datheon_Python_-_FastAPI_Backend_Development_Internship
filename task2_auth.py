from datetime import datetime, timedelta, timezone
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from jose import JWTError, jwt
from passlib.context import CryptContext
from pydantic import BaseModel, Field

SECRET_KEY = "change-this-secret-key-before-deployment"
ALGORITHM = "HS256"
TOKEN_EXPIRY_MINUTES = 45

app = FastAPI(title="JWT Auth & RBAC Service", version="1.0.0")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Temporary in-memory user store
users_store = {}


class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3)
    password: str = Field(..., min_length=6)
    role: str = "member"


class TokenResponse(BaseModel):
    access_token: str
    token_type: str


def generate_token(subject: str, role: str) -> str:
    expiry = datetime.now(timezone.utc) + timedelta(minutes=TOKEN_EXPIRY_MINUTES)
    claims = {"sub": subject, "role": role, "exp": expiry}
    return jwt.encode(claims, SECRET_KEY, algorithm=ALGORITHM)


async def get_current_user(token: str = Depends(oauth2_scheme)):
    auth_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired authentication token",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username = payload.get("sub")
        if not username or username not in users_store:
            raise auth_error
        return users_store[username]
    except JWTError:
        raise auth_error


@app.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(data: RegisterRequest):
    if data.username in users_store:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")

    users_store[data.username] = {
        "username": data.username,
        "password_hash": pwd_context.hash(data.password),
        "role": data.role,
    }
    return {"message": f"Account created for {data.username}"}


@app.post("/login", response_model=TokenResponse)
def login_user(form_data: OAuth2PasswordRequestForm = Depends()):
    user = users_store.get(form_data.username)
    if not user or not pwd_context.verify(form_data.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect username or password")

    token = generate_token(subject=user["username"], role=user["role"])
    return {"access_token": token, "token_type": "bearer"}


@app.get("/profile")
def read_profile(current_user: dict = Depends(get_current_user)):
    return {
        "username": current_user["username"],
        "role": current_user["role"],
        "status": "authenticated",
    }


@app.get("/admin/dashboard")
def read_admin_dashboard(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")
    return {"message": f"Welcome to the admin panel, {current_user['username']}"}