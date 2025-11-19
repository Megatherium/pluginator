"""
CLI interface for the pluginator search system.
"""

import json
import os
import sys
import click
from sentence_transformers import SentenceTransformer
from huggingface_hub import HfApi
from tqdm import tqdm

from .db_utils import create_schema, get_db_stats, clear_documents, DatabaseConnection
from .ingestion import ingest_documents
from .search import search_with_cache, format_search_results


def load_model_with_progress(model_name, trust_remote_code=False):
    """Load a SentenceTransformer model with download progress bar."""
    try:
        click.echo(f"🤖 Loading model: {model_name}")
        if trust_remote_code:
            click.echo("⚠️  Trusting remote code for custom model implementation")

        # Enable huggingface progress bars
        os.environ['HF_HUB_DISABLE_PROGRESS_BARS'] = 'False'

        model = SentenceTransformer(model_name, trust_remote_code=trust_remote_code)
        return model
    except Exception as e:
        click.echo(f"❌ Error loading model: {e}", err=True)
        raise


@click.group()
@click.option('--db-host', default=lambda: os.getenv('POSTGRES_HOST', 'localhost'), help='Database host')
@click.option('--db-port', default=lambda: os.getenv('POSTGRES_PORT', '55432'), help='Database port')
@click.option('--db-name', default=lambda: os.getenv('POSTGRES_DB', 'pluginator'), help='Database name')
@click.option('--db-user', default=lambda: os.getenv('POSTGRES_USER', 'postgres'), help='Database user')
@click.option('--db-password', default=lambda: os.getenv('POSTGRES_PASSWORD', 'securepassword'), help='Database password')
@click.pass_context
def cli(ctx, db_host, db_port, db_name, db_user, db_password):
    """Pluginator: Neovim documentation search system."""
    ctx.ensure_object(dict)
    ctx.obj['db_config'] = {
        'host': db_host,
        'port': db_port,
        'database': db_name,
        'user': db_user,
        'password': db_password,
    }


@cli.command()
@click.option('--model', default='all-MiniLM-L6-v2', help='Embedding model to determine vector dimensions')
@click.option('--trust-remote-code', is_flag=True, help='Trust remote code for custom model implementations')
@click.pass_context
def init(ctx, model, trust_remote_code):
    """Initialize the database schema."""
    click.echo(f"🔧 Initializing database schema with model: {model}")
    try:
        model_instance = load_model_with_progress(model, trust_remote_code=trust_remote_code)
        embedding_dim = model_instance.get_sentence_embedding_dimension()
        click.echo(f"📏 Model has {embedding_dim} dimensions")

        create_schema(ctx.obj['db_config'], embedding_dim)
        click.echo("✅ Schema created successfully!")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.argument('directory', type=click.Path(exists=True))
@click.option('--model', default='Qwen/Qwen3-Embedding-0.6B', help='Embedding model to use')
@click.option('--trust-remote-code', is_flag=True, help='Trust remote code for custom model implementations')
@click.option('--chunk-size', default=256, help='Chunk size for text splitting')
@click.option('--overlap', default=100, help='Overlap between chunks')
@click.option('--batch-size', default=32, help='Batch size for embedding generation')
@click.pass_context
def ingest(ctx, directory, model, trust_remote_code, chunk_size, overlap, batch_size):
    """Ingest documents from directory into the database."""
    click.echo(f"📥 Ingesting documents from {directory}")

    try:
        model_instance = load_model_with_progress(model, trust_remote_code=trust_remote_code)

        count = ingest_documents(
            directory=directory,
            model_name=model,
            db_config=ctx.obj['db_config'],
            chunk_size=chunk_size,
            overlap=overlap,
            batch_size=batch_size,
            model=model_instance,
            trust_remote_code=trust_remote_code
        )
        click.echo(f"✅ Ingested {count} chunks successfully!")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.argument('query')
@click.option('--type', 'search_type', type=click.Choice(['semantic', 'lexical', 'hybrid']),
              default='hybrid', help='Search type')
