import aiosqlite
import os

DB_PATH = os.path.join(os.path.dirname(__file__), 'data', 'dudebot.db')

async def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS config (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        await db.execute('''
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT,
                trigger_phrase TEXT,
                response TEXT
            )
        ''')
        
        # Insert default prefix if not exists
        await db.execute('''
            INSERT OR IGNORE INTO config (key, value) VALUES ('prefix', '^')
        ''')
        await db.commit()

async def get_config(key: str, default=None):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT value FROM config WHERE key = ?', (key,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else default

async def set_config(key: str, value: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('INSERT OR REPLACE INTO config (key, value) VALUES (?, ?)', (key, value))
        await db.commit()

async def get_all_knowledge():
    async with aiosqlite.connect(DB_PATH) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute('SELECT * FROM knowledge') as cursor:
            return await cursor.fetchall()
            
async def add_knowledge(k_type: str, trigger: str, response: str):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('INSERT INTO knowledge (type, trigger_phrase, response) VALUES (?, ?, ?)', (k_type, trigger, response))
        await db.commit()
