
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import (
    RegisterRequest,
    LoginRequest,
    TokenResponse
)

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.core.errors import ConflictError, UnauthorizedError


class AuthService:

    def __init__(self, session: AsyncSession):
        self.repository = UserRepository(session)

    
    async def register(self, data: RegisterRequest):

        
        existing_user = await self.repository.get_by_email(data.email)

        if existing_user:
            raise ConflictError("Email already registered")

        
        user = User(
            full_name=data.full_name,
            email=data.email,
            hashed_password=hash_password(data.password),
            role=data.role,
            is_active=True
        )

    
        return await self.repository.create(user)


    async def login(self, data: LoginRequest):

        
        user = await self.repository.get_by_email(data.email)

        if not user:
            raise UnauthorizedError("Invalid email or password")


        if not user.is_active:
            raise UnauthorizedError("Account is locked. Contact an admin.")

        if not verify_password(data.password, user.hashed_password):

            
            user.failed_login_attempts += 1

            
            if user.failed_login_attempts >= 3:
                user.is_active = False

        
            await self.repository.save(user)

            raise UnauthorizedError("Invalid email or password")

    
        user.failed_login_attempts = 0

        await self.repository.save(user)


        return TokenResponse(
            access_token=create_access_token(user.id, user.role),
            token_type="bearer"
        )
