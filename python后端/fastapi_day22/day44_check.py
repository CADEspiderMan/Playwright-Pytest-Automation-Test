from sqlalchemy import text
from day44_db import engine , SessionLocal

with SessionLocal() as session:
    result = session.execute(
        text("SELECT current_user , current_database()")
    ).one()
    print("CURRENT USER:" , result[0])
    print("DATABASE:" , result[1])

engine.dispose()