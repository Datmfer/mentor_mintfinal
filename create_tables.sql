CREATE TABLE IF NOT EXISTS core_conversation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    request_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    requester_id INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS core_conversation_participants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    conversation_id INTEGER NOT NULL,
    userprofile_id INTEGER NOT NULL,
    UNIQUE (conversation_id, userprofile_id)
);

DROP TABLE IF EXISTS core_message;

CREATE TABLE core_message (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    body TEXT NOT NULL,
    sent_at DATETIME NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT 0,
    conversation_id INTEGER NOT NULL,
    sender_id INTEGER NOT NULL
);
