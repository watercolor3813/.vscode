import redis
import json
import time

# 連線到本地 Redis (預設 Port 6379)
r = redis.Redis(host='localhost', port=6379, decode_responses=True)

def start_session_cache(session_id, patient_id, mode="moderate"):
    """當療程開始時，初始化快取狀態 [cite: 490]"""
    session_key = f"session:{session_id}"
    data = {
        "patient_id": patient_id,
        "mode": mode,
        "status": "active",
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    }
    r.hset(session_key, mapping=data)
    # 設定過期時間 (例如 2 小時)，確保暫存圖片與數據自動清理 
    r.expire(session_key, 7200)
    print(f"✅ Session {session_id} 快取已啟動")

def update_kinect_data(session_id, emotion, score):
    """模擬每 0.5 秒更新一次的情緒數據 [cite: 388, 480]"""
    emotion_key = f"emotion:{session_id}"
    payload = {
        "emotion": emotion,
        "score": score,
        "timestamp": time.time()
    }
    # 寫入最新情緒
    r.set(emotion_key, json.dumps(payload))
    
    # 同時發佈到頻道，供治療師中控 Web 即時接收 [cite: 495, 597]
    r.publish("kinect_events", json.dumps({"event": "emotion_update", "data": payload}))

if __name__ == "__main__":
    # 測試執行
    S_ID = "SESS_001"
    start_session_cache(S_ID, "PAT_001")
    
    print("正在模擬發送即時情緒數據 (每秒 2 次)...")
    for _ in range(10):
        update_kinect_data(S_ID, "happy", 0.85)
        time.sleep(0.5)