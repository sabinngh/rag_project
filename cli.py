import requests

URL_SERVER = "http://127.0.0.1:8000/query"

def ruleaza_chat_cli():
    print("======================================================")
    print("MiniRAG CLI chatbot a pornit!")
    print("Adreseara intrebari despre podcastul cu Sam Altman")
    print("Scrie 'iesire' sau 'exit' pentru a inchide chat-ul.")
    print("======================================================\n")

    while True:
        #preluare intrebare de la utilizator in terminal 
        intrebare = input("Tu: ")

        #verific daca utilizatorul vrea sa inchida aplicatia
        if intrebare.strip().lower() in ['iesire','exit']:
            print("\nLa revedere! See you next time!")
            break 

        #daca utilizatorul a apasat din greseala enter fara text, trecem mai departe
        if not intrebare.strip():
            continue

        print("Asistenul se gandeste momentan. Poate dura un minut, keep calm and wait.")
        
        try:
            #pregatim datele in format JSON, cum le cere FastAPI
            date_cerere = {"question": intrebare}
            #trimitem cererea POST catre server
            raspuns_server = requests.post(URL_SERVER, json= date_cerere)

            #verific daca serverul a raspuns cu succes (status 200):
            if raspuns_server.status_code == 200:
                date_raspuns = raspuns_server.json()

                #extragem raspunsul generat de OpenAI si sursele
                text_raspuns = date_raspuns.get("answer", "Nu am primit un raspuns valid.")
                surse = date_raspuns.get("sources", [])

                #afisam raspunsul in terminal
                print(f"\nAI: {text_raspuns}")
                print(f"Surse folosite {', '.join(set(surse))}")
                print("-"*50 + "\n")
            else:
                print(f"Eroare de server: Status {raspuns_server.status_code}\n")

        except requests.exceptions.ConnectionError:
            print("Eroare: Nu ma pot conecta la serverul FastAPI. Asigura-te ca ai rulat 'uvicorn main: app --reload' intr-un alt terminal!\n")
        except Exception as e:
            print(f"A aparut o eroare neasteptata: {e}\n")


if __name__ == "__main__":
    ruleaza_chat_cli()
