"""
Document ingestion module for the pluginator search system.
"""

import os
from pathlib import Path
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tqdm import tqdm
import numpy as np

from .db_utils import store_documents


def load_documents(directory: str) -> List[Dict[str, Any]]:
    """Load all .txt and .md files from the directory recursively."""
    documents = []
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith(('.txt', '.md')):
                path = os.path.join(root, file)
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    category = os.path.basename(root)
                    documents.append({
                        'filename': file,
                        'path': path,
                        'category': category,
                        'content': content
                    })
                except Exception as e:
                    print(f"Error reading {path}: {e}")
    return documents


def chunk_documents(documents: List[Dict[str, Any]], chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, Any]]:
    """Chunk documents into smaller pieces."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        length_function=len
    )

    chunks = []
    for doc in documents:
        splits = text_splitter.split_text(doc['content'])
        for i, split in enumerate(splits):
            chunks.append({
                'filename': doc['filename'],
                'category': doc['category'],
                'chunk_index': i,
                'content': split,
                'total_chunks': len(splits)
            })
    return chunks


def generate_embeddings(chunks: List[Dict[str, Any]], model: SentenceTransformer, batch_size: int = 32) -> List[List[float]]:
    """Generate embeddings for chunks using the model."""
    texts = [chunk['content'] for chunk in chunks]

    embeddings = []
    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i:i + batch_size]
        batch_embeddings = model.encode(batch_texts, convert_to_numpy=True)
        embeddings.extend(batch_embeddings.tolist())

    return embeddings


def ingest_documents(directory: str, model_name: str = "Qwen/Qwen3-Embedding-0.6B",
                    db_config: Dict[str, str] = None, chunk_size: int = 1000,
                    overlap: int = 200, batch_size: int = 32, model: SentenceTransformer = None,
                    trust_remote_code: bool = False):
    """Complete ingestion pipeline: load, chunk, embed, store."""
    import time

    start_time = time.time()

    print("🔍 Loading documents...")
    documents = load_documents(directory)
    print(f"📚 Found {len(documents)} documents")

    print("✂️  Chunking documents...")
    chunks = chunk_documents(documents, chunk_size, overlap)
    print(f"📦 Created {len(chunks)} chunks")

    if model is None:
        print(f"🤖 Loading model: {model_name}")
        if trust_remote_code:
            print("⚠️  Trusting remote code for custom model implementation")
        model = SentenceTransformer(model_name, trust_remote_code=trust_remote_code)
    else:
        print(f"🤖 Using provided model: {model_name}")
    tokenizer = model.tokenizer

    # Group chunks by filename for per-file stats
    files_grouped = {}
    for chunk in chunks:
        filename = chunk['filename']
        if filename not in files_grouped:
            files_grouped[filename] = []
        files_grouped[filename].append(chunk)

    print("🧮 Generating embeddings...")
    overall_progress = tqdm(total=len(chunks), desc="Overall Progress", unit="chunks")

    total_tokens = 0
    for filename, file_chunks in files_grouped.items():
        file_start = time.time()

        # Generate embeddings for this file's chunks
        file_texts = [chunk['content'] for chunk in file_chunks]
        file_embeddings = []
        for i in range(0, len(file_texts), batch_size):
            batch_texts = file_texts[i:i + batch_size]
            batch_embeddings = model.encode(batch_texts, convert_to_numpy=True)
            file_embeddings.extend(batch_embeddings.tolist())

        # Store file chunks
        store_documents(file_chunks, file_embeddings, db_config)

        # Calculate file stats
        file_tokens = sum(len(tokenizer.encode(chunk['content'])) for chunk in file_chunks)
        total_tokens += file_tokens
        file_time = time.time() - file_start
        file_tokens_per_sec = file_tokens / file_time if file_time > 0 else 0

        overall_progress.update(len(file_chunks))

        tqdm.write(f"📄 {filename}: {len(file_chunks)} chunks, {file_tokens:,} tokens | "
                  f"Speed: {file_tokens_per_sec:.0f} tokens/s")

    overall_progress.close()

    # Final stats
    total_time = time.time() - start_time
    avg_tokens_per_sec = total_tokens / total_time if total_time > 0 else 0

    print("✅ Ingestion complete!")
    print(f"📊 Total chunks: {len(chunks):,}")
    print(f"📊 Total tokens: {total_tokens:,}")
    print(f"⏱️  Total time: {total_time:.2f}s")
    print(f"⚡ Average speed: {avg_tokens_per_sec:.0f} tokens/s")
    print(f"📈 Model: {model_name}")

    return len(chunks)