# Calculations API — Module 12 (IS601)

A FastAPI back-end application implementing user authentication (registration and JWT login) and Calculation BREAD endpoints (`Browse`, `Read`, `Edit`, `Add`, `Delete`) backed by PostgreSQL, SQLAlchemy, and Pydantic, with automated integration testing and CI/CD deployment to Docker Hub.

- **GitHub Repository:** https://github.com/venki2005/module12_is601_assignment
- **Docker Hub Repository:** https://hub.docker.com/r/venki2005/module12_is601_assignment

---

## API Endpoints

### Health & Authentication

| Method | Endpoint         | Description                                                                                |
| :----- | :--------------- | :----------------------------------------------------------------------------------------- |
| `GET`  | `/health`        | Service health check                                                                       |
| `POST` | `/auth/register` | Register a new user (`UserCreate` -> `UserResponse`)                                       |
| `POST` | `/auth/login`    | Authenticate user with JSON payload and return JWT tokens (`UserLogin` -> `TokenResponse`) |
| `POST` | `/auth/token`    | OAuth2 password form login for Swagger UI authorization                                    |

### Calculations (BREAD — Authenticated)

| Method   | Endpoint                  | Description                                                                                             |
| :------- | :------------------------ | :------------------------------------------------------------------------------------------------------ |
| `POST`   | `/calculations`           | **Add:** Create and compute a new calculation (`addition`, `subtraction`, `multiplication`, `division`) |
| `GET`    | `/calculations`           | **Browse:** List all calculations belonging to the authenticated user                                   |
| `GET`    | `/calculations/{calc_id}` | **Read:** Retrieve a specific calculation by UUID                                                       |
| `PUT`    | `/calculations/{calc_id}` | **Edit:** Update calculation inputs and recalculate the result                                          |
| `DELETE` | `/calculations/{calc_id}` | **Delete:** Remove a calculation by UUID                                                                |

---

## Local Setup & Running the Application

### Option 1: Run with Docker Compose (Recommended)

1. Clone the repository:
   ```bash
   git clone [https://github.com/venki2005/module12_is601_assignment.git](https://github.com/venki2005/module12_is601_assignment.git)
   cd module12_is601_assignment
   ```
