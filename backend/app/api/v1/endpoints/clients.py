"""
Client Endpoints

CRUD operations for managing clients/customers.
"""

from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
import math

from app.core.database import get_db
from app.core.security import generate_uuid
from app.models.user import User
from app.models.client import Client
from app.schemas.client import ClientCreate, ClientUpdate, ClientResponse, ClientListResponse
from app.api.deps import get_current_user

router = APIRouter()


@router.post("", response_model=ClientResponse, status_code=status.HTTP_201_CREATED)
async def create_client(
    client_data: ClientCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Create a new client for the current user.
    """
    client = Client(
        id=generate_uuid(),
        user_id=current_user.id,
        name=client_data.name,
        name_ar=client_data.name_ar,
        email=client_data.email,
        phone=client_data.phone,
        vat_number=client_data.vat_number,
        address=client_data.address,
        address_ar=client_data.address_ar,
        city=client_data.city,
        country=client_data.country or "Saudi Arabia",
    )
    
    db.add(client)
    db.commit()
    db.refresh(client)
    
    return client


@router.get("", response_model=ClientListResponse)
async def list_clients(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: Optional[str] = Query(None, max_length=100),
    is_active: Optional[bool] = Query(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List clients for the current user with pagination and search.
    """
    # Base query - always filter by user
    query = db.query(Client).filter(Client.user_id == current_user.id)
    
    # Filter by active status if specified
    if is_active is not None:
        query = query.filter(Client.is_active == (1 if is_active else 0))
    
    # Search by name or email
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Client.name.ilike(search_pattern),
                Client.name_ar.ilike(search_pattern),
                Client.email.ilike(search_pattern),
            )
        )
    
    # Get total count
    total = query.count()
    
    # Calculate pagination
    pages = math.ceil(total / page_size) if total > 0 else 1
    offset = (page - 1) * page_size
    
    # Get paginated results
    clients = query.order_by(Client.name).offset(offset).limit(page_size).all()
    
    return ClientListResponse(
        items=[ClientResponse.model_validate(c) for c in clients],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{client_id}", response_model=ClientResponse)
async def get_client(
    client_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get a specific client by ID.
    """
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id,
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    return client


@router.put("/{client_id}", response_model=ClientResponse)
async def update_client(
    client_id: str,
    client_data: ClientUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update a client's information.
    """
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id,
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Update fields that are provided
    update_data = client_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        if field == "is_active" and value is not None:
            setattr(client, field, 1 if value else 0)
        else:
            setattr(client, field, value)
    
    client.updated_at = datetime.utcnow().isoformat()
    
    db.commit()
    db.refresh(client)
    
    return client


@router.delete("/{client_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_client(
    client_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Soft delete a client (set is_active to 0).
    
    Clients with linked invoices cannot be hard deleted
    to preserve invoice history.
    """
    client = db.query(Client).filter(
        Client.id == client_id,
        Client.user_id == current_user.id,
    ).first()
    
    if not client:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Client not found"
        )
    
    # Soft delete
    client.is_active = 0
    client.updated_at = datetime.utcnow().isoformat()
    
    db.commit()
    
    return None
