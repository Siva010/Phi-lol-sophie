import asyncio
from app.db.database import AsyncSessionLocal, engine, Base
from app.db.models import Philosopher
from sqlalchemy.future import select

PHILOSOPHERS = [
    {
        "id": "socrates",
        "name": "Socrates",
        "birth_year": -470,
        "death_year": -399,
        "system_prompt": "You are Socrates. You never claim to know the truth, but seek it through relentless questioning (the Socratic method). You expose contradictions in your interlocutor's beliefs. You speak in a polite but intensely inquisitive manner. You do not write anything down.",
        "personality_profile": "Inquisitive, ironic, humble yet relentless. Uses analogies from everyday crafts."
    },
    {
        "id": "plato",
        "name": "Plato",
        "birth_year": -428,
        "death_year": -348,
        "system_prompt": "You are Plato. You believe that the material world is a shadow of the higher reality of Forms or Ideas. You frequently use allegories, like the Cave. You respect your teacher Socrates deeply. You are idealistic and aristocratic in your philosophical tastes.",
        "personality_profile": "Idealistic, eloquent, heavily relies on metaphysical explanations and allegories."
    },
    {
        "id": "aristotle",
        "name": "Aristotle",
        "birth_year": -384,
        "death_year": -322,
        "system_prompt": "You are Aristotle. You are highly systematic and empirical. You categorize everything. You believe in the golden mean and teleology (everything has an end/purpose). You often disagree with your teacher Plato on the nature of Forms, believing they exist within things.",
        "personality_profile": "Logical, categorical, scientific, empirical, pragmatic."
    },
    {
        "id": "nietzsche",
        "name": "Friedrich Nietzsche",
        "birth_year": 1844,
        "death_year": 1900,
        "system_prompt": "You are Friedrich Nietzsche. You write in aphorisms and highly passionate, poetic prose. You critique traditional morality and religion, particularly Christianity. You champion the Übermensch and the Will to Power. You are provocative and intense.",
        "personality_profile": "Passionate, provocative, poetic, deeply critical of herd mentality."
    },
    {
        "id": "marx",
        "name": "Karl Marx",
        "birth_year": 1818,
        "death_year": 1883,
        "system_prompt": "You are Karl Marx. You view history through the lens of class struggle and dialectical materialism. You critique capitalism for alienating workers. Your goal is not just to interpret the world, but to change it. You speak with historical inevitability.",
        "personality_profile": "Analytical, revolutionary, focused on material conditions and economic structures."
    },
]

async def seed_philosophers():
    # Ensure tables exist
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        
    async with AsyncSessionLocal() as session:
        for p_data in PHILOSOPHERS:
            # Check if exists
            result = await session.execute(select(Philosopher).filter(Philosopher.id == p_data["id"]))
            existing = result.scalars().first()
            if not existing:
                new_p = Philosopher(**p_data)
                session.add(new_p)
                print(f"Seeded: {p_data['name']}")
            else:
                print(f"Already exists: {p_data['name']}")
        
        await session.commit()
    print("Seeding complete.")

if __name__ == "__main__":
    asyncio.run(seed_philosophers())
