import psycopg2
import json
from datetime import datetime

DB_CONFIG = {
    "dbname": "memory_theater_db",
    "user": "postgres",
    "password": "1234",
    "host": "localhost",
    "port": "5432"
}

def create_patient_record():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        cur = conn.cursor()

        # 1. 先建立一個預設機構 (如果還沒有的話)
        cur.execute("INSERT INTO organizations (name, address) VALUES (%s, %s) RETURNING id;", 
                   ("幸福長照中心", "台中市西屯區..."))
        org_id = cur.fetchone()[0]

        # 2. 定義王伯伯的完整資料 (完全符合 ER 圖欄位)
        patient_info = {
            "org_id": org_id,
            "name": "王大明",
            "birth_year": 1945,
            "hometown": "台中清水",
            "occupation": "紡織廠機台操作員",
            "family": json.dumps({"兒子": "王小明", "配偶": "李女士"}),
            "preferences": json.dumps(["爌肉飯", "歌仔戲", "溪邊釣魚"]),
            "taboo_words": json.dumps(["1921年大火", "嚴肅的宗教話題"]),
            "scene_weights": json.dumps({
                "factory": 0.8,    # 工廠場景權重高
                "temple": 0.5,     # 廟會一般
                "nature": 0.7      # 自然風景偏高
            })
        }

        # 3. 執行寫入
        sql = """
            INSERT INTO patients (
                organization_id, name, birth_year, hometown, 
                occupation, family, preferences, taboo_words, scene_weights
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id;
        """
        
        cur.execute(sql, (
            patient_info["org_id"], patient_info["name"], patient_info["birth_year"],
            patient_info["hometown"], patient_info["occupation"], patient_info["family"],
            patient_info["preferences"], patient_info["taboo_words"], patient_info["scene_weights"]
        ))

        patient_id = cur.fetchone()[0]
        conn.commit()
        
        print(f"✅ 王伯伯建檔成功！")
        print(f"🔹 機構 ID: {org_id}")
        print(f"🔹 長者 ID: {patient_id}")
        print(f"🔹 設定場景權重: 工廠({patient_info['scene_weights']})")

        cur.close()
        conn.close()
    except Exception as e:
        print(f"❌ 建檔失敗: {e}")

if __name__ == "__main__":
    create_patient_record()