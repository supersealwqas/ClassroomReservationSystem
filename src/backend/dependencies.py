from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models.user import User
from .services.auth_service import decode_access_token
from .exceptions import unauthorized, forbidden

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_access_token(token)
        user_id = payload.get("sub")
        if user_id is None:
            raise unauthorized()
    except ValueError:
        raise unauthorized()

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise unauthorized()
    return user


def require_role(*roles: str):
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise forbidden(f"Role '{current_user.role}' not allowed. Required: {', '.join(roles)}")
        return current_user
    return role_checker
