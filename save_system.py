import sqlite3, json, os
class SaveSystem:
    def __init__(self, path="save.db"):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.execute("CREATE TABLE IF NOT EXISTS player (id INTEGER PRIMARY KEY, data TEXT)")
        self.conn.commit()
    def load(self):
        row = self.conn.execute("SELECT data FROM player WHERE id=1").fetchone()
        if row:
            return json.loads(row[0])
        data = {"coins": 200, "gems": 0, "owned_skins": ["default"],
                "selected_skin": "default", "upgrades": {}, "level": 1}
        self.save(data)
        return data
    def save(self, data):
        self.conn.execute("INSERT OR REPLACE INTO player (id, data) VALUES (1, ?)", (json.dumps(data),))
        self.conn.commit()
