# ArthaIQ - Quantum-Enhanced Portfolio Decision System

ArthaIQ is an integrated system that combines classical machine learning with quantum computing to make optimal portfolio management and collection decisions. It features:

- **Quantum Behavioral Encoding Layer (QBEL)**: Quantum circuits to classify customer behavioral states
- **Classical AI Layer**: Gradient boosting models for risk scoring and payment prediction
- **Decision Engine**: Optimal action selection based on behavioral states and risk metrics
- **Cost-Efficient Optimization**: Compares AI-driven actions against baseline strategies
- **Web Frontend**: Modern React application for interactive decision analysis
- **REST API**: FastAPI backend for integration with other systems

## Architecture

```
┌─────────────────────────────────────────┐
│        React Web Frontend (Next.js)     │
│  • Single customer analysis             │
│  • Batch processing                     │
│  • Real-time visualizations             │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│     FastAPI REST API (Python)           │
│  • /api/v1/decision                     │
│  • /api/v1/batch-decision               │
│  • /api/v1/config/*                     │
└────────────┬────────────────────────────┘
             │
┌────────────▼────────────────────────────┐
│    ArthaIQ Decision Pipeline            │
│  • Classical AI Layer (Gradient Boosting)
│  • Quantum QBEL Layer (Qiskit)          │
│  • Action Engine (Cost Optimization)    │
└─────────────────────────────────────────┘
```

## Quick Start

### 1. Train Models

```bash
python scripts/train_ai_layer.py
python scripts/train_qbel.py
```

This creates:
- `artha_ai_artifacts.pkl`: Trained AI models
- `data/processed/qbel_params.npy`: Quantum circuit parameters
- `data/processed/qbel_meta.json`: Feature metadata

### 2. Start API Server

```bash
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation available at: http://localhost:8000/docs

### 3. Start Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend available at: http://localhost:3000

### 4. Or Use Docker Compose

```bash
docker-compose up
```

All services start automatically:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- Docs: http://localhost:8000/docs

## Project Structure

```
genesis_backend/
├── api/
│   └── main.py                 # FastAPI application
├── frontend/                   # React/Next.js application
│   ├── src/
│   │   ├── app/               # Next.js pages
│   │   ├── components/        # React components
│   │   ├── hooks/             # Custom hooks
│   │   ├── services/          # API client
│   │   └── types/             # TypeScript types
│   ├── package.json
│   └── README.md              # Frontend docs
├── src/                        # Backend Python source
│   ├── ai/                     # AI layer components
│   ├── quantum/                # Quantum circuit components
│   ├── orchestration/          # Decision pipeline
│   ├── preprocessing/          # Data preprocessing
│   ├── inference/              # Inference engines
│   ├── training/               # Training utilities
│   ├── strategy/               # Action engines
│   ├── evaluation/             # Evaluation tools
│   └── utils/                  # Utility functions
├── scripts/                    # Training and test scripts
├── data/                       # Data directory
│   ├── raw/                    # Raw data
│   └── processed/              # Trained models
├── docs/                       # Documentation
│   ├── API.md                  # API documentation
│   └── DEPLOYMENT.md           # Deployment guide
├── tests/                      # Test suite
├── Dockerfile.backend          # Backend container
├── Dockerfile.frontend         # Frontend container
├── docker-compose.yml          # Container orchestration
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Features

### Single Customer Analysis

Analyze individual customers and get:
- **Risk Scoring**: Probability of default (0-1)
- **Behavioral State**: WILLING, CONSTRAINED, or AVOIDANT
- **Recommended Action**: Optimal collection strategy
- **Cost Metrics**: Expected recovery vs. action cost
- **Recovery Projection**: Timeline and amount recovery

### Batch Processing

Process multiple customers at once:
- Upload CSV with customer data
- Get summary statistics
- Download results
- Track action distribution

### API Integration

RESTful API for backend integration:
- Single customer decision
- Batch decisions
- Configuration retrieval
- Health monitoring

## System Components

### AI Layer

Classical machine learning models using Gradient Boosting:

- **Risk Model**: Predicts customer risk score (0-1)
- **Payment Model**: Predicts probability of payment within 30 days
- **Delay Model**: Predicts expected payment delay in days

Trained on historical customer data with features:
- Financial metrics (EMI amount, outstanding balance)
- Payment behavior (DPD, missed EMIs, on-time ratio)
- Engagement metrics (response rate, broken PTPs)

### Quantum Layer (QBEL)

Quantum Bayesian Ensemble Learning using Qiskit:

