import psycopg2

# 根據你們 docker-compose.yml 裡死寫的本地端連線資訊
DB_CONFIG = {
    "host": "localhost",        # 連線到你自己本機
    "port": 5432,               # PostgreSQL 預設埠號
    "user": "user",             # 專案憲法設定的帳號
    "password": "1234",     # 專案憲法設定的密碼
    "database": "m6_db"         # 專案資料庫名稱
}

def init_db():
    commands = [
        """
        CREATE TABLE IF NOT EXISTS ORGANIZATIONS (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT,
            contact_phone TEXT,
            login_account TEXT,
            login_password TEXT
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS THERAPISTS (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER REFERENCES ORGANIZATIONS(id),
            name TEXT NOT NULL,
            specialization TEXT,
            login_account TEXT,
            login_password TEXT
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS PATIENTS (
            id SERIAL PRIMARY KEY,
            organization_id INTEGER REFERENCES ORGANIZATIONS(id),
            name TEXT NOT NULL,
            birth_year INTEGER NOT NULL,
            hometown TEXT,
            occupation TEXT NOT NULL,
            family TEXT, -- JSON 字串
            preferences TEXT, -- JSON 個人偏好
            taboo_words TEXT, -- JSON Array 禁忌話題
            scene_weights TEXT, -- JSON 場景偏好權重
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """,
        """
        CREATE TABLE IF NOT EXISTS SESSIONS (
            id SERIAL PRIMARY KEY,
            patient_id INTEGER REFERENCES PATIENTS(id),
            therapist_id INTEGER REFERENCES THERAPISTS(id),
            organization_id INTEGER REFERENCES ORGANIZATIONS(id),
            date DATE NOT NULL,
            mode TEXT NOT NULL, -- 'mild' 或 'moderate'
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
        """,
        """
        CREATE TABLE IF NOT EXISTS ROUNDS (
            id SERIAL PRIMARY KEY,
            session_id INTEGER REFERENCES SESSIONS(id),
            round_number INTEGER NOT NULL, -- 1-4
            response_time FLOAT,
            emotion TEXT, -- Kinect 偵測情緒
            generated_scene TEXT, -- AI 生成場景
            therapist_obs TEXT
        );
        """
    ]
    
    try:
        print("正在嘗試連線至本機 PostgreSQL...")
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()
        
        print("連線成功！開始建立最新的 5 張資料表...")
        for command in commands:
            cur.execute(command)
            
        conn.commit()
        cur.close()
        conn.close()
        print("========== 恭喜！本機資料庫 5 張表同步初始化成功！ ==========")
        
    except Exception as e:
        print(f"❌ 連線或建表失敗，錯誤訊息：{e}")
        print("請檢查：1. pgAdmin 的 m6_db 有沒有建？ 2. 你的密碼是不是 docker-compose 寫的 'password'？")

if __name__ == "__main__":
    init_db()