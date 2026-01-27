"""Authentication router for signup, signin, and profile management."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import datetime, timedelta
from jose import jwt
import re
import hashlib
from passlib.context import CryptContext

from ..config import get_settings
from ..database import get_session
from ..models import User
from ..auth import get_current_user
from sqlmodel import select


router = APIRouter()
security = HTTPBearer()
settings = get_settings()


# ==================== Request/Response Models ====================

class SignUpRequest(BaseModel):
    """Signup request model."""
    email: str
    password: str
    name: Optional[str] = None

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate email format."""
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', v):
            raise ValueError('Invalid email format')
        return v.lower()

    @field_validator('password')
    @classmethod
    def validate_password(cls, v: str) -> str:
        """Validate password strength."""
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain at least one uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain at least one lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain at least one number')
        return v


class SignInRequest(BaseModel):
    """Signin request model."""
    email: str
    password: str

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str) -> str:
        """Validate email format."""
        if not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', v):
            raise ValueError('Invalid email format')
        return v.lower()


class UpdateProfileRequest(BaseModel):
    """Update profile request model."""
    name: Optional[str] = None
    email: Optional[str] = None
    current_password: Optional[str] = None
    new_password: Optional[str] = None

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: Optional[str]) -> Optional[str]:
        if v and not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', v):
            raise ValueError('Invalid email format')
        return v.lower() if v else v

    @field_validator('new_password')
    @classmethod
    def validate_new_password(cls, v: Optional[str]) -> Optional[str]:
        if v:
            if len(v) < 8:
                raise ValueError('Password must be at least 8 characters')
            if not re.search(r'[A-Z]', v):
                raise ValueError('Password must contain at least one uppercase letter')
        return v


class AuthResponse(BaseModel):
    """Authentication response model."""
    access_token: str
    token_type: str = "bearer"
    user: dict


class UserResponse(BaseModel):
    """User information response model."""
    id: str
    email: str
    name: Optional[str] = None


class ErrorResponse(BaseModel):
    """Error response model."""
    detail: str


# ==================== Helper Functions ====================

import bcrypt

def hash_password(password: str) -> str:
    """Hash password using bcrypt."""
    # Truncate password to 72 bytes to comply with bcrypt limitations
    password_bytes = password.encode('utf-8')
    if len(password_bytes) > 72:
        password_bytes = password_bytes[:72]
    # Generate a salt and hash the password
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    return hashed.decode('utf-8')


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify password against hash."""
    try:
        password_bytes = plain_password.encode('utf-8')
        hashed_bytes = hashed_password.encode('utf-8')
        return bcrypt.checkpw(password_bytes, hashed_bytes)
    except Exception:
        return False


def create_access_token(user_id: str, email: str) -> str:
    """Create JWT access token."""
    expire = datetime.utcnow() + timedelta(days=7)
    payload = {
        "sub": user_id,
        "email": email,
        "exp": expire,
        "iat": datetime.utcnow(),
    }
    token = jwt.encode(payload, settings.better_auth_secret, algorithm="HS256")
    return token


# ==================== Endpoints ====================

@router.post("/auth/signup", response_model=AuthResponse)
async def signup(data: SignUpRequest, session = Depends(get_session)) -> AuthResponse:
    """Create a new user account."""
    result = await session.execute(select(User).where(User.email == data.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")

    user_id = hashlib.sha256(data.email.encode()).hexdigest()[:32]
    new_user = User(id=user_id, email=data.email, password_hash=hash_password(data.password), name=data.name)
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)
    
    return AuthResponse(
        access_token=create_access_token(user_id, data.email),
        user={"id": new_user.id, "email": new_user.email, "name": new_user.name}
    )


@router.post("/auth/signin", response_model=AuthResponse)
async def signin(data: SignInRequest, session = Depends(get_session)) -> AuthResponse:
    """Sign in existing user."""
    result = await session.execute(select(User).where(User.email == data.email))
    user = result.scalar_one_or_none()

    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return AuthResponse(
        access_token=create_access_token(user.id, user.email),
        user={"id": user.id, "email": user.email, "name": user.name}
    )


@router.get("/auth/user", response_model=UserResponse)
async def get_user_profile(user_id: str = Depends(get_current_user), session = Depends(get_session)):
    """Get current user profile."""
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@router.patch("/auth/profile", response_model=UserResponse)
async def update_profile(
    data: UpdateProfileRequest,
    user_id: str = Depends(get_current_user),
    session = Depends(get_session)
):
    """Update user profile information and password."""
    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Update name
    if data.name is not None:
        user.name = data.name

    # Update email (check for duplicates)
    if data.email and data.email != user.email:
        duplicate_check = await session.execute(select(User).where(User.email == data.email))
        if duplicate_check.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Email already in use")
        user.email = data.email

    # Update password
    if data.new_password:
        if not data.current_password or not verify_password(data.current_password, user.password_hash):
            raise HTTPException(status_code=400, detail="Invalid current password")
        user.password_hash = hash_password(data.new_password)

    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user
