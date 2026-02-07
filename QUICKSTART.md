# ArthaIQ Frontend - Getting Started Guide

## 🚀 Quick Start (5 minutes)

### Prerequisites
- Python 3.10+
- Node.js 18+
- Docker & Docker Compose (optional, but recommended)

### Step 1: Train Models (One-time setup)

```bash
# Install Python dependencies
pip install -r requirements.txt

# Train AI layer (2-3 minutes)
python scripts/train_ai_layer.py

# Train quantum layer (2-3 minutes)
python scripts/train_qbel.py
```

**Output Files Created:**
- ✅ `artha_ai_artifacts.pkl` - AI models
- ✅ `data/processed/qbel_params.npy` - Quantum parameters
- ✅ `data/processed/qbel_meta.json` - Feature metadata

### Step 2: Start the System

#### Option A: Docker Compose (Easiest)
```bash
docker-compose up
```

✅ Frontend: http://localhost:3000
✅ API: http://localhost:8000
✅ Docs: http://localhost:8000/docs

#### Option B: Local Development
```bash
# Terminal 1: Start API
python -m uvicorn api.main:app --reload

# Terminal 2: Start Frontend
cd frontend
npm install
npm run dev
```

### Step 3: Use the Application

1. **Open http://localhost:3000** in your browser
2. **Enter a customer's data** in the form
3. **Click "Get Decision"** to analyze
4. **View the results** with visualizations

## 📋 Features Overview

### Single Customer Analysis
- Enter customer financial data
- Get AI risk assessment
- See behavioral state
- Recommended action
- Cost analysis
- Recovery estimates

### Batch Processing
- Go to `/batch` route
- Upload CSV with multiple customers
- Get portfolio summary
- Download detailed results

## 📁 Project Structure

```
├── api/main.py              # FastAPI backend
├── frontend/                # React/Next.js frontend
│   ├── src/app/             # Pages
│   ├── src/components/      # React components
│   ├── src/services/        # API client
│   └── package.json         # Dependencies
├── docs/
│   ├── API.md              # Full API documentation
│   └── DEPLOYMENT.md       # Production deployment
└── README_NEW.md           # Comprehensive guide
```

## 🔧 Configuration

### Environment Variables

Create `.env` file in project root:

```env
# Backend API
API_HOST=0.0.0.0
API_PORT=8000

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
NODE_ENV=development
```

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| [API.md](docs/API.md) | Complete API specification |
| [DEPLOYMENT.md](docs/DEPLOYMENT.md) | Production deployment guide |
| [frontend/README.md](frontend/README.md) | Frontend development guide |
| README_NEW.md | Overview of entire system |

## 🛠️ Common Tasks

### View API Documentation
```bash
# Interactive Swagger UI
curl http://localhost:8000/docs

# ReDoc documentation
curl http://localhost:8000/redoc
```

### Check API Health
```bash
curl http://localhost:8000/health
```

### Test Single Decision via API
```bash
curl -X POST http://localhost:8000/api/v1/decision \
  -H "Content-Type: application/json" \
  -d '{
    "customer_id": "CUST-001",
    "emi_amount": 5000,
    "outstanding_balance": 50000,
    "current_dpd": 15,
    "missed_emi_6m": 2,
    "on_time_payment_ratio_12m": 0.75
  }'
```

### View Logs
```bash
# All logs
docker-compose logs -f

# Just API
docker-compose logs -f api

# Just Frontend
docker-compose logs -f frontend
```

### Stop Services
```bash
docker-compose down
```

## 🐛 Troubleshooting

### API Won't Start
```bash
# Check if models exist
ls -la data/processed/
ls -la artha_ai_artifacts.pkl

# If missing, train them:
python scripts/train_ai_layer.py
python scripts/train_qbel.py
```

### Frontend Can't Connect to API
```bash
# Check API is running
curl http://localhost:8000/health

# Check backend logs
docker-compose logs api

# Verify API_BASE_URL in .env
```

### Port Already in Use
```bash
# Change port in .env or docker-compose.yml
# Or kill existing process:
lsof -i :8000  # Find process on port 8000
kill -9 <PID>
```

### Container Build Issues
```bash
# Rebuild without cache
docker-compose build --no-cache
docker-compose up
```

