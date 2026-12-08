from app.db import get_conn

with get_conn() as conn:
    with conn.cursor() as cur:
        cur.execute("SELECT extname FROM pg_extension WHERE extname = 'vector'")
        print("vector extension:", cur.fetchone())
        cur.execute(
            "SELECT COUNT(*) FROM information_schema.tables WHERE table_name = 'chunks'"
        )
        print("chunks table exists:", cur.fetchone()[0] == 1)