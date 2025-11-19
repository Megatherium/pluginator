#!/usr/bin/env python3
"""
Embedding Benchmark Script for Neovim Documentation

This script loads Neovim documentation files, chunks them, and generates embeddings
using Qwen/Qwen3-Embedding-0.6B model locally. Shows cool stats including tokens/s,
total tokens processed, and progress bars.
"""

import os
import time
import random
from pathlib import Path
from typing import List, Dict, Any

from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from tqdm import tqdm
import numpy as np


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


def count_tokens(text: str, tokenizer) -> int:
    """Count tokens in text using the model's tokenizer."""
    return len(tokenizer.encode(text))


def benchmark_embeddings(chunks: List[Dict[str, Any]], model_name: str = "Qwen/Qwen3-Embedding-0.6B"):
    """Run embedding benchmark with progress bars and stats."""
    print(f"Loading model: {model_name}")
    model = SentenceTransformer(model_name)
    tokenizer = model.tokenizer

    total_tokens = 0
    start_time = time.time()

    # Group chunks by filename for per-file progress
    files_grouped = {}
    for chunk in chunks:
        filename = chunk['filename']
        if filename not in files_grouped:
            files_grouped[filename] = []
        files_grouped[filename].append(chunk)

    print(f"\n🚀 Embedding {len(chunks)} chunks from {len(files_grouped)} files")
    print("=" * 60)

    overall_progress = tqdm(total=len(chunks), desc="Overall Progress", unit="chunks")

    for filename, file_chunks in files_grouped.items():
        file_tokens = sum(count_tokens(c['content'], tokenizer) for c in file_chunks)

        with tqdm(total=len(file_chunks), desc=f"Processing: {filename[:30]}",
                  unit="chunks", leave=False) as file_pbar:

            file_embeddings = []
            for chunk in file_chunks:
                # Count tokens for this chunk
                chunk_tokens = count_tokens(chunk['content'], tokenizer)
                total_tokens += chunk_tokens

                # Generate embedding
                embedding = model.encode(chunk['content'], convert_to_numpy=True)
                file_embeddings.append(embedding)

                file_pbar.update(1)
                overall_progress.update(1)

        # Show file stats
        elapsed = time.time() - start_time
        tokens_per_sec = total_tokens / elapsed if elapsed > 0 else 0
        tqdm.write(f"📄 {filename}: {len(file_chunks)} chunks, {file_tokens:,} tokens | "
                  f"Speed: {tokens_per_sec:.0f} tokens/s")

    overall_progress.close()

    # Final stats
    total_time = time.time() - start_time
    avg_tokens_per_sec = total_tokens / total_time if total_time > 0 else 0

    print("\n" + "=" * 60)
    print("🎉 Benchmark Complete!")
    print(f"📊 Total chunks: {len(chunks):,}")
    print(f"📊 Total tokens: {total_tokens:,}")
    print(f"⏱️  Total time: {total_time:.2f}s")
    print(f"⚡ Average speed: {avg_tokens_per_sec:.0f} tokens/s")
    print(f"📈 Model: {model_name}")
    print("=" * 60)


def main():
    """Main function."""
    docs_dir = "docs/neovim_references"

    if not os.path.exists(docs_dir):
        print(f"Error: Directory {docs_dir} not found!")
        return

    print("🔍 Loading documents...")
    documents = load_documents(docs_dir)
    print(f"📚 Found {len(documents)} documents")

    print("✂️  Chunking documents...")
    chunks = chunk_documents(documents)
    print(f"📦 Created {len(chunks)} chunks")

    # Sample 5% of chunks for benchmarking
    sample_size = max(1, len(chunks) // 20)  # 5%
    sampled_chunks = random.sample(chunks, sample_size)
    print(f"🎯 Sampling {sample_size} chunks (5%) for benchmark")

    # Run benchmark
    benchmark_embeddings(sampled_chunks)


if __name__ == "__main__":
    main()