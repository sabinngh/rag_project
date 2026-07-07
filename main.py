from fastapi import FastAPI, Request
from pydantic import BaseModel
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_elasticsearch import ElasticsearchStore
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
import os

from dotenv import load_dotenv

# setez cheia open_ai
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

app = FastAPI()
embeddings_model = OllamaEmbeddings(model="bge-m3")
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

vector_store = ElasticsearchStore(
    es_url="http://localhost:9200",
    index_name="minirag_v1",
    embedding=embeddings_model
)

class QueryRequest(BaseModel):
    question: str

@app.post("/ingest")
def ingest_documents():
    try:
        loader = TextLoader("transcript.txt", encoding="utf-8")
        documente = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        bucati_text = text_splitter.split_documents(documente)
        ElasticsearchStore.from_documents(
            documents=bucati_text,
            embedding=embeddings_model,
            es_url="http://localhost:9200",
            index_name="minirag_v1"
        )
        return {"status": "Succes", "message": f"Documentele au fost indexate. Total: {len(bucati_text)} chunks."}
    except Exception as e:
        return {"status":"Eroare", "details":str(e)}


# cum cauta informatii in documentul dat de mine
@app.post("/cauta_podcast")
async def cauta_in_podcast_lex_fridman(request: QueryRequest):
    """
    Caută informații în transcriptul podcastului lui Lex Fridman cu Sam Altman.
    """
    try:
        intrebare = request.question
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        docs_relevante = retriever.invoke(intrebare)
        
        context = "\n\n".join([doc.page_content for doc in docs_relevante])
        
        prompt_template = ChatPromptTemplate.from_template(
            """Ești un asistent AI specializat. Răspunde la întrebarea utilizatorului folosind EXCLUSIV informațiile din contextul oferit mai jos.
Dacă nu găsești răspunsul în context, spune clar că nu știi.
Răspunde obligatoriu în limba română.

Context:
{context}

Întrebare: {question}
Răspuns:"""
        )
        
        mesaje_prompt = prompt_template.format_messages(context=context, question=intrebare)
        raspuns_ai = llm.invoke(mesaje_prompt)
        
        return {"result": raspuns_ai.content}

    except Exception as e:
        return {"error": f"Eroare la accesarea bazei de date RAG: {str(e)}"}
    


@app.post("/ingest_orwell")
def ingest_orwell_fa():
    try:
        loader = TextLoader("ferma_animalelor.txt", encoding="utf-8")
        documente = loader.load()
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=800, chunk_overlap=80)
        bucati_text = text_splitter.split_documents(documente)

        ElasticsearchStore.from_documents(
            documents=bucati_text,
            embedding = embeddings_model,
            es_url="http://localhost:9200",
            index_name="ferma_animalelor_v1"
        )
        return {"status": "Succes", "message": f"Romanul a fost indexat. Total: {len(bucati_text)} chunks."}
    except Exception as e:
        return {"status": "Eroare", "details": str(e)}
    
@app.post("/cauta_orwell")
async def cauta_in_orwell(request: QueryRequest):
    '''
    Endpoint separat care cauta exclusiv in indexul ghidului de Python.
    '''
    try:
        intrebare = request.question

        ghid_vector_store = ElasticsearchStore(
            es_url="http://localhost:9200",
            index_name="ferma_animalelor_v1",
            embedding=embeddings_model
        )

        retriever = ghid_vector_store.as_retriever(search_kwargs={"k":5})
        docs_relevante = retriever.invoke(intrebare)

        context = "\n\n".join([doc.page_content for doc in docs_relevante])

        prompt_template = ChatPromptTemplate.from_template(
            """
            Esti un asistent literar specializat pe Ferma Animalelor, George Orwell. Raspunde la intrebare folosind EXCLUSIV informatiile din contextul de mai jos.
            Daca nu gasesti raspunsul in context, spune ca noul ghid nu contine aceasta informatie.
            Raspunde obligatoriu in limba romana.

            Context:
            {context}

            Intrebare: {question}
            Raspuns: """
        )

        mesaje_prompt = prompt_template.format_messages(context=context,question=intrebare)
        raspuns_ai = llm.invoke(mesaje_prompt)
        return {"result":raspuns_ai}
    
    except Exception as e:
        return {"error": f"Eroare la accesarea indexului Ferma Animalelor: {str(e)}"}