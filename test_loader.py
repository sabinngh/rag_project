from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings

def proceseaza_si_imparte_text():
    # 1. Încărcăm documentul (ce am făcut mai devreme)
    loader = TextLoader("transcript.txt", encoding="utf-8")
    documente = loader.load()
    
    # 2. Inițializăm splitter-ul de text
    # chunk_size = câte caractere să aibă o bucată (aprox. 150-200 de cuvinte)
    # chunk_overlap = câte caractere să se suprapună între două bucăți consecutive 
    # (ajută ca informația să nu fie tăiată brutal la granița dintre chunk-uri)
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100
    )
    
    # 3. Spargem documentul inițial în bucăți mai mici
    bucati_text = text_splitter.split_documents(documente)
    
    # Să vedem rezultatele experimentului
    print(f"Documentul inițial a fost spart în {len(bucati_text)} bucăți mai mici (chunks).")
    
    # Să aruncăm o privire la prima bucățică generată
    print("\n--- Exemplu: Prima bucățică de text ---")
    print(bucati_text[0].page_content)
    print("\n--- Metadatele acestei bucățele ---")
    print(bucati_text[0].metadata) # Va păstra sursa originală!


from langchain_ollama import OllamaEmbeddings

def testeaza_embeddings_ollama():
    print("Se conectează la Ollama local...")
    
    # Folosim Ollama pentru embeddings (asigură-te că ai aplicația Ollama pornită)
    embeddings_model = OllamaEmbeddings(model="bge-m3")
    
    text_engleza = "Artificial intelligence will change the world."
    text_romana = "Inteligența artificială va schimba lumea."
    
    print("Transformăm textele în vectori...")
    vector_en = embeddings_model.embed_query(text_engleza)
    vector_ro = embeddings_model.embed_query(text_romana)
    
    print("\n--- Rezultat Embeddings prin Ollama ---")
    print(f"Dimensiunea vectorului: {len(vector_en)}")
    print(f"Primele 5 numere din vectorul în engleză: {vector_en[:5]}")

if __name__ == "__main__":
    proceseaza_si_imparte_text()
    testeaza_embeddings_ollama()