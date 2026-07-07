import os
import requests
from agno.agent import Agent
from agno.os import AgentOS
from agno.models.openai import OpenAIChat
from dotenv import load_dotenv

# setez cheia open_ai
load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

# definesc functia pe care agentul o va folosi ca tool
def cauta_in_podcast_lex_fridman(intrebare: str) -> str:
    """
    Caută informații în transcriptul podcastului lui Lex Fridman cu Sam Altman.
    Folosește această unealtă ori de câte ori utilizatorul pune întrebări despre OpenAI, 
    GPT-5, Sora, demiterea lui Sam Altman, Elon Musk sau viitorul AGI.
    
    :param intrebare: Întrebarea sau cuvintele cheie transmise de utilizator pentru căutare.
    """
    try:
        # trimit cererea catre server local din main.py
        response = requests.post(
            "http://localhost:8000/cauta_podcast", 
            json={"question": intrebare}
        )
        data = response.json()
        if "result" in data:
            return data["result"]
        return data.get("error", "Eroare necunoscută")
    except Exception as e:
        return f"Nu s-a putut contacta baza de date: {str(e)}"

def cauta_in_orwell(intrebare: str) -> str:
    '''
    Cauta informatii in romanul Ferma Animalelor de George Orwell. 
    Foloseste aceasta unealta EXCLUSIV cand utilizatorul pune intrebari despre actiunea romanului Ferma Animalelor. 
    Nu vei putea raspunde prin aceasta unealta atunci cand esti intrebat despre critica literara, legata de Ferma Animalelor.
    '''

    try:
        response= requests.post("http://localhost:8000/cauta_orwell", json={"question": intrebare})
        data = response.json()
        if "result" in data:
            return data["result"]
        return data.get("error","Eroare necunoscuta")
    except Exception as e:
        return f"Nu s-a putut contacta baza de date a romanului: {str(e)}"

# Definesc Agentul Inteligent Agno
agent = Agent(
    name="MiniRAG Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[cauta_in_podcast_lex_fridman, cauta_in_orwell], 
    instructions=[
        "Esti un asistent AI inteligent si restrictiv.",
        "Analizeaza bine intrebarea utilizatorului si alege unealta potrivita:",
        "1. Daca intrebarea este despre Sam Altman, OpenAI sau podcast, foloseste 'cauta_in_podcast_lex-fridman'.",
        "2. Daca intrebarea este despre romanul sau actiunea romanului Ferma Animalelor de George Orwell, foloseste 'cauta_in_orwell.",
        "Daca nu stii sa raspunzi la intrebare pe baza uneltelor pe care le ai la dispozitie, raspunde din cunostintele tale proprii.",
        "Raspunde obligatoriu in limba romana."
    ],
    add_history_to_context=True,
    markdown=True,
)

#agent_os = AgentOS(agents=[agent])
#app = agent_os.get_app()

print("\n Agentul MiniRAG este pregătit! Scrie o întrebare și apasă Enter (sau 'exit' ca să oprești).\n")

while True:
    user_input = input("Tu: ")
    if user_input.lower() in ["exit", "quit"]:
        print("La revedere!")
        break
    
    if not user_input.strip():
        continue
        
    print("\nAgentul se gândește și caută în podcast...")
    
    agent.print_response(user_input)
    print("\n" + "-"*50 + "\n")