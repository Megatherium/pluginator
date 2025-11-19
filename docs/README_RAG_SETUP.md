# Instructions for Proceeding with Neovim Plugin Documentation for RAG

## Overview
The prepared material in `docs/neovim_references/` consists of clean text files organized by category (official, best-practices, testing, distribution, community). These are ready for embedding and vector storage. Below are step-by-step instructions for feeding them to an embedding AI, storing in Qdrant, and activating RAG for agents like KiloCode.

## 1. Feeding Material to an Embedding AI

### Prerequisites
- Install required libraries: `pip install sentence-transformers qdrant-client numpy`
- Choose an embedding model (e.g., `all-MiniLM-L6-v2` for efficiency, or `text-embedding-ada-002` via OpenAI API)

### Steps
1. **Load the text files**:
   ```python
   import os
   import json

   def load_documents(directory):
       documents = []
       for root, dirs, files in os.walk(directory):
           for file in files:
               if file.endswith(('.txt', '.md')):
                   path = os.path.join(root, file)
                   with open(path, 'r', encoding='utf-8') as f:
                       content = f.read()
                   documents.append({
                       'id': path,  # Use file path as unique ID
                       'text': content,
                       'metadata': {'category': os.path.basename(root), 'filename': file}
                   })
       return documents

   docs = load_documents('docs/neovim_references/')
   ```

2. **Chunk the text** (for better retrieval, split long documents):
   ```python
   from langchain.text_splitter import RecursiveCharacterTextSplitter

   text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
   chunks = []
   for doc in docs:
       splits = text_splitter.split_text(doc['text'])
       for i, split in enumerate(splits):
           chunks.append({
               'id': f"{doc['id']}_chunk_{i}",
               'text': split,
               'metadata': doc['metadata']
           })
   ```

3. **Generate embeddings**:
   - Using Sentence Transformers (free, local):
     ```python
     from sentence_transformers import SentenceTransformer

     model = SentenceTransformer('all-MiniLM-L6-v2')
     embeddings = model.encode([chunk['text'] for chunk in chunks])
     ```
   - Or using OpenAI (requires API key):
     ```python
     import openai

     openai.api_key = 'your-api-key'
     embeddings = []
     for chunk in chunks:
         response = openai.Embedding.create(input=chunk['text'], model='text-embedding-ada-002')
         embeddings.append(response['data'][0]['embedding'])
     ```

4. **Prepare data for storage**:
   ```python
   vectors = [
       {
           'id': chunk['id'],
           'vector': embedding.tolist(),
           'payload': chunk['metadata']
       }
       for chunk, embedding in zip(chunks, embeddings)
   ]
   ```

## 2. Storing Embeddings in Qdrant DB

### Prerequisites
- Install Qdrant: `pip install qdrant-client`
- Run Qdrant locally: `docker run -p 6333:6333 qdrant/qdrant` (or use cloud instance)

### Steps
1. **Connect to Qdrant**:
   ```python
   from qdrant_client import QdrantClient

   client = QdrantClient(host='localhost', port=6333)  # Or cloud URL
   ```

2. **Create collection**:
   ```python
   client.create_collection(
       collection_name='neovim_docs',
       vectors_config={'size': len(embeddings[0]), 'distance': 'Cosine'}  # Adjust size based on model
   )
   ```

3. **Upload vectors**:
   ```python
   client.upload_points(
       collection_name='neovim_docs',
       points=vectors
   )
   ```

4. **Verify**:
   ```python
   print(client.count(collection_name='neovim_docs'))
   ```

## 3. Activating RAG in KiloCode or Other Agents

### For KiloCode (assuming MCP integration)
1. **Set up RAG retrieval function**:
   - Create an MCP server or tool that queries Qdrant.
   - Example MCP tool:
     ```python
     # In your MCP server
     @tool
     def retrieve_neovim_docs(query: str) -> str:
         query_embedding = model.encode([query])[0]  # Use same model
         results = client.search(
             collection_name='neovim_docs',
             query_vector=query_embedding.tolist(),
             limit=5
         )
         context = '\n'.join([hit.payload['text'] for hit in results])
         return context
     ```

2. **Integrate with KiloCode**:
   - Add the MCP server to KiloCode's configuration (e.g., in `.kilocode/mcp.json`).
   - In prompts or modes, instruct KiloCode to use the retrieval tool for Neovim-related queries.

### For Other Agents (e.g., LangChain-based)
1. **Set up retriever**:
   ```python
   from langchain.vectorstores import Qdrant
   from langchain.embeddings import SentenceTransformerEmbeddings

   embeddings = SentenceTransformerEmbeddings(model_name='all-MiniLM-L6-v2')
   vectorstore = Qdrant(client, collection_name='neovim_docs', embeddings=embeddings)
   retriever = vectorstore.as_retriever(search_kwargs={'k': 5})
   ```

2. **Create RAG chain**:
   ```python
   from langchain.chains import RetrievalQA
   from langchain.llms import OpenAI

   llm = OpenAI()
   qa_chain = RetrievalQA.from_chain_type(llm=llm, retriever=retriever)
   ```

3. **Query**:
   ```python
   result = qa_chain.run("How do I create a Neovim plugin?")
   print(result)
   ```

### Notes
- For KiloCode, ensure the MCP server is connected and the tool is available in relevant modes.
- Test retrieval quality by querying known facts from the docs.
- Monitor performance; adjust chunk size, embedding model, or retrieval parameters as needed.