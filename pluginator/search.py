"""
Search module for the pluginator system.
Supports semantic, lexical, and hybrid search with RRF.
"""

import hashlib
import json
import sys
from collections import defaultdict
from typing import List, Dict, Any, Tuple, Optional
from sentence_transformers import SentenceTransformer

from .db_utils import DatabaseConnection


def semantic_search(query: str, model: SentenceTransformer, db_config: Dict[str, str],
                   limit: int = 10) -> List[Tuple[int, float, Dict[str, Any]]]:
    """Perform semantic search using vector similarity."""
    # Generate query embedding
    query_embedding = model.encode([query], convert_to_numpy=True)[0]

    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            # Vector similarity search
            cur.execute("""
                SELECT id, 1 - (embedding <=> %s::vector) as similarity,
                       filename, category, chunk_index, content
                FROM documents
                ORDER BY embedding <=> %s::vector
                LIMIT %s
            """, (query_embedding.tolist(), query_embedding.tolist(), limit))

            results = []
            for row in cur.fetchall():
                doc_id, similarity, filename, category, chunk_index, content = row
                results.append((doc_id, similarity, {
                    'filename': filename,
                    'category': category,
                    'chunk_index': chunk_index,
                    'content': content
                }))

    return results


def lexical_search(query: str, db_config: Dict[str, str], limit: int = 10) -> List[Tuple[int, float, Dict[str, Any]]]:
    """Perform lexical search using full-text search."""
    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            # Full-text search with ranking
            cur.execute("""
                SELECT id, ts_rank(content_tsv, plainto_tsquery(%s)) as rank,
                       filename, category, chunk_index, content
                FROM documents
                WHERE content_tsv @@ plainto_tsquery(%s)
                ORDER BY rank DESC
                LIMIT %s
            """, (query, query, limit))

            results = []
            for row in cur.fetchall():
                doc_id, rank, filename, category, chunk_index, content = row
                results.append((doc_id, rank, {
                    'filename': filename,
                    'category': category,
                    'chunk_index': chunk_index,
                    'content': content
                }))

    return results


def reciprocal_rank_fusion(semantic_results: List[Tuple[int, float, Dict[str, Any]]],
                          lexical_results: List[Tuple[int, float, Dict[str, Any]]],
                          k: int = 60) -> List[Tuple[int, float, Dict[str, Any]]]:
    """
    Combine semantic and lexical results using Reciprocal Rank Fusion (RRF).
    RRF score = sum(1/(k + rank)) for each result across both lists.
    """
    scores = defaultdict(float)
    metadata = {}

    # Process semantic results
    for rank, (doc_id, score, meta) in enumerate(semantic_results):
        scores[doc_id] += 1.0 / (k + rank)
        metadata[doc_id] = meta

    # Process lexical results
    for rank, (doc_id, score, meta) in enumerate(lexical_results):
        scores[doc_id] += 1.0 / (k + rank)
        metadata[doc_id] = meta

    # Sort by RRF score
    sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)

    # Return top results with metadata
    return [(doc_id, score, metadata[doc_id]) for doc_id, score in sorted_results]


def hybrid_search(query: str, model: SentenceTransformer, db_config: Dict[str, str],
                 limit: int = 10, k: int = 60) -> List[Tuple[int, float, Dict[str, Any]]]:
    """Perform hybrid search combining semantic and lexical results with RRF."""
    # Get results from both search types (use higher limit for better fusion)
    extended_limit = limit * 2

    semantic_results = semantic_search(query, model, db_config, extended_limit)
    lexical_results = lexical_search(query, db_config, extended_limit)

    # Combine with RRF
    combined_results = reciprocal_rank_fusion(semantic_results, lexical_results, k)

    # Return top results
    return combined_results[:limit]


def search_with_cache(query: str, search_type: str, model: Optional[SentenceTransformer],
                     db_config: Dict[str, str], limit: int = 10,
                     use_cache: bool = True) -> List[Tuple[int, float, Dict[str, Any]]]:
    """Search with optional caching."""
    if not use_cache:
        return _perform_search(query, search_type, model, db_config, limit)

    # Generate cache key
    query_hash = hashlib.md5(f"{query}_{search_type}_{limit}".encode()).hexdigest()

    # Check cache
    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT results FROM search_cache
                WHERE query_hash = %s
            """, (query_hash,))
            cached = cur.fetchone()

            if cached:
                # Handle cached results - could be JSON string or already parsed Python object
                cached_data = cached[0]
                if isinstance(cached_data, str):
                    cached_results = json.loads(cached_data)
                else:
                    # Already parsed by psycopg2
                    cached_results = cached_data

                results = [(doc_id, score, meta) for doc_id, score, meta in cached_results]
                return results

    # Perform search
    results = _perform_search(query, search_type, model, db_config, limit)

    # Cache results
    with DatabaseConnection(db_config) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO search_cache (query_hash, query_text, search_type, results)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (query_hash) DO UPDATE SET
                    results = EXCLUDED.results,
                    created_at = NOW()
            """, (query_hash, query, search_type, json.dumps(results)))
        conn.commit()

    return results


def _perform_search(query: str, search_type: str, model: Optional[SentenceTransformer],
                   db_config: Dict[str, str], limit: int) -> List[Tuple[int, float, Dict[str, Any]]]:
    """Internal search function."""
    if search_type == 'semantic':
        if model is None:
            raise ValueError("Model required for semantic search")
        return semantic_search(query, model, db_config, limit)
    elif search_type == 'lexical':
        return lexical_search(query, db_config, limit)
    elif search_type == 'hybrid':
        if model is None:
            raise ValueError("Model required for hybrid search")
        return hybrid_search(query, model, db_config, limit)
    else:
        raise ValueError(f"Unknown search type: {search_type}")


def format_search_results(results: List[Tuple[int, float, Dict[str, Any]]]) -> str:
    """Format search results for display."""
    if not results:
        return "No results found."

    output = []
    for i, (doc_id, score, meta) in enumerate(results, 1):
        output.append(f"{i}. [{meta['filename']}] (Score: {score:.4f})")
        output.append(f"   Category: {meta['category']}")
        content_preview = meta['content'][:200] + "..." if len(meta['content']) > 200 else meta['content']
        output.append(f"   Content: {content_preview}")
        output.append("")

    return "\n".join(output)