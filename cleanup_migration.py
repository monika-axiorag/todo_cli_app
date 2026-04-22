from sqlalchemy import text
from app.db.session import engine

# Clear alembic_version
with engine.connect() as conn:
    conn.execute(text('DELETE FROM alembic_version'))
    conn.commit()
    print('Alembic version cleared')

# Drop old tables
with engine.connect() as conn:
    conn.execute(text('DROP TABLE IF EXISTS todo.user_tasks CASCADE'))
    conn.execute(text('DROP TABLE IF EXISTS todo.tasks CASCADE'))
    conn.execute(text('DROP TABLE IF EXISTS todo.users CASCADE'))
    conn.commit()
    print('Tables dropped')
