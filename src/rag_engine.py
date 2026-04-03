import chromadb
from langchain_huggingface import HuggingFaceEmbeddings
import os
import uuid

class RAGEngine:
    """
    Component 5 / Custom Integrations: Vector Retrieval-Augmented Data Pipeline.
    Runs 100% locally mapping candidate text to Semantic Coordinate Spaces.
    """
    def __init__(self, db_path="data/chroma_db", collection_name="applicants"):
        # Setup local Persistent Vector Database
        self.client = chromadb.PersistentClient(path=db_path)
        
        # Load local HuggingFace embedding model (No OpenAI required!)
        self.embedding_function = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Clear/Load memory collection
        try:
            self.client.delete_collection(name=collection_name)
        except Exception:
            pass
            
        self.collection = self.client.create_collection(name=collection_name)

    def ingest_dataframe(self, df):
        """
        Takes the ranked candidate DataFrame, embeds the Name, Skills, and Answers,
        and fires it into ChromaDB as vector coordinates.
        """
        if df.empty:
            return

        documents = []
        metadatas = []
        ids = []

        # Iterate securely to collect data payloads
        for i, row in df.iterrows():
            name = str(row.get('Name', f"Candidate_{i}"))
            ans = str(row.get('Technical_Answer', ""))
            tier = str(row.get('Tier', "Unknown"))
            score = str(row.get('Final_Score', "0"))
            
            # Form conversational chunk
            doc_text = f"Candidate Profile. Name: {name}. System Tier Assignment: {tier}. Technical Answer text: {ans}"
            
            documents.append(doc_text)
            metadatas.append({"name": name, "tier": tier, "score": score})
            ids.append(str(uuid.uuid4()))

        # Convert raw text to dense embeddings locally
        embeddings = self.embedding_function.embed_documents(documents)
        
        # Ingest to ChromaDB
        self.collection.add(
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
            ids=ids
        )

    def interrogate_database(self, query, top_k=3):
        """
        The "R" in RAG. Converts your query into an embedding, performs Distance Cosine
        Matrix search across the entire candidate pool, and returns the top human matches.
        """
        if self.collection.count() == 0:
            return "Knowledge base is currently empty. Please process a CSV array first."
            
        # Convert query to coordinate point
        query_embedding = self.embedding_function.embed_query(query)
        
        # Execute Semantic Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # Because we don't have an OpenAI key hooked up to perform the LLM "Generation" step natively, 
        # we bypass the Generative API and output the RAW Context Retrieval directly to the interface.
        retrieved_texts = results['documents'][0]
        retrieved_metadata = results['metadatas'][0]
        
        response = f"Simulated Generative Output: Identified top {top_k} matching candidates based on Semantic Relevance to '{query}':\n\n"
        for i in range(len(retrieved_texts)):
            response += f"[{i+1}] Name: {retrieved_metadata[i]['name']} | Tier: {retrieved_metadata[i]['tier']}\nContext: {retrieved_texts[i]}\n---\n"
            
        return response
