# INVEST IQ — SECURITY ACCEPTANCE REPORT

**System:** Application Security, Authentication & Role-Based Access Control (RBAC)  
**Security Standard:** OWASP Top 10 Compliant Architecture  
**Cryptographic Hashing:** Argon2id (`argon2-cffi`)  
**Token Standard:** JSON Web Tokens (JWT, RFC 7519) with HMAC-SHA256  

---

## 1. Security Architecture & Threat Model

INVEST IQ is engineered with a defense-in-depth posture:

```
                            Untrusted Network
                                   │
                                   ▼
                   [Reverse Proxy / Next.js Gateway]
                   - CORS validation
                   - Secure cookie flags (HttpOnly, SameSite=Lax)
                   - Request rate limiting
                                   │
                                   ▼
                   [FastAPI Core API Security Layer]
                   - OAuth2 Bearer Token Authentication
                   - Argon2id Password Verification
                   - Role-Based Access Control (RBAC)
                   - Resource Ownership Isolation
                                   │
                                   ▼
                   [Internal Docker Network (investiq-net)]
                   - Postgres (port 5432) isolated
                   - Redis (port 6379) isolated
                   - AI Service (port 8001) internal proxy only
```

---

## 2. Authentication & Credential Management

1. **Argon2id Password Hashing:**
   - Algorithm: Argon2id (hybrid data-dependent and data-independent memory-hard function).
   - Parameters: Memory cost = 64 MiB ($m=65536$), Time cost = 3 iterations ($t=3$), Parallelism = 4 threads ($p=4$).
   - Salt: 16 cryptographically secure random bytes generated per hash.
   - Timing Attacks: Constant-time comparison prevents timing discrepancies.
2. **JWT Token Lifecycle:**
   - Access Tokens: Short-lived (15 minutes expiration). Signed with HMAC-SHA256 using server-side secret key.
   - Refresh Tokens: Stored securely in database with rolling renewal; revocable upon logout.
   - Identity Payload: `{"sub": "<uuid>", "role": "admin", "exp": <timestamp>}`.

---

## 3. Role-Based Access Control (RBAC)

INVEST IQ enforces strict role separation across all HTTP routes:

| Role | Permitted Actions | Restricted Actions |
|---|---|---|
| **USER** | View market quotes, browse news, analyze portfolio, paper trade, generate AI predictions. | Cannot trigger model retraining, cannot promote/rollback models, cannot inspect worker queue. |
| **ADMIN** | All user permissions + enqueue training jobs, view MLOps worker heartbeats, promote champion models, rollback models. | Cannot access raw user passwords (Argon2 irreversible). |
| **SUPER_ADMIN**| Complete system administration, tenant configuration, and administrative audits. | |

### 3.1 Resource-Level Ownership Guards
All portfolio and watchlist operations enforce strict user scoping:
```python
@router.get("/{portfolio_id}")
async def get_portfolio(
    portfolio_id: str,
    current_user: Annotated[CurrentUser, Depends(get_current_user)]
):
    # Enforces that portfolio_id belongs exclusively to current_user.user_id.
    # Cross-tenant data access attempts return HTTP 404 Not Found.
```

---

## 4. Input Sanitization & Injection Prevention

- **SQL Injection Prevention:** 100% of database queries utilize SQLAlchemy 2.0 async ORM with parameterized query compilation. Zero raw SQL string concatenation exists in production paths.
- **XSS & HTML Sanitization:** News ingestion and text processing strip HTML tags using regular expression clean filters (`_HTML_TAG_RE`) and escape output entities.
- **Client Rate-Limiting Integrity:** Rate-limiting middleware derives client identity strictly from authenticated JWT tokens or verified IP sockets; client-controlled bypass headers (e.g. `X-Bypass-Rate-Limit`) are forbidden from production code paths.

