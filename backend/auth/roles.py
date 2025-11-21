from fastapi import HTTPException, Depends
from auth.jwt import verify_token
from typing import Dict

def get_current_user(token: str) -> Dict:
    """Get current user from token"""
    return verify_token(token)

def require_role(required_role: str):
    """Decorator to require specific role"""
    def role_checker(current_user: dict = Depends(get_current_user)):
        if current_user.get("role") != required_role:
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return current_user
    return role_checker

def require_admin(current_user: dict = Depends(get_current_user)):
    """Require admin role"""
    if current_user.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

def require_teacher(current_user: dict = Depends(get_current_user)):
    """Require teacher role"""
    if current_user.get("role") not in ["teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Teacher access required")
    return current_user

def require_student(current_user: dict = Depends(get_current_user)):
    """Require student role"""
    if current_user.get("role") not in ["student", "teacher", "admin"]:
        raise HTTPException(status_code=403, detail="Student access required")
    return current_user