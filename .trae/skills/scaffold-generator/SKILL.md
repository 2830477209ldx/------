---
name: "scaffold-generator"
description: "Generates project scaffolding, module templates, and boilerplate code for Ikaros system. Invoke when user needs to create new modules, classes, or project structure."
---

# Scaffold Generator

Generates project scaffolding and boilerplate code for the Ikaros Personality System.

## Core Functions

1. **Project Structure Generation**
   - Create complete directory structure
   - Generate `__init__.py` files
   - Setup configuration files

2. **Module Templates**
   - Generate module boilerplate with proper imports
   - Create class skeletons with type hints
   - Add docstring templates

3. **Code Scaffolding**
   - Generate dataclass definitions
   - Create async function templates
   - Build API route skeletons

## When to Invoke

- User wants to create a new module
- User needs to setup project structure
- User asks to generate boilerplate code
- User starts implementing a new feature

## Templates

### Module Template

```python
"""
{module_name} - {description}
"""
from __future__ import annotations

from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import asyncio

from ikaros.utils.logger import get_logger

logger = get_logger(__name__)


@dataclass
class {ClassName}Config:
    pass


class {ClassName}:
    def __init__(self, config: Optional[{ClassName}Config] = None):
        self.config = config or {ClassName}Config()
        self._initialized = False
    
    async def initialize(self) -> None:
        if self._initialized:
            return
        logger.info(f"Initializing {ClassName}")
        self._initialized = True
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError
```

### Dataclass Template

```python
@dataclass
class {ClassName}:
    id: str
    created_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "{ClassName}":
        return cls(**data)
```

### API Route Template

```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/{prefix}", tags=["{tag}"])


class {RequestName}(BaseModel):
    pass


class {ResponseName}(BaseModel):
    pass


@router.post("/", response_model={ResponseName})
async def create_{resource}(request: {RequestName}) -> {ResponseName}:
    pass


@router.get("/{id}", response_model={ResponseName})
async def get_{resource}(id: str) -> {ResponseName}:
    pass
```

## Usage Examples

```
# Generate new module
User: "Create a new module for emotion processing"
-> Creates ikaros/core/emotion/ with proper structure

# Generate class skeleton
User: "Generate a class for EmotionAnalyzer"
-> Creates class with __init__, process, and utility methods

# Generate API routes
User: "Create API routes for personality management"
-> Creates FastAPI router with CRUD endpoints
```

## File Generation Commands

| Command | Description |
|---------|-------------|
| `gen_module <name>` | Create new module directory structure |
| `gen_class <name>` | Create class skeleton |
| `gen_dataclass <name>` | Create dataclass with common methods |
| `gen_api <resource>` | Create API router with CRUD |
| `gen_test <module>` | Create test file for module |