## 📖 API Endpoints Quick Reference

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Check API status |
| POST | `/api/v1/decision` | Single customer analysis |
| POST | `/api/v1/batch-decision` | Batch customer processing |
| GET | `/api/v1/config/actions` | Action costs & effectiveness |
| GET | `/api/v1/config/schema` | Input data schema |
| GET | `/docs` | Interactive API docs |

## 🚀 Production Deployment

For production deployment, see [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for:
- AWS EC2 deployment
- Google Cloud Run setup
- Kubernetes deployment
- SSL/TLS configuration
- Security checklist

Quick production start:
```bash
# Build Docker images
docker-compose build

# Set production environment
cp .env.example .env
# Edit .env with production values

# Start services
docker-compose up -d

# Verify
curl https://yourdomain.com/health
```

## 📊 System Architecture

```
User Browser
    ↓
http://localhost:3000  (Next.js Frontend)
    ↓
http://localhost:8000  (FastAPI API)
    ↓
┌─────────────────────────────┐
│ Decision Pipeline:          │
│ • AI Layer (Risk Scoring)   │
│ • Quantum Layer (Behavior)  │
│ • Action Engine (Selection) │
└─────────────────────────────┘
```

## 💡 Key Metrics Explained

### Risk Score (0-1)
- **0.0-0.3**: Low Risk ✅
- **0.3-0.6**: Medium Risk ⚠️
- **0.6-1.0**: High Risk ❌

### Behavioral States
- **WILLING** (💚): Customer likely to pay
- **CONSTRAINED** (💛): Needs right approach
- **AVOIDANT** (❌): Avoids contact/payment

### Recommended Actions
1. **NO_ACTION** (₹0) - No intervention
2. **DIGITAL_REMINDER** (₹1) - SMS/WhatsApp
3. **SOFT_CALL** (₹5) - Automated call
4. **AGENT_CALL** (₹12) - Human agent
5. **FIELD_VISIT** (₹30) - Field visit

### Recovery Metrics
- **Expected Recovery**: Estimated collectible amount
- **Recovery Rate**: Percentage of outstanding balance
- **Recovery Days**: Timeline to collection

## 📱 Mobile Access

The frontend is fully responsive. Access via:
- **Desktop**: http://localhost:3000
- **Mobile**: http://<your-ip>:3000
- **Tablet**: Works great

## ⚙️ Advanced Configuration

### Change API Port
Edit `docker-compose.yml`:
```yaml
api:
  ports:
    - "8001:8000"  # Changed from 8000:8000
```

### Change Frontend Port
Edit `docker-compose.yml`:
```yaml
frontend:
  ports:
    - "3001:3000"  # Changed from 3000:3000
```

### Enable HTTPS Locally
Install self-signed certificate and update nginx.conf

### Connect to External Database
Update API to use SQLAlchemy (optional enhancement)

## 📞 Support

1. **Check logs**: `docker-compose logs -f`
2. **Read docs**: Review [docs/API.md](docs/API.md)
3. **Test health**: `curl http://localhost:8000/health`
4. **Check API docs**: http://localhost:8000/docs

## ✅ Verification Checklist

After starting the system:

- [ ] API responds to health check
- [ ] Frontend loads in browser
- [ ] Can submit customer form
- [ ] Get decision results
- [ ] API docs available at /docs
- [ ] Can download batch results
- [ ] No TypeScript errors in console
- [ ] Logs show no critical errors

## 🎓 Learning Resources

- FastAPI: https://fastapi.tiangolo.com/
- Next.js: https://nextjs.org/docs
- Tailwind CSS: https://tailwindcss.com/docs
- Docker: https://docs.docker.com/
- Qiskit: https://qiskit.org/documentation/

## 📝 Next Steps

1. ✅ Get system running
2. ✅ Try single customer analysis
3. ✅ Try batch processing
4. ⭕ Customize for your data
5. ⭕ Deploy to production
6. ⭕ Set up monitoring
7. ⭕ Configure authentication

**You're all set! Start analyzing customers now!** 🎉

---

Need help? Check out the full documentation files:
- [API.md](docs/API.md) - API reference
- [DEPLOYMENT.md](docs/DEPLOYMENT.md) - Production deployment
- [frontend/README.md](frontend/README.md) - Frontend development
