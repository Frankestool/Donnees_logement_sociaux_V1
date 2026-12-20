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



########################## Scrapping Web #########################

def saisi_commune_a_arrondissement (commune:str,code_postal :str,pause =0 ) : # ,driver=driver, service=service, options=options) :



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

    nb_arrondissement = driver.find_element(By.XPATH, "//div[@id='nombreArrondissements']")
    nb_arrondissement = int(nb_arrondissement.get_attribute("textContent"))


    liste_par_type = []
    liste_part_organisme =[]
    selection_arrondissements = driver.find_elements(By.XPATH, "//select[@id='selectArr']/option")

    for n_arr in range(nb_arrondissement) :
        selection_arrondissements[n_arr].click()
        table_type_logement_presente = True
        table_organisme_logement_presente = True
        options = driver.find_element(By.XPATH, "//div[@id='nombreArrondissements']")


        try :
            table_par_type_logement =  driver.find_element(By.XPATH, f"//div[@id='tableauxOffresParCommune']/div[@id='arrondissement{n_arr}']/table[1]")
        except Exception:
            table_type_logement_presente = False

        try :
            table_par_organisme =  driver.find_element(By.XPATH, f"//div[@id='tableauxOffresParCommune']/div[@id='arrondissement{n_arr}']/table[2]")

        except Exception:
            table_organisme_logement_presente = False


        # Table par type de logement
        if table_type_logement_presente :
            table_par_type_logement_lignes =  table_par_type_logement.find_elements(By.TAG_NAME, "tr")
            table_par_type_logement_dico = {}
            for i,row in enumerate(table_par_type_logement_lignes) :



                if i == 0  :
                    col_names = row.find_elements(By.TAG_NAME, "th")
                    col_names = [name.text.replace(" ","_").strip() for name in col_names ]
                    for name in col_names+["commune","code_postal"] :
                        table_par_type_logement_dico[name] = []

                elif i != 0:
                    cases = row.find_elements(By.TAG_NAME, "td")
                    cases = [case.text for case in cases] + [commune + f" {n_arr+1}{"er" if n_arr==0 else "e"} arrondissement",str( int(code_postal) + n_arr + 1) ]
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
                    cases = [case.text for case in cases] + [commune+ f" {n_arr+1}{"er" if n_arr==0 else "e"} arrondissement", str( int(code_postal) +n_arr + 1)  ]
                    for col_name,case in zip(table_par_organisme_dico.keys(),cases) :
                        table_par_organisme_dico[col_name].append(case)

        else :
            table_par_organisme_dico = None

        sleep(pause)
        if table_par_type_logement_dico is not None :
            liste_par_type.append( pd.DataFrame (table_par_type_logement_dico))
        if table_par_organisme_dico is not None :
            liste_part_organisme.append(pd.DataFrame (table_par_organisme_dico))

    driver.quit()
    return (1,(commune, code_postal),pd.concat (liste_par_type) if len(liste_par_type) != 0  else None, pd.concat (liste_part_organisme) if len(liste_part_organisme) != 0  else None )


# Création des Dataframe
if __name__ =="__main__":
    print(saisi_commune_a_arrondissement("Paris", "75000"))
