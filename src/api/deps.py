from fastapi import Depends, HTTPException

from src.core.security import get_active_key
from src.database import get_db
from src.models import APIKey


def require_roles(*roles: str):
    def authorize(key: APIKey = Depends(get_active_key)) -> str:
        if key.role not in roles:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return key.key

    return authorize


get_current_api_key = require_roles("viewer", "operator", "admin")
require_operator = require_roles("operator", "admin")
require_admin = require_roles("admin")
