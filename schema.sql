-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the documents table for storing embeddings and FTS
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL,
    category TEXT,
    chunk_index INTEGER DEFAULT 0,
    content TEXT,
    embedding VECTOR(384),
    content_tsv TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX ON documents USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX ON documents USING GIN (content_tsv);
CREATE INDEX ON documents (filename);

-- Optional: Search cache table
CREATE TABLE search_cache (
    id SERIAL PRIMARY KEY,
    query_hash TEXT UNIQUE,
    query_text TEXT,
    search_type TEXT, -- 'semantic', 'lexical', 'hybrid'
    results JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);