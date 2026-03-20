---
name: "api-designer"
description: "Designs and generates REST API endpoints, WebSocket handlers, and API documentation for Ikaros system. Invoke when user needs to create API routes, design endpoints, or generate OpenAPI specs."
---

# API Designer

Designs and generates API components for the Ikaros Personality System.

## Core Functions

1. **REST API Generation**
   - Generate FastAPI routers
   - Create CRUD endpoints
   - Design request/response schemas
   - Add validation and error handling

2. **WebSocket Generation**
   - Create WebSocket handlers
   - Design event schemas
   - Implement connection management
   - Add heartbeat and reconnection

3. **API Documentation**
   - Generate OpenAPI specs
   - Create endpoint documentation
   - Design example requests/responses
   - Generate API client code

4. **Middleware Generation**
   - Create authentication middleware
   - Generate rate limiters
   - Add logging middleware
   - Create CORS handlers

## When to Invoke

- User wants to create new API endpoints
- User needs to design API schemas
- User asks for WebSocket implementation
- User needs API documentation

## API Templates

### REST Router Template

```python
from fastapi import APIRouter, HTTPException, Depends, Query, Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

from ikaros.utils.logger import get_logger
from ikaros.api.middleware.auth import get_current_user

logger = get_logger(__name__)
router = APIRouter(prefix="/personality", tags=["Personality"])


class PersonalityUpdateRequest(BaseModel):
    dimension: str = Field(..., description="Personality dimension to update")
    value: float = Field(..., ge=0.0, le=1.0, description="New value")
    
    class Config:
        json_schema_extra = {
            "example": {
                "dimension": "Emotion",
                "value": 0.5
            }
        }


class PersonalityResponse(BaseModel):
    matrix: Dict[str, float]
    tensor_shape: List[int]
    last_updated: datetime
    
    class Config:
        json_schema_extra = {
            "example": {
                "matrix": {"Obedience": 0.8, "Emotion": 0.3},
                "tensor_shape": [8, 4, 10],
                "last_updated": "2024-01-01T00:00:00Z"
            }
        }


@router.get("/", response_model=PersonalityResponse)
async def get_personality(
    user: str = Depends(get_current_user)
) -> PersonalityResponse:
    """
    Get current personality state.
    
    Returns the complete personality matrix and tensor information.
    """
    pass


@router.post("/update", response_model=PersonalityResponse)
async def update_personality(
    request: PersonalityUpdateRequest,
    user: str = Depends(get_current_user)
) -> PersonalityResponse:
    """
    Update a personality dimension.
    
    - **dimension**: One of Obedience, Emotion, Logic, Introversion
    - **value**: New value between 0 and 1
    """
    pass


@router.get("/history", response_model=List[PersonalityResponse])
async def get_personality_history(
    limit: int = Query(10, ge=1, le=100),
    offset: int = Query(0, ge=0),
    user: str = Depends(get_current_user)
) -> List[PersonalityResponse]:
    """Get personality change history."""
    pass


@router.post("/reset", response_model=PersonalityResponse)
async def reset_personality(
    user: str = Depends(get_current_user)
) -> PersonalityResponse:
    """Reset personality to default values."""
    pass
```

### WebSocket Handler Template

```python
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import asyncio

from ikaros.utils.logger import get_logger

logger = get_logger(__name__)


class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"Client {client_id} connected")
    
    def disconnect(self, client_id: str):
        self.active_connections.pop(client_id, None)
        logger.info(f"Client {client_id} disconnected")
    
    async def send_personal(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)
    
    async def broadcast(self, message: dict, exclude: Set[str] = None):
        exclude = exclude or set()
        for client_id, connection in self.active_connections.items():
            if client_id not in exclude:
                await connection.send_json(message)


manager = ConnectionManager()


@router.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            data = await websocket.receive_json()
            
            response = await process_websocket_message(data)
            await manager.send_personal(client_id, response)
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(client_id)


async def process_websocket_message(data: dict) -> dict:
    message_type = data.get("type")
    
    if message_type == "ping":
        return {"type": "pong", "timestamp": datetime.now().isoformat()}
    
    elif message_type == "personality_update":
        return {"type": "personality_updated", "status": "success"}
    
    else:
        return {"type": "error", "message": "Unknown message type"}
```

### Middleware Template

```python
from fastapi import Request, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.middleware.base import BaseHTTPMiddleware
from typing import Callable
import time

from ikaros.utils.logger import get_logger

logger = get_logger(__name__)
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> str:
    token = credentials.credentials
    user = await verify_token(token)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user


class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.rpm = requests_per_minute
        self.requests: Dict[str, List[float]] = {}
    
    async def dispatch(self, request: Request, call_next: Callable):
        client_id = request.client.host
        
        now = time.time()
        requests = self.requests.get(client_id, [])
        requests = [t for t in requests if now - t < 60]
        
        if len(requests) >= self.rpm:
            raise HTTPException(status_code=429, detail="Rate limit exceeded")
        
        requests.append(now)
        self.requests[client_id] = requests
        
        return await call_next(request)


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Callable):
        start_time = time.time()
        
        response = await call_next(request)
        
        duration = time.time() - start_time
        logger.info(
            f"{request.method} {request.url.path} "
            f"- {response.status_code} - {duration:.3f}s"
        )
        
        return response
```

## API Generation Commands

| Command | Description |
|---------|-------------|
| `gen_router <resource>` | Generate CRUD router |
| `gen_endpoint <method> <path>` | Generate single endpoint |
| `gen_websocket <path>` | Generate WebSocket handler |
| `gen_middleware <type>` | Generate middleware |
| `gen_schema <name>` | Generate Pydantic schema |

## Endpoint Design Patterns

| Pattern | Method | Path | Description |
|---------|--------|------|-------------|
| List | GET | /resources | Get all resources |
| Get | GET | /resources/{id} | Get single resource |
| Create | POST | /resources | Create new resource |
| Update | PUT | /resources/{id} | Full update |
| Partial | PATCH | /resources/{id} | Partial update |
| Delete | DELETE | /resources/{id} | Delete resource |

## API Versioning

```
/api/v1/personality/    # Current stable
/api/v2/personality/    # Next version
/api/beta/personality/  # Experimental
```

## Error Response Format

```python
class ErrorResponse(BaseModel):
    error: str
    detail: str
    timestamp: datetime
    request_id: str
```
