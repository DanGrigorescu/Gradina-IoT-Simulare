import random
import time
import datetime
import matplotlib.pyplot as plt
from pymongo import MongoClient
import sys 

MONGO_URI = "mongodb+srv://grigorescudanioan_db_user:Grigorescu@cluster0.3ztb0gp.mongodb.net/?retryWrites=true&w=majority"
DB_NAME = "gradina_iot"
COLLECTION_NAME = "citiri_senzori"

NUMAR_CITIRI = 100 
TEMPO_SIMULARE = 0.05 
prag_irigare = 40       
prag_temperatura_optima = 30 
timp_curent = 0

istoric_timp = []
istoric_umiditate_sol = []
istoric_irigare_actuator = []

def conecteaza_mongo():
    """ Initializeaza conexiunea la MongoDB si returneaza colectia """
    try:
        client = MongoClient(MONGO_URI)
        client.admin.command('ping')
        db = client[DB_NAME]
        colectia = db[COLLECTION_NAME]
        print(f"✅ Conexiune la MongoDB Atlas reușită. Colectia '{COLLECTION_NAME}' gata.")
        return colectia
    except Exception as e:
        print(f"❌ EROARE CRITICĂ LA CONECTAREA MONGO: {e}")
        print("Verifică: 1. Parola ('Grigorescu') este corectă? 2. Accesul IP în Atlas (Network Access).")
        sys.exit(1)

def insereaza_citire(colectia, T_Aer, U_Sol, Ploaie_St, Irigare_Act, Decizie_Sistem):
    """ Creeaza un document si il insereaza in colectie """
    document = {
        "timestamp": datetime.datetime.now(),
        "sim_time_step": timp_curent,
        "temperatura_aer_c": T_Aer,
        "umiditate_sol_procent": U_Sol,
        "status_ploaie": Ploaie_St,
        "actuator_irigare_on": Irigare_Act,
        "decizie_sistem": Decizie_Sistem
    }
    
    if colectia is not None:
        colectia.insert_one(document)

def citeste_senzori():
    """ Simulează citirea datelor de la senzori """
    temp_aer = round(random.uniform(20.0, 35.0), 2)
    umiditate_sol = random.randint(25, 75)
    ploaie_status = 1 if random.random() < 0.05 else 0 
    return temp_aer, umiditate_sol, ploaie_status

def logica_de_control(umiditate_sol, temp_aer, ploaie_status):
    """ Implementeaza logica inteligenta a sistemului """
    
    decizie_irigare = 0
    mesaj_decizie = "Conditii Optime"
    
    if umiditate_sol < prag_irigare:
        if ploaie_status == 1:
            mesaj_decizie = "Umiditate scazuta, dar PLOUA. Irigare ANULATA."
        elif temp_aer > prag_temperatura_optima:
            mesaj_decizie = f"Umiditate scazuta, dar e prea CALD ({temp_aer}°C). Irigare amanata."
        else:
            decizie_irigare = 1
            mesaj_decizie = "CONDITII OK. Irigare PORNITA."
    
    return decizie_irigare, mesaj_decizie

def ruleaza_simularea(colectia):
    global timp_curent
    
    for i in range(NUMAR_CITIRI):
        T_Aer, U_Sol, Ploaie_St = citeste_senzori()
        
        Irigare_Act, Decizie_Sistem = logica_de_control(U_Sol, T_Aer, Ploaie_St)
        
        insereaza_citire(colectia, T_Aer, U_Sol, Ploaie_St, Irigare_Act, Decizie_Sistem)

        istoric_timp.append(timp_curent)
        istoric_umiditate_sol.append(U_Sol)
        istoric_irigare_actuator.append(Irigare_Act)
        
        print(f"[{i+1}/{NUMAR_CITIRI}] U_Sol:{U_Sol}%, T_Aer:{T_Aer}°C, Ploaie:{'DA' if Ploaie_St else 'NU'} -> Decizie: {Decizie_Sistem}")
        
        timp_curent += 1
        time.sleep(TEMPO_SIMULARE)
        
    print(f"--- Simularea s-a încheiat. Au fost înregistrate {NUMAR_CITIRI} citiri. ---")

def vizualizeaza_rezultatele():
    """ Generează graficul de bază """
    plt.figure(figsize=(10, 6))
    plt.plot(istoric_timp, istoric_umiditate_sol, label='Umiditate Sol (%)', color='blue')
    plt.axhline(prag_irigare, color='red', linestyle='--', label=f'Prag Irigare ({prag_irigare}%)')
    
    irigare_moments = [t for t, act in zip(istoric_timp, istoric_irigare_actuator) if act == 1]
    umiditate_irigare = [istoric_umiditate_sol[t] for t in irigare_moments]
    plt.scatter(irigare_moments, umiditate_irigare, color='green', marker='o', s=50, zorder=5, label='Irigare Actuator PORNIT')
    
    plt.title('Simulare Sistem IoT - Umiditate și Acțiune Irigare')
    plt.xlabel('Timp Simulat (unități)')
    plt.ylabel('Umiditate Sol (%)')
    plt.grid(True, linestyle=':', alpha=0.6)
    plt.legend()
    plt.show()

if __name__ == "__main__":
    print("Începe simularea...")
    colectia_mongo = conecteaza_mongo()
    if colectia_mongo is not None: 
        ruleaza_simularea(colectia_mongo)
        vizualizeaza_rezultatele()
    else:
        print("Simularea nu a putut rula din cauza eșecului conexiunii la MongoDB.")