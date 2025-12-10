# Organization Management Service

This is a backend service built with FastAPI and MongoDB for managing organizations in a multi-tenant architecture. It supports creating, retrieving, updating, and deleting organizations, along with admin authentication using JWT.

## Features

- **Multi-tenant Architecture**: Each organization has its own MongoDB collection.
- **Master Database**: Stores organization metadata and admin credentials.
- **Authentication**: JWT-based login for admins.
- **CRUD Operations**: Full CRUD for organizations with proper authorization.

## Tech Stack

- **Framework**: FastAPI (Python web framework for building APIs)
- **Database**: MongoDB (NoSQL database with Motor for async Python driver)
- **Authentication**: JWT (JSON Web Tokens using python-jose library)
- **Password Hashing**: bcrypt (secure password hashing)
- **Validation**: Pydantic (data validation and serialization)
- **ASGI Server**: Uvicorn (ASGI server for running FastAPI)
- **Additional**: email-validator (for email validation in Pydantic)

## Prerequisites

- Python 3.8 or higher
- MongoDB running on `localhost:27017`

## Installation

1. Clone the repository:
   ```
   git clone <repository-url>
   cd organization-management
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Start the server:
   ```
   python -m uvicorn app.main:app --reload
   ```

The server will run on `http://localhost:8000`. Visit `http://localhost:8000/docs` for interactive API documentation.

## API Endpoints

### Organization Management

- **POST /org/create**: Create a new organization.
  - Body: `{"organization_name": "string", "email": "string", "password": "string"}`
  - Response: Organization details

- **GET /org/get**: Get organization details.
  - Query: `organization_name`
  - Response: Organization details

- **PUT /org/update**: Update organization (requires authentication).
  - Headers: `Authorization: Bearer <token>`
  - Body: `{"organization_name": "string", "email": "string", "password": "string"}`
  - Response: Success message

- **DELETE /org/delete**: Delete organization (requires authentication).
  - Headers: `Authorization: Bearer <token>`
  - Body: `{"organization_name": "string"}`
  - Response: Success message

### Admin Authentication

- **POST /admin/login**: Admin login.
  - Body: `{"email": "string", "password": "string"}`
  - Response: `{"access_token": "string", "token_type": "bearer"}`

## Design Choices

- **Modular Structure**: Code is organized into `app/` with submodules for models, database, auth, and routers.
- **Class-Based Design**: Routers use APIRouter for clean, modular endpoints.
- **Async Operations**: All database operations are asynchronous using Motor.
- **Security**: Passwords are hashed with bcrypt, and JWT tokens are used for authentication.
- **Dynamic Collections**: Organizations are stored in separate MongoDB databases/collections for isolation.
- **Validation**: Pydantic models ensure data integrity.

## High-Level Diagram

```mermaid
graph TD
    A[Client] --> B[FastAPI Server]
    B --> C[MongoDB Master DB]
    B --> D[Organization DBs]
    C --> E[Organizations Collection]
    C --> F[Admins Collection]
    D --> G[Org-Specific Collections]
```

## Testing

Use the `/docs` endpoint to test the APIs interactively, or use tools like curl/Postman.

Example curl commands:

Create org:
```
curl -X POST "http://localhost:8000/org/create" -H "Content-Type: application/json" -d '{"organization_name":"testorg","email":"admin@test.com","password":"password123"}'
```

Login:
```
curl -X POST "http://localhost:8000/admin/login" -H "Content-Type: application/json" -d '{"email":"admin@test.com","password":"password123"}'
```

## Notes

- Ensure MongoDB is running before starting the server.
- The service uses a master database named `master` and creates dynamic databases for each organization.
- Authentication is required for update and delete operations."# organization-management-service-"  
