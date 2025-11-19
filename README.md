# Product-Flow

A high-performance CSV product import system built with FastAPI, featuring real-time progress tracking, webhook notifications, and scalable architecture.

![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)

## 📋 Overview

This application provides a robust solution for importing large CSV files containing product data. It features:

- **High-performance CSV processing** (handles 500k+ records)
- **Real-time progress tracking** via WebSocket polling
- **Duplicate handling** with SKU-based upsert operations
- **Webhook notifications** for import completion
- **Modern web UI** with drag-and-drop file upload
- **Scalable architecture** with background workers

## Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Web Browser   │    │   FastAPI App   │    │   Celery Worker │
│                 │    │                 │    │                 │
│  HTML/CSS/JS    │◄──►│   REST API      │◄──►│  CSV Processing │
│                 │    │   Webhooks      │    │  Progress Track │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────┐    ┌─────────────────┐
                    │  PostgreSQL     │    │     Redis       │
                    │  Product Data   │    │  Message Broker │
                    └─────────────────┘    └─────────────────┘
```

### Components

- **Web Service**: FastAPI application serving REST API and web UI
- **Worker Service**: Celery background workers for CSV processing
- **Database**: PostgreSQL for persistent product storage
- **Message Broker**: Redis for Celery task queue and results
- **Frontend**: Vanilla HTML/CSS/JavaScript with modern UI

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+ (for local development)

### Local Development Setup

1. **Clone and setup:**
   ```bash
   git clone https://github.com/kabir-fx/Product-Flow.git
   cd Product-Flow
   ```

2. **Start all services:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Web UI: http://localhost:8000
   - API Docs: http://localhost:8000/docs

4. **Test webhook listener (optional):**
   ```bash
   python webhook_listener.py
   ```

### Sample Data

Generate test CSV files:
```bash
# Generate small test file (1k records)
python create_sample_data.py

# Generate large file (500k records) - modify script as needed
python -c "from create_sample_data import generate_csv; generate_csv('large_test.csv', 500000)"
```

## 📊 API Endpoints

### Products

- `GET /products` - List products with search/filter/pagination
- `POST /products` - Create single product
- `PUT /products/{sku}` - Update product by SKU
- `DELETE /products/{sku}` - Delete product by SKU
- `DELETE /products` - Delete all products (bulk)
- `POST /products/upload` - Upload CSV file for processing
- `GET /products/upload/{task_id}` - Check upload progress

### Webhooks

- `GET /webhooks` - List configured webhooks
- `POST /webhooks` - Create webhook endpoint
- `DELETE /webhooks/{id}` - Delete webhook

## 🔧 Configuration

### Environment Variables

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@localhost/products_db

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0
```

### CSV Format

Expected CSV structure:
```csv
sku,name,description
ABC12345,Sample Product,This is a sample product description
DEF67890,Another Product,Another description here
```

## 🚀 Deployment

### Railway (Recommended - Free)

1. **Setup Railway project:**
   ```bash
   railway login
   railway init "product-importer"
   ```

2. **Add services:**
   ```bash
   railway add postgresql
   railway add redis
   ```

3. **Create deployment files:**
   - `app/Dockerfile.web` (FastAPI service)
   - `app/Dockerfile.worker` (Celery service)
   - `railway.json` (deployment config)

4. **Deploy:**
   ```bash
   railway up
   ```

### Alternative: Railway + Supabase

- Use Supabase for PostgreSQL database
- Use Railway for web/worker services
- Use Redis Cloud for message broker

## 🧪 Testing

### CSV Upload Testing

1. **Small file test:**
   - Use `dummy_products_small.csv`
   - Verify progress tracking works
   - Check database for imported records

2. **Large file test:**
   - Use 500k record file
   - Monitor memory usage
   - Verify webhook notifications

3. **Duplicate handling:**
   - Upload same CSV twice
   - Verify SKU-based updates (not duplicates)

### Webhook Testing

```bash
# Start local webhook listener
python webhook_listener.py

# Configure webhook in UI: http://localhost:9000
# Upload CSV and verify webhook receives completion event
```

## 🔍 Key Features

### CSV Processing
- **Chunked processing** (1000 records per batch)
- **Progress tracking** with percentage completion
- **Duplicate prevention** via SKU upsert
- **Error handling** with rollback on failures
- **File cleanup** after processing

### Web UI
- **Drag-and-drop upload** with visual feedback
- **Real-time progress bars** during import
- **Product search/filtering** with pagination
- **Webhook management** interface
- **Responsive design** with dark theme

### Performance
- **Async database operations** with SQLAlchemy
- **Background processing** with Celery
- **Connection pooling** with asyncpg
- **Efficient batch inserts** with ON CONFLICT

## 📁 Project Structure

```
product-importer/
├── app/
│   ├── main.py              # FastAPI application
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   ├── schemas.py           # Pydantic schemas
│   ├── tasks.py             # Celery background tasks
│   ├── routers/
│   │   ├── products.py      # Product CRUD endpoints
│   │   └── webhooks.py      # Webhook management
│   ├── static/
│   │   ├── app.js           # Frontend JavaScript
│   │   └── style.css        # UI styling
│   └── templates/
│       └── index.html       # Main web interface
├── Dockerfile               # Container definition
├── docker-compose.yml       # Local development setup
├── requirements.txt         # Python dependencies
├── webhook_listener.py      # Test webhook receiver
├── create_sample_data.py    # CSV generation utility
└── .gitignore              # Git ignore rules
```

## 🛠️ Development

### Adding New Features

1. **API endpoints**: Add to appropriate router in `app/routers/`
2. **Database models**: Update `app/models.py` and run migrations
3. **Background tasks**: Add to `app/tasks.py`
4. **Frontend**: Modify `app/static/` files

### Code Quality

- **Type hints**: All functions use proper type annotations
- **Async/await**: Database operations are asynchronous
- **Error handling**: Comprehensive exception handling
- **Logging**: Celery tasks include progress logging

## 🤝 Contributing

1. Fork the repository
2. Create feature branch: `git checkout -b feature/amazing-feature`
3. Commit changes: `git commit -m 'Add amazing feature'`
4. Push to branch: `git push origin feature/amazing-feature`
5. Open a Pull Request
