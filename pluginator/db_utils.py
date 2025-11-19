"""
Database utilities for the pluginator search system.
"""

import os
import psycopg2
from psycopg2.extras import execute_values
from typing import List, Dict, Any, Optional
import json


class DatabaseConnection:
    """Context manager for database connections."""

    def __init__(self, db_config: Optional[Dict[str, str]] = None):
        if db_config is None:
            db_config = {
                'host': os.getenv('POSTGRES_HOST', 'localhost'),
                'port': os.getenv('POSTGRES_PORT', '55432'),
                'database': os.getenv('POSTGRES_DB', 'pluginator'),
                'user': os.getenv('POSTGRES_USER', 'postgres'),
                'password': os.getenv('POSTGRES_PASSWORD', 'securepassword'),
            }
        self.db_config = db_config
        self.conn = None

    def __enter__(self):
        self.conn = psycopg2.connect(**self.db_config)
        return self.conn

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.conn:
            self.conn.close()


def create_schema(db_config: Dict[str, str], embedding_dim: int = 768):
    """Create the database schema if it doesn't exist."""
    schema_sql = f"""
    -- Enable the pgvector extension
    CREATE EXTENSION IF NOT EXISTS vector;

    -- Create the documents table for storing embeddings and FTS
    CREATE TABLE IF NOT EXISTS documents (
        id SERIAL PRIMARY KEY,
        filename TEXT NOT NULL,
        category TEXT,
        chunk_index INTEGER DEFAULT 0,
        content TEXT,
        embedding VECTOR({embedding_dim}),
        content_tsv TSVECTOR GENERATED ALWAYS AS (to_tsvector('english', content)) STORED,
        created_at TIMESTAMP DEFAULT NOW()
    );

    -- Indexes for performance
    CREATE INDEX IF NOT EXISTS idx_documents_embedding ON documents USING ivfflat (embedding vector_cosine_ops);
    CREATE INDEX IF NOT EXISTS idx_documents_tsv ON documents USING GIN (content_tsv);
    CREATE INDEX IF NOT EXISTS idx_documents_filename ON documents (filename);

    -- Optional: Search cache table
    CREATE TABLE IF NOT EXISTS search_cache (
        id SERIAL PRIMARY KEY,
        query_hash TEXT UNIQUE,
        query_text TEXT,
        search_type TEXT, -- 'semantic', 'lexical', 'hybrid'
        results JSONB,
        created_at TIMESTAMP DEFAULT NOW()
    );
    """

    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            cur.execute(schema_sql)
        conn.commit()


def store_documents(chunks: List[Dict[str, Any]], embeddings: List[List[float]],
                   db_config: Dict[str, str]):
    """Store documents with embeddings and FTS vectors in the database."""
    # Prepare data
    data = []
    for chunk, embedding in zip(chunks, embeddings):
        data.append((
            chunk['filename'],
            chunk['category'],
            chunk['chunk_index'],
            chunk['content'],
            embedding
        ))

    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            # Insert data
            execute_values(cur, """
                INSERT INTO documents (filename, category, chunk_index, content, embedding)
                VALUES %s
            """, data)
        conn.commit()


def get_document_count(db_config: Dict[str, str]) -> int:
    """Get the total number of documents in the database."""
    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT COUNT(*) FROM documents")
            return cur.fetchone()[0]


def clear_documents(db_config: Dict[str, str]):
    """Clear all documents from the database."""
    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM documents")
        conn.commit()


def get_db_stats(db_config: Dict[str, str]) -> Dict[str, Any]:
    """Get database statistics."""
    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            # Total documents
            cur.execute("SELECT COUNT(*) FROM documents")
            total_docs = cur.fetchone()[0]

            # Total chunks
            cur.execute("SELECT COUNT(*) FROM documents")
            total_chunks = cur.fetchone()[0]

            # Categories
            cur.execute("SELECT category, COUNT(*) FROM documents GROUP BY category")
            categories = dict(cur.fetchall())

            # Total tokens (approximate)
            cur.execute("SELECT SUM(LENGTH(content) - LENGTH(REPLACE(content, ' ', '')) + 1) FROM documents")
            total_tokens = cur.fetchone()[0] or 0

            return {
                'total_documents': total_docs,
                'total_chunks': total_chunks,
                'categories': categories,
                'total_tokens': total_tokens
            }