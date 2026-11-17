import sys
import os
import asyncio

sys.path.insert(0, os.path.abspath("libs/observability"))
sys.path.insert(0, os.path.abspath("apps/core-api"))

from tests.unit.application.fakes import FakeUserRepository
from src.infrastructure.security.password_hasher import Argon2PasswordHasher
from src.application.auth.register_use_case import RegisterCommand, RegisterUseCase

async def main():
    print("Creating repo and hasher...", flush=True)
    repo = FakeUserRepository()
    hasher = Argon2PasswordHasher()
    use_case = RegisterUseCase(repo, hasher)
    cmd = RegisterCommand(email="test@example.com", password="StrongPassword123!", full_name="Test")
    print("Executing use case...", flush=True)
    res = await use_case.execute(cmd)
    print("SUCCESS:", res.email.value, str(res.user_id.value), flush=True)

if __name__ == "__main__":
    asyncio.run(main())
