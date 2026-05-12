import chromadb
from sentence_transformers import SentenceTransformer

# Create embedding model
embedding_model = SentenceTransformer(
    "all-MiniLM-L6-v2"
)

# Create ChromaDB client
client = chromadb.Client()

# Create collection
collection = client.get_or_create_collection(
    name="repair_history"
)


def add_repair_data(
    complaint,
    repair_type,
    actual_issue,
    final_cost
):

    text = f"""
    Complaint:
    {complaint}

    Repair Type:
    {repair_type}

    Actual Issue:
    {actual_issue}

    Final Cost:
    {final_cost}
    """

    embedding = embedding_model.encode(
        text
    ).tolist()

    collection.add(

        documents=[text],

        embeddings=[embedding],

        ids=[complaint]
    )



def search_similar_repairs(query):

    query_embedding = embedding_model.encode(
        query
    ).tolist()

    results = collection.query(

        query_embeddings=[query_embedding],

        n_results=3
    )

    return results