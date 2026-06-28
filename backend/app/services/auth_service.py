import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
import passlib
from sqlalchemy.orm import Session

from jose import JWTError

from app.core.security import create_access_token, decode_access_token, hash_password, verify_password
from app.db.session import get_db
from app.models.user import User
from app.repositories import user_repository as UserRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


def register_user(db: Session, user_in: UserCreate) -> User:
    """Register a new user after validating email uniqueness."""
    normalized_email = str(user_in.email).strip().lower()

    existing_user = UserRepository.get_by_email(db, email=normalized_email)
    if existing_user is not None:
        raise ValueError("Email is already registered")

    return UserRepository.create(
        db,
        full_name=user_in.full_name.strip(),
        email=normalized_email,
        hashed_password=hash_password(user_in.password),
        is_active=True,
    )


def login_user(db: Session, *, email: str, password: str) -> TokenResponse:
    """Authenticate credentials and return a JWT bearer token."""
    normalized_email = email.strip().lower()
    user = UserRepository.get_by_email(db, email=normalized_email)

    print("bcrypt:", bcrypt.__version__)
    print("passlib:", passlib.__version__)
    print("Email:", normalized_email)

    if user is not None:
        print("Password:", repr(password))
        print("Password length:", len(password))
        print("Hash:", user.hashed_password)

    if user is None or not verify_password(password, user.hashed_password):
        raise ValueError("Invalid email or password")

    access_token = create_access_token({"sub": str(user.id)})
    return TokenResponse(access_token=access_token)


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve the authenticated user from a JWT bearer token."""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        payload = decode_access_token(token)
        subject = payload.get("sub")
        if subject is None:
            raise credentials_exception
        user_id = int(subject)
    except (JWTError, ValueError, TypeError) as exc:
        raise credentials_exception from exc

    user = UserRepository.get_by_id(db, user_id=user_id)
    if user is None:
        raise credentials_exception

    return user
