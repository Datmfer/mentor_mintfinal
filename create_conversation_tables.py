#!/usr/bin/env python
import os
import django
import sqlite3

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mentormint.settings')
django.setup()

# Create the conversation tables manually
conn = sqlite3.connect('db.sqlite3')
cursor = conn.cursor()

# Create Conversation table
cursor.execute('''
CREATE TABLE IF NOT EXISTS core_conversation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    request_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    requester_id INTEGER NOT NULL,
    FOREIGN KEY (requester_id) REFERENCES core_userprofile (id)
);
''')

# Create Conversation participants many-to-many table
cursor.execute('''
CREATE TABLE IF NOT EXISTS core_conversation_participants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    userprofile_id INTEGER NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES core_conversation (id),
    FOREIGN KEY (userprofile_id) REFERENCES core_userprofile (id),
    UNIQUE (conversation_id, userprofile_id)
);
''')

# Backup existing messages table if it exists
try:
    cursor.execute("ALTER TABLE core_message RENAME TO core_message_backup;")
    print("Backed up existing messages table")
except sqlite3.OperationalError:
    print("No existing messages table to backup")

# Create new Message table
cursor.execute('''
CREATE TABLE IF NOT EXISTS core_message (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    body TEXT NOT NULL,
    sent_at DATETIME NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT 0,
    conversation_id INTEGER NOT NULL,
    sender_id INTEGER NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES core_conversation (id),
    FOREIGN KEY (sender_id) REFERENCES core_userprofile (id)
);
''')

# Mark migration as applied
cursor.execute('''
INSERT OR IGNORE INTO django_migrations (app, name, applied) 
VALUES ('core', '0012_conversation_messaging_redesign', datetime('now'));
''')

conn.commit()
conn.close()

print("Successfully created conversation tables!")
