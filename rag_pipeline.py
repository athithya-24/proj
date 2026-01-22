from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
import tempfile
import os

def process_uploaded_pdf(uploaded_file):
    if not uploaded_file:
        return None
    
    # Save to temp file to read
    with tempfile.NamedTemporaryFile(delete=False) as tmp_file:
        tmp_file.write(uploaded_file.getvalue())
        tmp_path = tmp_file.name

    loader = PyPDFLoader(tmp_path)
    documents = loader.load()
    
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    
    # Use standard embeddings (free)
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vector_store = FAISS.from_documents(chunks, embeddings)
    
    os.unlink(tmp_path) # Clean up
    return vector_store

def query_rag(vector_store, query, llm):
    if not vector_store:
        return "No documents uploaded. Please upload a PDF to ask questions."
    
    retriever = vector_store.as_retriever()
    docs = retriever.get_relevant_documents(query)
    context = "\n".join([d.page_content for d in docs])
    
    # Simple RAG Prompt
    prompt = f"Context: {context}\n\nQuestion: {query}\nAnswer based on context:"
    response = llm.invoke(prompt)
    return response.content