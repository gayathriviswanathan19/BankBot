
import os
import json
import numpy as np

KNOWLEDGE_FOLDER = "knowledge_base"
VECTOR_FOLDER = "vector_db"
INDEX_FILE = os.path.join(VECTOR_FOLDER, "index.json")

EMBEDDING_MODEL = "gemini-embedding-001"


# Split document into smaller chunks
def split_text(text, chunk_size=500):

    words = text.split()
    chunks = []

    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)

    return chunks


# Generate embedding
def generate_embedding(client, text, task_type):

    response = client.models.embed_content(
        model=EMBEDDING_MODEL,
        contents=text,
        config={
            "task_type": task_type
        }
    )

    return response.embeddings[0].values


# Create document index
def build_index(client):

    os.makedirs(VECTOR_FOLDER, exist_ok=True)

    documents = []

    for filename in os.listdir(KNOWLEDGE_FOLDER):

        if not filename.endswith(".txt"):
            continue

        file_path = os.path.join(KNOWLEDGE_FOLDER, filename)

        with open(file_path, "r", encoding="utf-8") as file:
            content = file.read()

        chunks = split_text(content)

        for chunk in chunks:

            embedding = generate_embedding(
                client,
                chunk,
                "RETRIEVAL_DOCUMENT"
            )

            documents.append({
                "text": chunk,
                "source": filename,
                "embedding": embedding
            })

    with open(INDEX_FILE, "w", encoding="utf-8") as file:
        json.dump(documents, file)

    return len(documents)


# Retrieve relevant documents
def retrieve_context(client, question, top_k=3):

    if not os.path.exists(INDEX_FILE):
        return ""

    with open(INDEX_FILE, "r", encoding="utf-8") as file:
        documents = json.load(file)

    if not documents:
        return ""

    query_embedding = np.array(
        generate_embedding(
            client,
            question,
            "RETRIEVAL_QUERY"
        )
    )

    scores = []

    for document in documents:

        doc_embedding = np.array(document["embedding"])

        similarity = np.dot(
            query_embedding,
            doc_embedding
        ) / (
            np.linalg.norm(query_embedding)
            * np.linalg.norm(doc_embedding)
        )

        scores.append((similarity, document))

    scores.sort(key=lambda item: item[0], reverse=True)

    results = []

    for score, document in scores[:top_k]:

        results.append(
            f"Source: {document['source']}\n"
            f"Content: {document['text']}"
        )

    return "\n\n".join(results)
