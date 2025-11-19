# Local Embedding Setup with Qwen/Qwen3-Embedding-0.6B

## Postgres Schema

```sql
-- Enable the pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Create the documents table for storing embeddings
CREATE TABLE documents (
    id SERIAL PRIMARY KEY,
    filename TEXT NOT NULL,
    category TEXT,
    chunk_index INTEGER DEFAULT 0,
    content TEXT,
    embedding VECTOR(768)
);

-- Optional: Index for faster similarity search
CREATE INDEX ON documents USING ivfflat (embedding vector_cosine_ops);
```

## Dependencies

Update `pyproject.toml` to include:
- sentence-transformers
- tqdm
- psycopg2-binary
- langchain (for text splitting)

## Embedding Benchmark Script

### Overview
- Load all .txt and .md files from `docs/neovim_references/`
- Chunk texts using RecursiveCharacterTextSplitter (chunk_size=1000, overlap=200)
- Embed chunks using Qwen/Qwen3-Embedding-0.6B via sentence-transformers
- Show progress bar with tqdm
- Display stats: tokens/s, total tokens processed, current filename
- Benchmark mode: don't store in DB yet

### Key Features
- Use model's tokenizer to count tokens accurately
- Calculate processing speed in tokens/second
- Display real-time progress with filename and chunk count
- Final summary with total time, average speed

### Sample Output
```
Embedding Neovim Documentation
Processing: official/api.txt (chunks: 45) |████████████████████| 100% | ETA: 0:00:00
Tokens processed: 125,430 | Speed: 2,847 tokens/s

Processing: best-practices/lumen-oss-nvim-best-practices.md (chunks: 12) |████████| 100% | ETA: 0:00:05
...

Total: 1,245,678 tokens in 7m 23s | Avg speed: 2,812 tokens/s
```

## Workflow Diagram

```mermaid
graph TD
    A[Load Documents] --> B[Chunk Texts]
    B --> C[Initialize Model]
    C --> D[Embed Chunks with Progress]
    D --> E[Calculate Stats]
    E --> F[Display Results]
```

## Implementation Steps
1. Update dependencies
2. Create `embed_benchmark.py` script
3. Test on single file
4. Run full benchmark
5. Prepare for storage integration