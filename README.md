# Task Management API

A comprehensive FastAPI-based task management system with CRUD operations, featuring PostgreSQL database, comprehensive testing with Gauge, and Docker containerization.

## Features

- **Complete CRUD Operations**: Create, Read, Update, Delete tasks
- **Task Model**: UUID-based tasks with name, description, and status tracking
- **Status Management**: Track tasks through `created`, `in_progress`, and `completed` states
- **Advanced Filtering**: Search tasks by name/description and filter by status
- **Pagination**: Efficient pagination for large task lists
- **Statistics**: Get task counts by status
- **API Documentation**: Auto-generated Swagger/OpenAPI documentation
- **Comprehensive Testing**: Unit tests with pytest and integration tests with Gauge
- **Docker Support**: Full containerization with PostgreSQL
- **Production Ready**: Nginx reverse proxy, health checks, and proper error handling

## Quick Start

### Using Docker (Recommended)

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd task-management-api
   ```

2. **Start the application**
   ```bash
   docker-compose up --build
   ```

3. **Access the API**
   - API: http://localhost:8000
   - Documentation: http://localhost:8000/docs
   - Alternative docs: http://localhost:8000/redoc

### Local Development

1. **Prerequisites**
   - Python 3.9+
   - PostgreSQL 12+
   - Gauge testing framework (optional)

2. **Install dependencies**
   ```bash
   pip install -e ".[test,dev]"
   ```

3. **Set up database**
   ```bash
   # Create PostgreSQL database
   createdb taskdb
   
   # Set environment variable
   export DATABASE_URL="postgresql://postgres:password@localhost:5432/taskdb"
   ```

4. **Run the application**
   ```bash
   python main.py
   # or
   uvicorn app.main:app --reload
   ```

## API Endpoints

### Tasks

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/tasks` | Create a new task |
| GET | `/api/v1/tasks/{task_id}` | Get a specific task |
| GET | `/api/v1/tasks` | Get list of tasks (with pagination and filtering) |
| PUT | `/api/v1/tasks/{task_id}` | Update a task |
| DELETE | `/api/v1/tasks/{task_id}` | Delete a task |
| GET | `/api/v1/tasks/statistics/summary` | Get task statistics |

### Query Parameters for Task List

- `page`: Page number (default: 1)
- `page_size`: Items per page (default: 10, max: 100)
- `status`: Filter by status (`created`, `in_progress`, `completed`)
- `search`: Search in task name and description

### Example Requests

**Create a task:**
```bash
curl -X POST "http://localhost:8000/api/v1/tasks" \
     -H "Content-Type: application/json" \
     -d '{
       "name": "Complete project documentation",
       "description": "Write comprehensive README and API docs",
       "status": "created"
     }'
```

**Get tasks with filtering:**
```bash
curl "http://localhost:8000/api/v1/tasks?status=in_progress&page=1&page_size=10"
```

**Update a task:**
```bash
curl -X PUT "http://localhost:8000/api/v1/tasks/{task_id}" \
     -H "Content-Type: application/json" \
     -d '{
       "status": "completed"
     }'
```

## Task Model

```json
{
  "id": "uuid4",
  "name": "string (required, 1-255 chars)",
  "description": "string (optional)",
  "status": "created|in_progress|completed",
  "created_at": "datetime",
  "updated_at": "datetime"
}
```

## Testing

### Unit Tests with Pytest

Run the test suite:
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_crud.py
```

### Integration Tests with Gauge

1. **Install Gauge**
   ```bash
   # On macOS
   brew install gauge
   
   # On Ubuntu/Debian
   curl -SsL https://downloads.gauge.org/stable | sh
   
   # On Windows
   choco install gauge
   ```

2. **Install Gauge Python plugin**
   ```bash
   gauge install python
   ```

3. **Run Gauge tests**
   ```bash
   # Start the API first
   python main.py &
   
   # Run Gauge tests
   cd gauge_tests
   gauge run specs/
   
   # Generate HTML report
   gauge run --html-report specs/
   ```

### Test Coverage

The test suite includes:
- Unit tests for all CRUD operations
- API endpoint integration tests
- Error handling and validation tests
- Pagination and filtering tests
- Database interaction tests
- Comprehensive Gauge specifications

Current test coverage: >90%

## Docker Deployment

### Production Deployment

1. **Build and run with docker-compose:**
   ```bash
   docker-compose up -d
   ```

2. **Services included:**
   - FastAPI application (port 8000)
   - PostgreSQL database (port 5432)
   - Nginx reverse proxy (port 80)

### Development Environment

```bash
# Use development compose file
docker-compose -f docker-compose.dev.yml up --build

# Access development API at http://localhost:8001
```

### Environment Variables

Create a `.env` file (see `.env.example`):
```bash
DATABASE_URL=postgresql://postgres:password@localhost:5432/taskdb
SQL_ECHO=false
TESTING=false
```

## Database Schema

The application uses SQLAlchemy with PostgreSQL. The main table:

```sql
CREATE TABLE tasks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) NOT NULL,
    description TEXT,
    status VARCHAR(50) NOT NULL DEFAULT 'created',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
```

## Development

### Code Quality

The project includes:
- **Black**: Code formatting
- **isort**: Import sorting
- **flake8**: Linting
- **mypy**: Type checking

Run quality checks:
```bash
# Format code
black app/ tests/

# Sort imports
isort app/ tests/

# Lint code
flake8 app/ tests/

# Type checking
mypy app/
```

### Project Structure

```
task-management-api/
├── app/                    # Application code
│   ├── __init__.py
│   ├── main.py            # FastAPI application
│   ├── models.py          # SQLAlchemy models
│   ├── schemas.py         # Pydantic schemas
│   ├── crud.py            # CRUD operations
│   ├── database.py        # Database configuration
│   └── routers/           # API route handlers
│       ├── __init__.py
│       └── tasks.py
├── tests/                 # Pytest tests
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_crud.py
│   └── test_api.py
├── gauge_tests/           # Gauge integration tests
│   ├── specs/
│   ├── step_impl/
│   └── env/
├── scripts/               # Utility scripts
│   └── init_db.sql
├── Dockerfile            # Production container
├── Dockerfile.dev       # Development container
├── docker-compose.yml   # Production compose
├── docker-compose.dev.yml # Development compose
├── nginx.conf           # Nginx configuration
├── pyproject.toml       # Project configuration
├── main.py              # Application entry point
└── README.md
```

## Health Checks

- **Application**: `GET /health`
- **Database**: Built-in SQLAlchemy connection health
- **Docker**: Health check every 30 seconds

## Security Considerations

- UUID-based task IDs (no enumeration attacks)
- Input validation with Pydantic
- SQL injection protection with SQLAlchemy ORM
- CORS configuration for cross-origin requests
- Environment-based configuration

## Performance Features

- Database indexing on frequently queried fields
- Pagination to handle large datasets
- Connection pooling with SQLAlchemy
- Nginx reverse proxy for load balancing
- Gzip compression for API responses

## Monitoring and Logging

- Structured logging with uvicorn
- Request/response logging
- Database query logging (configurable)
- Health check endpoints for monitoring

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Run code quality checks
6. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Support

For issues and questions:
1. Check the API documentation at `/docs`
2. Review the test cases for usage examples
3. Check the GitHub issues for known problems
4. Create a new issue with detailed information

---

**Note**: This is a production-ready task management API with comprehensive testing, documentation, and deployment configuration. The codebase demonstrates best practices for FastAPI development, testing strategies, and containerized deployment.
