"""
Authentication Endpoints

Handles user registration, login, token refresh, and profile management.
"""

from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    validate_password_strength,
    generate_uuid,
)
from app.core.config import settings
from app.models.user import User, UserSettings
from app.models.audit import AuditLog
from app.schemas.user import UserCreate, UserResponse, UserUpdate, UserSettingsResponse, UserSettingsUpdate
from app.schemas.auth import LoginRequest, TokenResponse, RefreshTokenRequest
from app.api.deps import get_current_user

router = APIRouter()


def log_audit(
    db: Session,
    action: str,
    user_id: str = None,
    entity_type: str = None,
    entity_id: str = None,
    ip_address: str = None,
    user_agent: str = None,
    details: str = None,
):
    """Create an audit log entry."""
    audit = AuditLog(
        id=generate_uuid(),
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=ip_address,
        user_agent=user_agent,
        details=details,
    )
    db.add(audit)
    db.commit()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Register a new user account.
    
    Creates a user with business information and default settings.
    """
    # Check if email already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )
    
    # Validate password strength
    is_valid, error_msg = validate_password_strength(user_data.password)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # Create user
    user_id = generate_uuid()
    user = User(
        id=user_id,
        email=user_data.email,
        password_hash=hash_password(user_data.password),
        business_name=user_data.business_name,
        business_name_ar=user_data.business_name_ar,
        vat_number=user_data.vat_number,
        address=user_data.address,
        address_ar=user_data.address_ar,
        phone=user_data.phone,
    )
    
    # Create default settings
    user_settings = UserSettings(
        id=generate_uuid(),
        user_id=user_id,
        invoice_prefix="INV",
        next_invoice_number=1,
        default_vat_rate=str(settings.DEFAULT_VAT_RATE),
        default_currency=settings.DEFAULT_CURRENCY,
        default_payment_terms=settings.DEFAULT_PAYMENT_TERMS_DAYS,
    )
    
    db.add(user)
    db.add(user_settings)
    db.commit()
    db.refresh(user)
    
    # Audit log
    log_audit(
        db,
        action="register",
        user_id=user_id,
        entity_type="user",
        entity_id=user_id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    
    return user


@router.post("/login", response_model=TokenResponse)
async def login(
    login_data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """
    Authenticate user and return access/refresh tokens.
    """
    # Find user by email
    user = db.query(User).filter(User.email == login_data.email).first()
    
    if not user or not verify_password(login_data.password, user.password_hash):
        # Log failed attempt
        log_audit(
            db,
            action="login_failed",
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
            details=f"email: {login_data.email}",
        )
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is disabled"
        )
    
    # Generate tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    
    # Audit log
    log_audit(
        db,
        action="login",
        user_id=user.id,
        entity_type="user",
        entity_id=user.id,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    token_data: RefreshTokenRequest,
    db: Session = Depends(get_db),
):
    """
    Refresh access token using a valid refresh token.
    """
    payload = decode_token(token_data.refresh_token)
    
    if payload is None or payload.type != "refresh":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Verify user still exists and is active
    user = db.query(User).filter(User.id == payload.sub).first()
    if not user or not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found or inactive",
        )
    
    # Generate new tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get("/me", response_model=UserResponse)
async def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """
    Get the current authenticated user's profile.
    """
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_current_user_profile(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update the current user's profile.
    """
    # Update fields that are provided
    update_data = user_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(current_user, field, value)
    
    current_user.updated_at = datetime.utcnow().isoformat()
    
    db.commit()
    db.refresh(current_user)
    
    return current_user


@router.get("/me/settings", response_model=UserSettingsResponse)
async def get_current_user_settings(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get the current user's settings.
    """
    settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if not settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Settings not found"
        )
    return settings


@router.put("/me/settings", response_model=UserSettingsResponse)
async def update_current_user_settings(
    settings_data: UserSettingsUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update the current user's settings.
    """
    user_settings = db.query(UserSettings).filter(UserSettings.user_id == current_user.id).first()
    if not user_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Settings not found"
        )
    
    # Update fields that are provided
    update_data = settings_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        setattr(user_settings, field, value)
    
    user_settings.updated_at = datetime.utcnow().isoformat()
    
    db.commit()
    db.refresh(user_settings)
    
    return user_settings
