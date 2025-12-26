# qi-controller

A quotient-based controller using FastAPI for resource management and decision-making.

## Overview

Qi-controller is a Python 3.11+ project that implements a basic quotient-based control system. It tracks resource usage, calculates energy metrics, and makes decisions based on quotient values. The system currently operates in shadow mode, always allowing requests while logging all decisions for analysis.

## Features

- **Quotient-based Control**: Tracks quotient (Q) values that decrease with resource usage
- **Energy Calculation**: Computes energy as the sum of squares of resource usage
- **Shadow Mode**: All decisions return ALLOW while tracking would-be enforcement
- **Session Management**: In-memory session store for managing multiple quotient states
- **JSON Logging**: Structured JSON logs with run_id and session_id for traceability
- **FastAPI Endpoints**: RESTful API for session creation and controller runs
- **Deterministic & Testable**: Clean architecture with comprehensive test coverage

## Architecture

### Data Models (`models.py`)
- `QuotientState`: Tracks session quotient value and last update time
- `Decision`: Represents controller decision with metadata (run_id, session_id, energy, Q value)
- `PolicyMode`: Enum for off/shadow/enforce modes (currently shadow only)

### Controller Logic (`controller.py`)
- `calculate_energy()`: Sum of squares of resource usage
- `calculate_delta_q()`: ΔQ = -energy (resource usage decreases quotient)
- `make_decision()`: Makes control decision and updates state

### Storage (`store.py`)
- `SessionStore`: In-memory store for session quotient states

### Logging (`logger.py`)
- `DecisionLogger`: JSON logging with run_id and session_id

## Installation

### Requirements
- Python 3.11 or higher

### Setup

1. Clone the repository:
```bash
git clone https://github.com/cr8ph8/qi-controller.git
cd qi-controller
```

2. Install dependencies:
```bash
pip install -e .
```

3. For development (includes testing tools):
```bash
pip install -e ".[dev]"
```

## Usage

### Running the Server

Start the FastAPI server:
```bash
uvicorn qi_controller.main:app --reload
```

The server will start on `http://localhost:8000`

### API Documentation

Once the server is running, visit:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### API Endpoints

#### POST /session
Create a new session with initial quotient state.

**Request:**
```json
{
  "session_id": "optional-custom-id"
}
```

**Response:**
```json
{
  "session_id": "generated-or-custom-id",
  "q": 0.0,
  "message": "Session created successfully"
}
```

#### POST /run
Run the controller to make a decision.

**Request:**
```json
{
  "session_id": "your-session-id",
  "resource_usage": [3.0, 4.0, 5.0]
}
```

**Response:**
```json
{
  "decision": "ALLOW",
  "run_id": "unique-run-id",
  "session_id": "your-session-id",
  "q_value": -50.0,
  "energy": 50.0,
  "mode": "shadow",
  "policy_version": "stub-v1"
}
```

#### GET /health
Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "mode": "shadow"
}
```

## Example Workflow

```bash
# 1. Create a session
curl -X POST http://localhost:8000/session \
  -H "Content-Type: application/json" \
  -d '{}'

# Response: {"session_id":"abc-123","q":0.0,"message":"Session created successfully"}

# 2. Run controller with resource usage
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"session_id":"abc-123","resource_usage":[3,4]}'

# Response: {"decision":"ALLOW","run_id":"xyz-789","session_id":"abc-123","q_value":-25.0,"energy":25.0,"mode":"shadow","policy_version":"stub-v1"}

# 3. Run again (quotient decreases further)
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"session_id":"abc-123","resource_usage":[1,1]}'

# Response: {"decision":"ALLOW","run_id":"xyz-790","session_id":"abc-123","q_value":-27.0,"energy":2.0,"mode":"shadow","policy_version":"stub-v1"}
```

## Testing

Run all tests:
```bash
pytest
```

Run tests with coverage:
```bash
pytest --cov=qi_controller --cov-report=html
```

Run specific test file:
```bash
pytest tests/test_controller.py
```

## Project Structure

```
qi-controller/
├── qi_controller/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── models.py        # Data models
│   ├── controller.py    # Controller logic
│   ├── store.py         # In-memory session store
│   └── logger.py        # JSON logging
├── tests/
│   ├── __init__.py
│   ├── test_main.py     # API endpoint tests
│   ├── test_models.py   # Data model tests
│   ├── test_controller.py
│   └── test_store.py
├── pyproject.toml       # Project configuration
├── .gitignore
└── README.md
```

## Implementation Details

### Energy Calculation
Energy is calculated as the sum of squares of resource usage values:
```
energy = Σ(resource_i²)
```

### Quotient Update (ΔQ)
The quotient change is negative energy:
```
ΔQ = -energy
Q_new = Q_old + ΔQ
```

This means resource usage decreases the quotient value.

### Shadow Mode
In shadow mode, the controller:
- Always returns `ALLOW` decisions
- Logs all decisions with full metadata
- Updates quotient values as if enforcing
- Enables safe testing and validation

### Policy Version
Currently a stub field (`stub-v1`) reserved for future policy versioning.

### Mode Flag
Three modes are defined:
- `off`: No tracking (always ALLOW)
- `shadow`: Track and log but always ALLOW (**current**)
- `enforce`: Not yet implemented

## Future Enhancements

- Database persistence (replace in-memory store)
- Enforce mode implementation
- Policy version management
- Quotient replenishment mechanism
- Rate limiting and throttling
- Metrics and monitoring
- Session expiration and cleanup

## License

See LICENSE file for details.
