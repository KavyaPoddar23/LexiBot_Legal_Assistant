import fitz
import faiss
import numpy as np
from models.embeddings import get_embeddings
from config.config import CHUNK_SIZE, CHUNK_OVERLAP


def extract_text_from_pdf(pdf_file):
    try:
        text = ""
        pdf_file.seek(0)
        pdf_bytes = pdf_file.read()
        if not pdf_bytes:
            return ""
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        for page in doc:
            text += page.get_text()
        doc.close()
        if not text.strip():
            return ""
        return text
    except Exception as e:
        print(f"Error reading PDF: {str(e)}")
        return ""


def chunk_text(text):
    try:
        chunks = []
        start = 0
        while start < len(text):
            end = start + CHUNK_SIZE
            chunk = text[start:end]
            if chunk.strip():
                chunks.append(chunk)
            start += CHUNK_SIZE - CHUNK_OVERLAP
        return chunks
    except Exception as e:
        print(f"Error chunking text: {str(e)}")
        return []


def build_vector_store(chunks):
    try:
        embeddings = get_embeddings(chunks)
        if embeddings is None:
            return None, None

        dimension = embeddings.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(np.array(embeddings, dtype=np.float32))
        return index, chunks
    except Exception as e:
        print(f"Error building vector store: {str(e)}")
        return None, None


def retrieve_relevant_chunks(query, index, chunks, top_k=3):
    try:
        query_embedding = get_embeddings([query])
        if query_embedding is None:
            return []

        query_vector = np.array(query_embedding, dtype=np.float32)
        distances, indices = index.search(query_vector, top_k)

        results = []
        for i in indices[0]:
            if i < len(chunks):
                results.append(chunks[i])
        return results
    except Exception as e:
        print(f"Error retrieving chunks: {str(e)}")
        return []


def process_document(pdf_file):
    try:
        text = extract_text_from_pdf(pdf_file)
        if not text:
            return None, None, "Could not extract text from the document."

        chunks = chunk_text(text)
        if not chunks:
            return None, None, "Could not split document into chunks."

        index, chunks = build_vector_store(chunks)
        if index is None:
            return None, None, "Could not build vector store."

        return index, chunks, None
    except Exception as e:
        return None, None, f"Error processing document: {str(e)}"