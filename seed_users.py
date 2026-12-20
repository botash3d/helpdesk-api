import random

from faker import Faker

from app.database import SessionLocal
from app.models import Roles, User
from app.security import hash_password

fake = Faker()

def seed_users(count:int=250):
    db =SessionLocal()
    try:
        users=[]
        for _ in range(count):
            user_role=random.choices([Roles.customer,Roles.agent],weights=[95,5],k=1)[0]
            user =User(
                name=fake.name(),
                email=fake.email(),
                hashed_password=hash_password(fake.password()),
                role=user_role
            )
            users.append(user)

        db.add_all(users)
        db.commit()
        print(f"Seeded {count} users.")
    except Exception as e:
        db.rollback()
        print(f"Failed: {e}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    seed_users(250)