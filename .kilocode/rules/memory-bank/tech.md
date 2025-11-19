# Technology and stuff

## Docker Compose

In general your dev environment should boot when doing a `docker compose up`
The defaults are loaded from $PROJECTROOT/.env

### Database

We're using Postgres with pgvector (to perform hybrid search later on).
Default port is 55432 - can be overridden with $POSTGRES_PORT
The data is persisted

## Embedding model

The current idea is to use Qwen/Qwen3-Embedding-0.6B via sentence-transformers and see how it works.
