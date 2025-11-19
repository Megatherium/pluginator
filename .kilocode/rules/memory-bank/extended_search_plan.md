# Extended Search System Plan: Semantic + Lexical with RRF

## Overview
Extend the current embedding system to support hybrid search combining semantic (vector) and lexical (fulltext) search using Reciprocal Rank Fusion (RRF). The system will be CLI-accessible via Click and structured for external use (MCP server integration).

## Extended Postgres Schema

### Current Schema (documents table)
```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;  -- For similarity search

CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL,
    category TEXT,
    chunk_index INTEGER DEFAULT 0,
    content TEXT,
    embedding VECTOR(768),
    content_tsv TSVECTOR,  -- For fulltext search
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes
CREATE INDEX ON documents USING ivfflat (embedding vector_cosine_ops);
CREATE INDEX ON documents USING GIN (content_tsv);
CREATE INDEX ON documents (filename);
```

### Additional Tables (if needed)
```sql
-- Search results cache (optional)
CREATE TABLE search_cache (
    id SERIAL PRIMARY KEY,
    query_hash TEXT UNIQUE,
    query_text TEXT,
    search_type TEXT, -- 'semantic', 'lexical', 'hybrid'
    results JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
```

## System Components

### 1. Data Ingestion Module
- **File**: `ingestion.py`
- **Functions**:
  - `load_and_chunk_documents(directory)`: Load docs, chunk with overlap
  - `generate_embeddings(chunks, model)`: Create vector embeddings
  - `generate_fts_vectors(chunks)`: Create tsvector for fulltext search
  - `store_in_db(chunks, embeddings, fts_vectors, db_config)`: Batch insert to Postgres

### 2. Search Module
- **File**: `search.py`
- **Functions**:
  - `semantic_search(query, model, db_config, limit=10)`: Vector similarity search
  - `lexical_search(query, db_config, limit=10)`: Fulltext search with ranking
  - `hybrid_search(query, model, db_config, limit=10, alpha=0.5)`: Combined with RRF
  - `reciprocal_rank_fusion(semantic_results, lexical_results, k=60)`: RRF algorithm

### 3. CLI Interface
- **File**: `cli.py`
- **Commands**:
  - `ingest`: Load documents and populate DB
  - `search`: Perform search with options (--type semantic/lexical/hybrid)
  - `benchmark`: Run embedding benchmarks
  - `stats`: Show DB statistics

### 4. Database Utilities
- **File**: `db_utils.py`
- **Functions**:
  - Connection management
  - Schema creation/verification
  - Batch operations
  - Search result formatting

## Implementation Details

### Reciprocal Rank Fusion (RRF)
```python
def reciprocal_rank_fusion(semantic_results, lexical_results, k=60):
    """
    Combine semantic and lexical results using RRF.
    RRF score = sum(1/(k + rank)) for each result across both lists.
    """
    scores = defaultdict(float)
    for rank, (doc_id, score) in enumerate(semantic_results):
        scores[doc_id] += 1.0 / (k + rank)
    for rank, (doc_id, score) in enumerate(lexical_results):
        scores[doc_id] += 1.0 / (k + rank)

    return sorted(scores.items(), key=lambda x: x[1], reverse=True)
```

### CLI Structure
```bash
# Ingest documents
python -m pluginator ingest --directory docs/neovim_references/

# Semantic search
python -m pluginator search "How to create a Neovim plugin?" --type semantic

# Lexical search
python -m pluginator search "vim plugin" --type lexical

# Hybrid search
python -m pluginator search "neovim lua plugin" --type hybrid --limit 20
```

### External Usage (MCP Server)
```python
from pluginator.search import hybrid_search
from pluginator.ingestion import load_and_chunk_documents

# Can be imported and used in MCP server
results = hybrid_search("query", model, db_config)
```

## Workflow

1. **Setup**: Create schema, load model
2. **Ingest**: Chunk docs → Generate embeddings + FTS → Store in DB
3. **Search**: Query → Run semantic + lexical → RRF combine → Return results
4. **CLI**: Click-based interface for all operations

## Dependencies to Add
- click: CLI framework
- psycopg2-binary: Postgres driver
- sentence-transformers: Embeddings
- langchain-text-splitters: Text chunking

## Testing Strategy
- Unit tests for search functions
- Integration tests with test DB
- CLI command testing
- Performance benchmarks for different search types

## Performance Considerations
- Batch embedding generation
- Connection pooling for DB
- Caching for frequent queries
- Index optimization for large datasets

## Future Extensions
- Support for different embedding models
- Custom ranking algorithms
- Result caching and invalidation
- Multi-language support
- API endpoints for web access