- Encodes behavioral features into quantum superposition
- Measures basis states to determine behavioral probabilities
- Outputs: WILLING, CONSTRAINED, AVOIDANT state probabilities
- Quantum stress index for risk fusion

### Decision Engine

Optimal action selection:

```
Behavioral State + Risk Score
       ↓
  Action Options:
  • NO_ACTION (₹0)
  • DIGITAL_REMINDER (₹1)
  • SOFT_CALL (₹5)
  • AGENT_CALL (₹12)
  • FIELD_VISIT (₹30)
       ↓
  Cost-Effectiveness Score
       ↓
  Recommended Action
```

### Cost Metrics

Calculates total cost of ownership:

- **Action Cost**: Operational cost of action
- **Expected Recovery**: Estimated collection amount
- **Net Value**: Recovery minus cost
- **ROI**: Return on investment percentage
- **vs Baseline**: Comparison to traditional strategy

## API Endpoints

### Single Decision

```bash
POST /api/v1/decision
Content-Type: application/json

{
  "customer_id": "CUST-001",
  "emi_amount": 5000,
  "outstanding_balance": 50000,
  "current_dpd": 15,
  "missing_emi_6m": 2,
  ...
}
```

Response includes AI predictions, quantum behavioral state, recommended action, and cost metrics.

### Batch Decisions

```bash
POST /api/v1/batch-decision
Content-Type: application/json

[
  { /* CustomerInput */ },
  { /* CustomerInput */ },
  ...
]
```

Returns summary statistics and individual decisions.

### Configuration

```bash
GET /api/v1/config/actions       # Action costs and effectiveness
GET /api/v1/config/schema        # Input data schema
GET /api/v1/health               # System health
```

See [docs/API.md](docs/API.md) for full documentation.

## Development

### Backend Development

```bash
# Install dependencies
pip install -r requirements.txt

# Start API server with hot reload
python -m uvicorn api.main:app --reload

# Run tests
python -m pytest tests/

# Train models
python scripts/train_ai_layer.py
python scripts/train_qbel.py
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run type checking
npm run type-check
```

## Deployment

### Docker Compose (Recommended)

```bash
docker-compose up -d
```

Services available at:
- Frontend: http://localhost:3000
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Cloud Deployment

Detailed instructions for AWS, Google Cloud, and Kubernetes in [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

### Configuration

Environment variables in `.env`:

```env
# Backend
API_HOST=0.0.0.0
API_PORT=8000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NODE_ENV=development
```

## Performance Characteristics

### Latency

- Single prediction: ~100-200ms
- Batch processing (100 customers): ~15-20 seconds
- API request roundtrip: ~50ms

### Scalability

- Handles 1000+ concurrent users with Docker Compose setup
- Scales horizontally with Kubernetes
- Supports load balancing with Nginx

## Testing

### Backend Tests

```bash
python -m pytest tests/
python scripts/test_qbel_simple.py
python scripts/test_examples.py
```

### Frontend Tests

```bash
cd frontend
npm test
npm run type-check
```

## Monitoring

### Health Checks

```bash
curl http://localhost:8000/health
curl http://localhost:3000
```

### Logs

```bash
docker-compose logs -f api
docker-compose logs -f frontend
```

## Known Limitations

- Models must be trained before API starts
- Single QBEL circuit depth (can be extended for higher precision)
- No persistence layer (in-memory only)
- No authentication in base installation

## Future Enhancements

- [ ] Multi-tenant support
- [ ] Advanced analytics dashboard
- [ ] Real-time decision streaming
- [ ] Model versioning and A/B testing
- [ ] Advanced QBEL circuits with variational methods
- [ ] Webhook integrations
- [ ] Database persistence
- [ ] Advanced authentication/authorization

## Documentation

- [API Documentation](docs/API.md) - REST API specification
- [Deployment Guide](docs/DEPLOYMENT.md) - Production deployment
- [Frontend README](frontend/README.md) - React application guide

## License

Internal use only.

## Support & Issues

For issues or questions:
1. Check documentation files
2. Review API logs: `docker-compose logs api`
3. Check frontend console for errors
4. Verify backend connectivity
5. Check GitHub Issues

## Contributors

- Development Team
- Quantum Computing Team
- Data Science Team

## Changelog

### v1.0.0 - 2024-02-06

Initial release with:
- ✅ FastAPI backend with REST API
- ✅ React frontend with batch processing
- ✅ Docker Compose deployment
- ✅ API documentation
- ✅ Deployment guide
- ✅ Cost optimization metrics
- ✅ Quantum behavioral encoding layer
- ✅ AI layer with gradient boosting
- ✅ Decision pipeline orchestration
