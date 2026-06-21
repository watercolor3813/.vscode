import psycopg2

DB_CONFIG = {
    "dbname": "memory_theater_db",
    "user": "postgres",
    "password": "1234",
    "host": "localhost",
    "port": "5432"
}

def update_db_schema():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        # 1. 刪除舊表（注意順序：從子表刪到父表）
        cur.execute("DROP TABLE IF EXISTS session_rounds CASCADE;")
        cur.execute("DROP TABLE IF EXISTS sessions CASCADE;")
        cur.execute("DROP TABLE IF EXISTS patients CASCADE;")
        cur.execute("DROP TABLE IF EXISTS therapists CASCADE;")
        cur.execute("DROP TABLE IF EXISTS organizations CASCADE;")

        # 2. 建立 ORGANIZATIONS
        cur.execute("""
            CREATE TABLE organizations (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                address TEXT,
                contact_phone TEXT,
                login_account TEXT UNIQUE,
                login_password TEXT
            );
        """)

        # 3. 建立 THERAPISTS
        cur.execute("""
            CREATE TABLE therapists (
                id SERIAL PRIMARY KEY,
                organization_id INTEGER REFERENCES organizations(id),
                name TEXT NOT NULL,
                specialization TEXT,
                login_account TEXT UNIQUE,
                login_password TEXT
            );
        """)

        # 4. 建立 PATIENTS
        cur.execute("""
            CREATE TABLE patients (
                id SERIAL PRIMARY KEY,
                organization_id INTEGER REFERENCES organizations(id),
                name TEXT NOT NULL,
                birth_year INTEGER,
                hometown TEXT,
                occupation TEXT,
                family JSONB,
                preferences JSONB,
                taboo_words JSONB,
                scene_weights JSONB,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # 5. 建立 SESSIONS (量表結構)
        cur.execute("""
            CREATE TABLE sessions (
                id SERIAL PRIMARY KEY,
                patient_id INTEGER REFERENCES patients(id),
                therapist_id INTEGER REFERENCES therapists(id),
                organization_id INTEGER REFERENCES organizations(id),
                date DATE DEFAULT CURRENT_DATE,
                mode TEXT,
                start_scene TEXT,
                score_participation INTEGER,
                score_attention INTEGER,
                score_endurance INTEGER,
                score_emotion INTEGER,
                score_interaction INTEGER,
                total_score INTEGER,
                therapist_note TEXT,
                story_summary TEXT
            );
        """)

        # 6. 建立 ROUNDS
        cur.execute("""
            CREATE TABLE session_rounds (
                id SERIAL PRIMARY KEY,
                session_id INTEGER REFERENCES sessions(id),
                round_number INTEGER,
                response_time FLOAT,
                emotion TEXT,
                generated_scene TEXT,
                therapist_obs TEXT
            );
        """)

        conn.commit()
        print("Done!")
        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ 同步失敗: {e}")

if __name__ == "__main__":
    update_db_schema()