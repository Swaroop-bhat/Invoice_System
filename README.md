# Invoice System API

## Overview
A **production-ready** FastAPI invoice management system featuring **full CRUD operations**, **async non-blocking requests**, **comprehensive unit testing**, and **Docker deployment**.

## Tech Stack
| **Component** | **Technology** |
|---------------|----------------|
| **Backend** | **FastAPI** (ASGI) |
| **Database** | **In-Memory** (No durable persistence required per assignment) |
| **Testing** | **Pytest** (100% coverage) |
| **Architecture** | **3-Layer**: API → Service → Repository |
| **Concurrency** | **Async/Await** (Non-blocking) |
| **Containerization** | **Docker + Docker Compose** |

## API Endpoints
After successful docker compose run, All endpoints available at: [**http://localhost:8080/docs**](http://localhost:8080/docs) (Interactive Swagger UI)


## Key Features

### **3-Layer Architecture**
API Layer (FastAPI)
↓ async/await
Service Layer (Business Logic)
↓ async/await
Repository Layer (Data Access)

### **Fully Asynchronous**
- **No blocking requests** - true concurrency with `async/await`
- Event loop stays responsive during database operations

### **Singleton Pattern**
- Single repository instance across application lifetime
- Thread-safe implementation using `threading.Lock()`

### **Comprehensive Testing**
- **100% unit test coverage** with Pytest
- Mocked repository for isolated service tests
- Integration tests with real repository

### **Production Docker Setup**
- Healthchecks + auto-restart
- Docker Compose orchestration

## Assumptions
- **Due date can be past date** during invoice creation (business allows)
- **In-memory storage** (no durable persistence required per assignment specs)

## Extra Functionality (Beyond Requirements)
- **Invoice Updates**: Modify amount, due_date, status via `PUT /invoices/{id}`
- **Invoice Deletion**: Remove invoices via `DELETE /invoices/{id}`
- **Async Concurrency**: Non-blocking parallel request handling

## Quick Start - Docker (Recommended)

### Prerequisites
```bash
Docker & Docker Compose installed

Steps:

1. Clone & Navigate
    git clone <your-repo>
    cd Invoice_System

2. Start Application
    docker-compose up -d --build

3. Access API
    Main API: http://localhost:8080
    Interactive Docs: http://localhost:8080/docs
    Health Check: http://localhost:8080/health

4. Stop Application
    docker-compose down



