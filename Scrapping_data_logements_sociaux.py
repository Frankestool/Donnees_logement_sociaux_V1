from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import pandas as pd
from time import sleep,time, perf_counter
from threading import Thread
from  pathlib import Path
from os import chdir
from Scrapping_data_logements_ville_a_arrondissement import saisi_commune_a_arrondissement

########################## Scrapping Web #########################

def saisi_commune (commune:str,code_postal :str,pause =0 ) : # ,driver=driver, service=service, options=options) :

    # Configuaration path
    current_file_dir_path  = Path(__file__).parent.resolve()
    chdir(current_file_dir_path)
    # Import données

    #df_communes = pd.read_csv(r'data\communes-france-2026.csv',low_memory=False)

    # Configuration Selenium
    options = Options()
    options.add_argument("--headless") # ne pas afficher la navigation dans le navigateur
    service = Service(executable_path=r'.\geckodriver.exe')
    driver = webdriver.Firefox(service=service, options=options)

    driver.get("https://www.demande-logement-social.gouv.fr/index")
    navlink = driver.find_element(By.CSS_SELECTOR, "#nav5 .anchor-rgaa-underline")
    navlink.click()



    searchbar= driver.find_element(By.ID, "unique-localiteSearch0")
    searchbar.clear()
    searchbar.send_keys(commune)


    try :
        wait = WebDriverWait(driver, 2).until(
            EC.presence_of_element_located((By.XPATH, "//ul[@id='autocomplete-default__listbox']/li[2]"))
        )
    except  Exception :
        #print("""problème lors du chargement de la sélection de la commune,
    #Choisissez un temps plus élevé pour le wait ou vérifiez l'orthographe""")
        driver.quit()
        sleep(pause)
        return (0, (commune, code_postal))


    options = driver.find_elements(By.XPATH, "//ul[@id='autocomplete-default__listbox']/li")
    #print(options[1].text)
    options = [option for option in options if (option.text.split("\n")[0].strip().lower() ==commune.lower()) and (option.text.split("\n")[1].strip()== code_postal)] #and (option.text.split("\n")[1].strip() ) ]
    if len(options)==0 :
        #print(f"La commune : {commune} ne figure pas dans les données, vérifiez l'orthographe")
        driver.quit()
        sleep(pause)
        return (0, (commune, code_postal))

    option =options[0]
    option.click()
    button_recherche = driver.find_element(By.XPATH, "//button[@id='actionSuivantRechercheCommune']")
    button_recherche.click()
    try :
        driver.find_element(By.XPATH, "//div[@id='tableauxOffresParCommune']/table")
    except  Exception :
        #print("Il n'existe pas de logements sociaux sur le territoire de cette commune.")
        driver.quit()
        sleep(pause)
        if commune.lower() in ["marseille","paris","lyon"]: # on vérifie que ce n'est pas une commune à arrondissement ce qui expliquerait l'erreur
            return saisi_commune_a_arrondissement(commune=commune,code_postal=code_postal)

        else :
            return (0, (commune, code_postal))


    table_type_logement_presente = True
    table_organisme_logement_presente = True

    try :
        table_par_type_logement =  driver.find_element(By.XPATH, "//div[@id='tableauxOffresParCommune']/table[1]")
    except :
        table_type_logement_presente = False
    try :
        table_par_organisme =  driver.find_element(By.XPATH, "//div[@id='tableauxOffresParCommune']/table[2]")
    except :
        table_organisme_logement_presente = False


    # Table par type de logement
    if table_type_logement_presente :
        table_par_type_logement_lignes =  table_par_type_logement.find_elements(By.TAG_NAME, "tr")
        table_par_type_logement_dico = {}
        for i,row in enumerate(table_par_type_logement_lignes) :



            if i == 0: # première ligne contenant les noms des colonnes 
                col_names = row.find_elements(By.TAG_NAME, "th")
                col_names = [name.text.replace(" ","_").strip() for name in col_names ]
                for name in col_names+["commune","code_postal"] :
                    table_par_type_logement_dico[name] = []

            elif i != 0:
                cases = row.find_elements(By.TAG_NAME, "td")
                cases = [case.text for case in cases] + [commune,code_postal]
                for col_name,case in zip(table_par_type_logement_dico.keys(),cases) :
                    table_par_type_logement_dico[col_name].append(case)
    else :
        table_par_type_logement_dico =None



    if table_organisme_logement_presente :
        table_par_organisme_lignes =  table_par_organisme.find_elements(By.TAG_NAME, "tr")
        table_par_organisme_dico = {}
        for i,row in enumerate(table_par_organisme_lignes) :



            if i == 0  :
                col_names = row.find_elements(By.TAG_NAME, "th")
                col_names = [name.text.replace(" ","_").strip() for name in col_names ]
                for name in col_names +["commune","code_postal"] :
                    table_par_organisme_dico[name] = []

            elif i != 0:
                cases = row.find_elements(By.TAG_NAME, "td")
                cases = [case.text for case in cases] + [commune,code_postal]
                for col_name,case in zip(table_par_organisme_dico.keys(),cases) :
                    table_par_organisme_dico[col_name].append(case)

    else :
        table_par_organisme_dico = None

    sleep(pause)

    driver.quit()
    return (1,(commune, code_postal),pd.DataFrame (table_par_type_logement_dico) if table_par_type_logement_dico is not None else None, pd.DataFrame (table_par_organisme_dico) if table_par_organisme_dico is not None else None )

# Création des Dataframe
if __name__ =="__main__":
    print(saisi_commune("Lille","59800"))
