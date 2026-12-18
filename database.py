import json
import sqlite3
from config import DATABASE_PATH, POSTS_DATABASE_PATH


class Database:
    def __init__(self):
        DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

        self.connection = sqlite3.connect(DATABASE_PATH)
        self.create_tables()

    def create_tables(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                platform TEXT PRIMARY KEY,
                storage_state TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """)
        self.connection.commit()

    def close(self):
        self.connection.close()


class PostDatabase:
    def __init__(self):
        POSTS_DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(POSTS_DATABASE_PATH)
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                platform TEXT NOT NULL,
                post_id TEXT NOT NULL,
                username TEXT,
                caption TEXT,
                posting_date TEXT,
                image_urls TEXT NOT NULL,
                video_urls TEXT NOT NULL,
                local_video_paths TEXT NOT NULL,
                PRIMARY KEY (platform, post_id)
            )
            """)
        self.connection.commit()

    def save(self, platform, post_id, post, video_paths):
        record = {
            "platform": platform,
            "post_id": post_id,
            **post,
            "local_video_paths": video_paths,
        }
        self.connection.execute(
            """INSERT OR REPLACE INTO posts
               (platform, post_id, username, caption, posting_date,
                image_urls, video_urls, local_video_paths)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                platform,
                post_id,
                post["username"],
                post["caption"],
                post["posting_date"],
                json.dumps(post["image_urls"], ensure_ascii=False),
                json.dumps(post["video_urls"], ensure_ascii=False),
                json.dumps(video_paths, ensure_ascii=False),
            ),
        )
        self.connection.commit()
        return record

    def close(self):
        self.connection.close()
