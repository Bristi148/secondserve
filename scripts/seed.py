
import asyncio
from datetime import date

from sqlalchemy import select

from app.core.security import hash_password
from app.core.database import SessionLocal
from app.modules.auth.models import User
from app.modules.donations.models import Donation
from app.modules.requests.models import FoodRequest


async def main():

    async with SessionLocal() as session:

    
        result = await session.execute(select(User))
        existing_users = result.scalars().first()

        if existing_users:
            print("Users already exist. Seeding stopped.")
            return

        
        users = [
            User(
                full_name="Rahim Uddin",
                email="admin@secondserve.com",
                hashed_password=hash_password("Admin@123"),
                role="admin",
                is_active=True,
                failed_login_attempts=0
            ),
            User(
                full_name="Nusrat Jahan",
                email="manager@secondserve.com",
                hashed_password=hash_password("Admin@123"),
                role="request_manager",
                is_active=True,
                failed_login_attempts=0
            ),
            User(
                full_name="Karim Ahmed",
                email="volunteer@secondserve.com",
                hashed_password=hash_password("Admin@123"),
                role="volunteer",
                is_active=True,
                failed_login_attempts=0
            )
        ]

        session.add_all(users)


        await session.flush()


        donations = [
            Donation(
                food_name="Rice",
                category="Grains",
                quantity=25,
                unit="kg",
                location="Mirpur, Dhaka",
                expiry_date=date(2027, 1, 15),
                status="pending",
                created_by=users[0].id
            ),
            Donation(
                food_name="Khichuri packs",
                category="Cooked Food",
                quantity=40,
                unit="portions",
                location="Dhanmondi, Dhaka",
                expiry_date=date(2026, 12, 20),
                status="pending",
                created_by=users[0].id
            ),
            Donation(
                food_name="Bread",
                category="Bakery",
                quantity=30,
                unit="pieces",
                location="Uttara, Dhaka",
                expiry_date=date(2026, 12, 15),
                status="pending",
                created_by=users[1].id
            ),
            Donation(
                food_name="Potatoes",
                category="Vegetables",
                quantity=15,
                unit="kg",
                location="Mohammadpur, Dhaka",
                expiry_date=date(2027, 1, 10),
                status="pending",
                created_by=users[1].id
            ),
            Donation(
                food_name="Milk",
                category="Dairy",
                quantity=20,
                unit="litres",
                location="Gulshan, Dhaka",
                expiry_date=date(2026, 12, 18),
                status="pending",
                created_by=users[2].id
            ),
            Donation(
                food_name="Fresh vegetables",
                category="Vegetables",
                quantity=12,
                unit="kg",
                location="Banani, Dhaka",
                expiry_date=date(2026, 12, 22),
                status="pending",
                created_by=users[2].id
            ),
            Donation(
                food_name="Biscuits",
                category="Snacks",
                quantity=50,
                unit="packets",
                location="Farmgate, Dhaka",
                expiry_date=date(2027, 2, 10),
                status="pending",
                created_by=users[0].id
            ),
            Donation(
                food_name="Cooked meals",
                category="Cooked Food",
                quantity=35,
                unit="portions",
                location="Badda, Dhaka",
                expiry_date=date(2026, 12, 16),
                status="pending",
                created_by=users[1].id
            ),
            Donation(
                food_name="Lentils",
                category="Grains",
                quantity=10,
                unit="kg",
                location="Jatrabari, Dhaka",
                expiry_date=date(2027, 3, 15),
                status="pending",
                created_by=users[2].id
            )
        ]

        
        requests = [
            FoodRequest(
                location="Mirpur Orphanage, Dhaka",
                required_quantity=30,
                number_of_people=40,
                urgency="high",
                status="pending",
                created_by=users[1].id
            ),
            FoodRequest(
                location="Uttara Shelter, Dhaka",
                required_quantity=20,
                number_of_people=25,
                urgency="medium",
                status="pending",
                created_by=users[1].id
            ),
            FoodRequest(
                location="Dhanmondi Community Centre, Dhaka",
                required_quantity=15,
                number_of_people=20,
                urgency="low",
                status="pending",
                created_by=users[2].id
            ),
            FoodRequest(
                location="Mohammadpur Children's Home, Dhaka",
                required_quantity=25,
                number_of_people=35,
                urgency="high",
                status="pending",
                created_by=users[2].id
            )
        ]

        
        session.add_all(donations)
        session.add_all(requests)

    
        await session.commit()

        print("Database seeding completed successfully!")
        print("3 users, 9 donations and 4 food requests added.")


if __name__ == "__main__":
    asyncio.run(main())
