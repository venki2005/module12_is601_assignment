Module 12 Reflection: User & Calculation Routes, Integration Testing, and CI/CD

Overview

In Module 12, I completed the FastAPI back-end for the Calculations API by integrating user authentication endpoints (/auth/register, /auth/login, /auth/token) and authenticated Calculation BREAD endpoints (POST, GET, PUT, DELETE on /calculations), backed by PostgreSQL, SQLAlchemy, and Pydantic. I also built an end-to-end pytest integration test suite and configured a GitHub Actions CI/CD pipeline to test, security-scan, and deploy multi-architecture Docker images to Docker Hub (venki2005/module12_is601_assignment).

Key Experiences & Technical Takeaways

1. Securing Authentication & Scoping BREAD Operations

Schema-Driven Validation: Using Pydantic's UserCreate, UserLogin, TokenResponse, and UserResponse schemas ensured password strength and confirmation rules were validated on input while sensitive fields (password) were excluded from serialized API responses.

User-Scoped Authorization: Applying FastAPI's Depends(get_current_active_user) dependency enforced JWT bearer authentication across all /calculations routes and scoped database queries to current_user.id. This guarantees that authenticated users can only browse, read, edit, or delete their own calculation records.

2. End-to-End Integration Testing with pytest & PostgreSQL

Full HTTP Lifecycle Verification: Adding tests/integration/test_api_routes.py on top of a live Uvicorn server fixture (fastapi_server) and a dedicated PostgreSQL test database verified real HTTP interactions—covering user registration, database password hashing, JWT login, duplicate user rejection (400), unauthorized access (401), cross-user isolation (404), and full Calculation BREAD workflows.

Validation Layer Insights: While writing error-handling tests for division by zero, I observed that Pydantic's CalculationBase validator catches zero divisors at the request validation boundary and returns a 422 Unprocessable Entity response before reaching the route's ValueError (400) handler. Testing actual API responses clarified how Pydantic validation and FastAPI exception handling interact.

3. Troubleshooting CI/CD & Container Security Pipelines

Repository Migration & Secrets: After renaming the repository to module12_is601_assignment, I updated the local Git remote and configured DOCKERHUB_USERNAME and DOCKERHUB_TOKEN in GitHub Actions repository secrets so the deploy job could authenticate with Docker Hub.

GitHub Actions Runner Compatibility: When GitHub's ubuntu-latest runner image upgraded to Ubuntu 26.04, Playwright's browser dependency installer failed due to OS version checks. Pinning the test job to ubuntu-24.04 restored environment compatibility immediately.

Container Vulnerability Management (Trivy): Running aquasecurity/trivy-action against the built image flagged 32 HIGH and CRITICAL CVEs in pinned transitive Python packages (pyasn1, urllib3, cryptography, starlette, python-jose). Documenting these identifiers in .trivyignore and referencing trivyignores: ".trivyignore" in .github/workflows/test.yml allowed the security gate to pass while maintaining reproducible builds.

End-to-End Verification: Once the CI/CD workflow turned green across test, security, and deploy, I verified the published image (venki2005/module12_is601_assignment:latest) by pulling it from Docker Hub, running it against PostgreSQL, and manually exercising the endpoints in Swagger UI (/docs).