@click.option('--model', default='Qwen/Qwen3-Embedding-0.6B', help='Model for semantic/hybrid search')
@click.option('--trust-remote-code', is_flag=True, help='Trust remote code for custom model implementations')
@click.option('--limit', default=10, help='Maximum number of results')
@click.option('--no-cache', is_flag=True, help='Disable search caching')
@click.option('--human', '-H', is_flag=True, help='Human-readable output (default is JSON)')
@click.pass_context
def search(ctx, query, search_type, model, trust_remote_code, limit, no_cache, human):
    """Search for documents."""
    click.echo(f"🔍 Searching for: '{query}'")
    click.echo(f"📋 Search type: {search_type}")

    try:
        # Load model if needed
        model_instance = None
        if search_type in ['semantic', 'hybrid']:
            model_instance = load_model_with_progress(model, trust_remote_code=trust_remote_code)

        # Perform search
        results = search_with_cache(
            query=query,
            search_type=search_type,
            model=model_instance,
            db_config=ctx.obj['db_config'],
            limit=limit,
            use_cache=not no_cache
        )

        # Display results
        if results:
            if human:
                click.echo(f"📊 Found {len(results)} results:")
                click.echo("")
                click.echo(format_search_results(results))
            else:
                # JSON output
                json_results = []
                for doc_id, score, meta in results:
                    json_results.append({
                        'id': doc_id,
                        'score': score,
                        'filename': meta['filename'],
                        'category': meta['category'],
                        'chunk_index': meta['chunk_index'],
                        'content': meta['content']
                    })
                click.echo(json.dumps({
                    'query': query,
                    'search_type': search_type,
                    'total_results': len(results),
                    'results': json_results
                }, indent=2))
        else:
            if human:
                click.echo("❌ No results found.")
            else:
                click.echo(json.dumps({
                    'query': query,
                    'search_type': search_type,
                    'total_results': 0,
                    'results': []
                }, indent=2))

    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.pass_context
def stats(ctx):
    """Show database statistics."""
    click.echo("📊 Database Statistics:")
    try:
        stats = get_db_stats(ctx.obj['db_config'])
        click.echo(f"📄 Total documents: {stats['total_documents']}")
        click.echo(f"📦 Total chunks: {stats['total_chunks']}")
        click.echo(f"🔤 Total tokens: {stats['total_tokens']:,}")
        click.echo("📂 Categories:")
        for category, count in stats['categories'].items():
            click.echo(f"  - {category}: {count}")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.confirmation_option(prompt='Are you sure you want to clear all documents?')
@click.pass_context
def clear(ctx):
    """Clear all documents from the database."""
    click.echo("🗑️  Clearing all documents...")
    try:
        clear_documents(ctx.obj['db_config'])
        click.echo("✅ Documents cleared successfully!")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


@cli.command()
@click.confirmation_option(prompt='Are you sure you want to reset the database schema?')
@click.option('--model', default='all-MiniLM-L6-v2', help='Embedding model to determine vector dimensions')
@click.option('--trust-remote-code', is_flag=True, help='Trust remote code for custom model implementations')
@click.pass_context
def reset(ctx, model, trust_remote_code):
    """Reset the database schema (drop and recreate tables)."""
    click.echo(f"🔄 Resetting database schema with model: {model}")
    try:
        with DatabaseConnection(ctx.obj['db_config']) as conn:
            with conn.cursor() as cur:
                cur.execute("DROP TABLE IF EXISTS search_cache")
                cur.execute("DROP TABLE IF EXISTS documents")
            conn.commit()

        model_instance = load_model_with_progress(model, trust_remote_code=trust_remote_code)
        embedding_dim = model_instance.get_sentence_embedding_dimension()
        click.echo(f"📏 Model has {embedding_dim} dimensions")

        create_schema(ctx.obj['db_config'], embedding_dim)
        click.echo("✅ Schema reset successfully!")
    except Exception as e:
        click.echo(f"❌ Error: {e}", err=True)


if __name__ == '__main__':
    cli()
