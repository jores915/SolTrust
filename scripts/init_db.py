import os, time, sys
from sqlalchemy import create_engine, text
url = "postgresql://soltrust:***@db:5432/soltrust"
for _ in range(60):
    try:
        e = create_engine(url)
        with e.connect() as c:
            c.execute(text("CREATE TABLE IF NOT EXISTS merchants (id SERIAL PRIMARY KEY, address TEXT UNIQUE, name TEXT, verified BOOLEAN DEFAULT FALSE, created_at TIMESTAMP DEFAULT NOW());"))
            c.execute(text("CREATE TABLE IF NOT EXISTS attestation (id SERIAL PRIMARY KEY, tx TEXT, merchant_address TEXT, payload JSONB, created_at TIMESTAMP DEFAULT NOW());"))
            c.commit()
            print("Tables ready")
            sys.exit(0)
    except Exception as ex:
        print("waiting db:", ex)
        time.sleep(1)
print("DB init failed"); sys.exit(1)
