---
name: "code-analyzer"
description: "Analyzes code quality, detects issues, suggests optimizations, and checks type hints. Invoke when user needs code review, performance analysis, or quality checks."
---

# Code Analyzer

Analyzes code quality, performance, and correctness for the Ikaros Personality System.

## Core Functions

1. **Static Analysis**
   - Check type hints completeness
   - Detect unused imports and variables
   - Find potential bugs and code smells
   - Validate docstrings

2. **Performance Analysis**
   - Identify performance bottlenecks
   - Detect memory leaks potential
   - Analyze async/await patterns
   - Check for blocking operations

3. **Architecture Validation**
   - Check module dependencies
   - Validate layer separation
   - Detect circular imports
   - Analyze coupling

4. **Security Analysis**
   - Detect potential security issues
   - Check input validation
   - Find hardcoded secrets
   - Validate error handling

## When to Invoke

- User asks for code review
- User wants performance analysis
- User needs to check code quality
- User suspects bugs or issues

## Analysis Commands

| Command | Description |
|---------|-------------|
| `analyze <file>` | Full analysis of a file |
| `check_types <module>` | Type hint validation |
| `check_perf <module>` | Performance analysis |
| `check_deps <module>` | Dependency analysis |
| `check_security <module>` | Security scan |

## Output Format

```
=== Code Analysis Report ===
File: ikaros/core/personality/matrix.py

Issues Found: 3
├── [WARNING] Line 45: Unused import 'datetime'
├── [ERROR] Line 78: Missing type hint for 'value' parameter
└── [INFO] Line 102: Consider using @cached_property

Performance Notes:
├── Line 56: O(n²) loop detected, consider using set operations
└── Line 89: Async function without await, consider sync

Security Notes:
└── No issues found

Suggestions:
1. Add type hints to all public methods
2. Consider using dataclass for config
3. Add input validation in update()
```

## Quality Metrics

| Metric | Target | Check |
|--------|--------|-------|
| Type Coverage | > 90% | mypy strict |
| Docstring Coverage | > 80% | pydocstyle |
| Complexity | < 10 | radon cc |
| Test Coverage | > 80% | pytest-cov |

## Common Patterns to Detect

```python
# Bad: Missing type hints
def process(data):
    return data.transform()

# Good: With type hints
def process(data: Dict[str, Any]) -> Dict[str, Any]:
    return data.transform()

# Bad: Blocking in async
async def fetch():
    time.sleep(1)  # Blocking!

# Good: Async sleep
async def fetch():
    await asyncio.sleep(1)

# Bad: Mutable default argument
def add_item(items: List = []):
    items.append(1)

# Good: None default
def add_item(items: Optional[List] = None):
    items = items or []
    items.append(1)
```

## Integration with CI/CD

```yaml
# .github/workflows/analysis.yml
- name: Code Analysis
  run: |
    mypy ikaros --strict
    ruff check ikaros
    bandit -r ikaros
```
