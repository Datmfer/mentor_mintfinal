import sqlite3

# Create tables in the correct database file
conn = sqlite3.connect('mentor_mint.db')
cursor = conn.cursor()

try:
    # Create Conversation table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS core_conversation (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at DATETIME NOT NULL,
        updated_at DATETIME NOT NULL,
        request_status VARCHAR(20) NOT NULL DEFAULT 'pending',
        requester_id INTEGER NOT NULL
    );
    ''')
    print("Created core_conversation table")

    # Create Conversation participants many-to-many table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS core_conversation_participants (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER NOT NULL,
        userprofile_id INTEGER NOT NULL,
        UNIQUE (conversation_id, userprofile_id)
    );
    ''')
    print("Created core_conversation_participants table")

    # Drop existing message table if it exists
    cursor.execute('DROP TABLE IF EXISTS core_message;')
    print("Dropped existing core_message table")

    # Create new Message table
    cursor.execute('''
    CREATE TABLE core_message (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        body TEXT NOT NULL,
        sent_at DATETIME NOT NULL,
        is_read BOOLEAN NOT NULL DEFAULT 0,
        conversation_id INTEGER NOT NULL,
        sender_id INTEGER NOT NULL
    );
    ''')
    print("Created new core_message table")

    conn.commit()
    
    # Verify tables were created
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%conversation%';")
    tables = cursor.fetchall()
    print("Conversation tables found:", tables)
    
    print('All tables created successfully in mentor_mint.db')
    
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
