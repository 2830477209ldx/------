# Ikaros Personality System

A self-evolving AI personality system with knowledge graph and emotion vector fusion.

## Features

- **Personality Replication**: Knowledge Graph + Emotion Vector fusion
- **Self-Evolution**: Code-level algorithmic self-evolution
- **Three Evolution Phases**: Homeostatic → Heterogeneous → Transcendent
- **GitHub Autonomous Learning**: With security defense against code poisoning

## Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/your-org/ikaros-personality-system.git
cd ikaros-personality-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -e ".[dev]"
```

### Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=ikaros --cov-report=html
```

### Basic Usage

```python
from ikaros.core.personality import PersonalityMatrix, PersonalityTensor
from ikaros.core.knowledge import EmotionVector

# Create personality matrix
matrix = PersonalityMatrix()
print(matrix.get_all_values())
# {'Obedience': 0.8, 'Emotion': 0.3, 'Logic': 0.7, 'Introversion': 0.5}

# Update personality
matrix.update("Emotion", 0.5)

# Create emotion vector
emotion = EmotionVector()
print(emotion.get_primary_emotion())
# ('joy', 0.5)

# Fuse emotions
other = EmotionVector(initial_values={"joy": 0.8})
fused = emotion.fuse(other, weight=0.5)
```

## Project Structure

```
ikaros/
├── core/                    # Core modules
│   ├── personality/         # Personality system
│   ├── knowledge/           # Knowledge graph & emotion
│   └── memory/              # Memory system
├── evolution/               # Evolution modules
│   ├── phase1/              # Homeostatic phase
│   ├── phase2/              # Heterogeneous phase
│   └── phase3/              # Transcendent phase
├── api/                     # REST & WebSocket API
└── utils/                   # Utilities
```

## Development Roadmap

| Sprint | Weeks | Goal |
|--------|-------|------|
| 1-2 | 1-4 | Basic architecture, core data structures |
| 3-4 | 5-8 | Phase I: Homeostatic implementation |
| 5-7 | 9-14 | Phase II: Heterogeneous implementation |
| 8-10 | 15-20 | Phase III: Transcendent implementation |
| 11-12 | 21-24 | Integration, optimization, documentation |

## License

MIT License
