import json
from database import Database


class SessionManager:
    def __init__(self):
        self.db = Database()

    async def save(self, platform, context):
        state = await context.storage_state()

        self.db.connection.execute(
            """
            INSERT OR REPLACE INTO sessions
            (platform, storage_state)
            VALUES (?, ?)
        """,
            (platform, json.dumps(state)),
        )

        self.db.connection.commit()

    def load(self, platform):
        row = self.db.connection.execute(
            "SELECT storage_state FROM sessions WHERE platform = ?", (platform,)
        ).fetchone()

        if row:
            print("Saved session found")
            return json.loads(row[0])

        print("No saved session found")
        return None

    def exists(self, platform):
        return self.load(platform) is not None

    def delete(self, platform):
        self.db.connection.execute(
            "DELETE FROM sessions WHERE platform = ?", (platform,)
        )
        self.db.connection.commit()

    def close(self):
        self.db.close()
