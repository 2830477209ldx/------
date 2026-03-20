---
name: "debugger"
description: "Diagnoses issues, debugs errors, traces execution flow, and provides solutions for Ikaros system. Invoke when user encounters errors, needs debugging help, or wants to trace issues."
---

# Debugger

Diagnoses and debugs issues in the Ikaros Personality System.

## Core Functions

1. **Error Diagnosis**
   - Analyze stack traces
   - Identify root causes
   - Suggest fixes
   - Provide code corrections

2. **Execution Tracing**
   - Trace async execution flow
   - Monitor function calls
   - Track state changes
   - Profile performance

3. **State Inspection**
   - Inspect personality matrix state
   - Check knowledge graph integrity
   - Validate node states
   - Monitor evolution progress

4. **Log Analysis**
   - Parse log files
   - Identify patterns
   - Detect anomalies
   - Correlate events

## When to Invoke

- User encounters an error
- User needs to debug code
- User wants to trace execution
- User asks for issue diagnosis

## Common Issues & Solutions

### Issue 1: Personality Matrix Out of Bounds

```python
# Error
ValueError: Personality value 1.5 out of bounds [0.0, 1.0]

# Diagnosis
# Check update logic for missing validation

# Solution
def update(self, dimension: str, value: float):
    limits = self.HARD_LIMITS.get(dimension)
    if limits:
        value = max(limits["min"], min(limits["max"], value))
    self._matrix[dimension] = value
```

### Issue 2: Async Function Blocking

```python
# Error
RuntimeWarning: coroutine 'process' was never awaited

# Diagnosis
# Async function called without await

# Solution
# Wrong
result = engine.process(data)

# Correct
result = await engine.process(data)
```

### Issue 3: Circular Import

```python
# Error
ImportError: cannot import name 'X' from partially initialized module

# Diagnosis
# Circular dependency between modules

# Solution
# Use TYPE_CHECKING for type hints
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ikaros.evolution.phase2 import PersonalityNode

def process(node: "PersonalityNode"):
    pass
```

### Issue 4: Node Communication Timeout

```python
# Error
asyncio.TimeoutError: Node compute_1 did not respond within 30s

# Diagnosis
# Node overloaded or deadlocked

# Solution
async def send_with_retry(message, max_retries=3):
    for attempt in range(max_retries):
        try:
            return await asyncio.wait_for(
                node.process(message),
                timeout=10.0
            )
        except asyncio.TimeoutError:
            if attempt == max_retries - 1:
                raise
            await asyncio.sleep(1)
```

### Issue 5: Memory Leak in Evolution

```python
# Error
MemoryError: Cannot allocate memory

# Diagnosis
# Genetic pool or history growing unbounded

# Solution
class GeneticPool:
    MAX_HISTORY = 1000
    
    def add_pattern(self, pattern):
        self.history.append(pattern)
        if len(self.history) > self.MAX_HISTORY:
            self.history = self.history[-self.MAX_HISTORY:]
```

## Debug Commands

| Command | Description |
|---------|-------------|
| `debug <error>` | Diagnose error and suggest fix |
| `trace <function>` | Trace function execution |
| `inspect <object>` | Inspect object state |
| `profile <module>` | Profile module performance |
| `analyze_logs <file>` | Analyze log file |

## Debugging Tools

### State Inspector

```python
def inspect_personality_matrix(matrix: PersonalityMatrix) -> Dict[str, Any]:
    return {
        "values": matrix.to_dict(),
        "bounds": matrix.HARD_LIMITS,
        "valid": PersonalityConstraints.validate_matrix(matrix._raw),
        "history_length": len(matrix._history),
        "last_update": matrix._last_update,
    }


def inspect_knowledge_graph(graph: KnowledgeGraph) -> Dict[str, Any]:
    return {
        "node_count": len(graph.nodes),
        "edge_count": len(graph.edges),
        "orphan_nodes": graph.find_orphans(),
        "cycles": graph.detect_cycles(),
    }


def inspect_parliament(parliament: InternalParliament) -> Dict[str, Any]:
    return {
        "active_nodes": len([n for n in parliament.nodes.values() if n.state == "active"]),
        "total_nodes": len(parliament.nodes),
        "trust_scores": {k: v.metrics.trust_score for k, v in parliament.nodes.items()},
        "recent_deliberations": len(parliament.deliberation_history[-10:]),
    }
```

### Execution Tracer

```python
import functools
import time
from ikaros.utils.logger import get_logger

logger = get_logger(__name__)


def trace_execution(func):
    @functools.wraps(func)
    async def async_wrapper(*args, **kwargs):
        start = time.time()
        logger.debug(f"ENTER {func.__name__}(args={args}, kwargs={kwargs})")
        
        try:
            result = await func(*args, **kwargs)
            duration = time.time() - start
            logger.debug(f"EXIT {func.__name__} -> {result} ({duration:.3f}s)")
            return result
        except Exception as e:
            duration = time.time() - start
            logger.error(f"ERROR {func.__name__}: {e} ({duration:.3f}s)")
            raise
    
    @functools.wraps(func)
    def sync_wrapper(*args, **kwargs):
        start = time.time()
        logger.debug(f"ENTER {func.__name__}(args={args}, kwargs={kwargs})")
        
        try:
            result = func(*args, **kwargs)
            duration = time.time() - start
            logger.debug(f"EXIT {func.__name__} -> {result} ({duration:.3f}s)")
            return result
        except Exception as e:
            duration = time.time() - start
            logger.error(f"ERROR {func.__name__}: {e} ({duration:.3f}s)")
            raise
    
    import asyncio
    if asyncio.iscoroutinefunction(func):
        return async_wrapper
    return sync_wrapper
```

### Performance Profiler

```python
import cProfile
import pstats
import io
from contextlib import contextmanager


@contextmanager
def profile_block(name: str):
    pr = cProfile.Profile()
    pr.enable()
    
    yield
    
    pr.disable()
    s = io.StringIO()
    ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
    ps.print_stats(20)
    
    logger.info(f"Profile: {name}\n{s.getvalue()}")


# Usage
async def run_evolution_cycle():
    with profile_block("evolution_cycle"):
        await introspection_engine.run_cycle()
        await knowledge_accumulator.accumulate()
```

## Log Analysis

```python
def analyze_error_logs(log_file: str) -> Dict[str, Any]:
    errors = []
    
    with open(log_file) as f:
        for line in f:
            if "ERROR" in line:
                errors.append(parse_log_line(line))
    
    return {
        "total_errors": len(errors),
        "error_types": count_by_type(errors),
        "most_frequent": find_most_frequent(errors),
        "timeline": create_timeline(errors),
    }


def detect_anomalies(logs: List[str]) -> List[Dict]:
    anomalies = []
    
    error_rate = calculate_error_rate(logs)
    if error_rate > 0.1:
        anomalies.append({
            "type": "high_error_rate",
            "value": error_rate,
            "threshold": 0.1,
        })
    
    response_times = extract_response_times(logs)
    p99 = calculate_percentile(response_times, 99)
    if p99 > 1000:
        anomalies.append({
            "type": "slow_responses",
            "p99_ms": p99,
            "threshold_ms": 1000,
        })
    
    return anomalies
```

## Debug Checklist

1. [ ] Check error message and stack trace
2. [ ] Identify the failing component
3. [ ] Check recent changes to the component
4. [ ] Verify input data and state
5. [ ] Check async/await usage
6. [ ] Verify type hints match actual types
7. [ ] Check for resource exhaustion
8. [ ] Review log files for context
9. [ ] Test fix in isolation
10. [ ] Add regression test
