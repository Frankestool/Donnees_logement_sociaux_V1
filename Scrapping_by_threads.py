import pandas as pd
from time import sleep,time, perf_counter
import concurrent
from  pathlib import Path
from os import chdir
import subprocess
from Scrapping_data_logements_sociaux import saisi_commune
import datetime

# Configuaration path
current_file_dir_path  = Path(__file__).parent.resolve()
chdir(current_file_dir_path)


# Import et formatage données
with open(r'logs\last_row.txt','r') as file_row :
    row_begining = int(file_row.read())

print(row_begining)


df_communes = pd.read_parquet (r'data\clean_df\df_communes.parquet')

comptage_commune = df_communes.groupby(["nom_standard"])["nom_standard"].value_counts()
communes_avec_homonymes =  list(comptage_commune[comptage_commune >1].index )
villes_a_arrondissements=["Paris","Lyon","Marseille"]

df_communes = df_communes.loc[df_communes["nom_standard"].isin(communes_avec_homonymes +villes_a_arrondissements), ["nom_standard", "code_postal"]]
df_communes_extract = df_communes[row_begining:]

#Création des tables
df_logement_par_type = pd.DataFrame({'Type_de_logement' :[],
        'Nombre_de_logements_dans_cette_commune_au_01/01/2025':[],
        'Nombre_de_demandes_de_logement_en_attente_dans_cette_commune_au_31/12/2025':[],
        'Nombre_de_logements_attribués_dans_cette_commune_en_2025':[],
        'commune':[],
        'code_postal':[]})

df_logement_par_organisme = pd.DataFrame({"Intitulé_de_l'organisme":[],
        'Nombre_de_logements_dans_cette_commune_au_01/01/2025':[],
        'Nombre_de_logements_attribués_dans_cette_commune_en_2025':[],
        'commune':[],
        'code_postal':[]})
df_communes_non_renseignes_liste = {"commune":[],
                                    "code_postal":[]}


# configuration variables fixes
n_threads = 16

# Récupération des requêtes avec n Threads
# Boucle sur les différents communes, ouverture de 16 onglets en parallèle

current = 0
while (current <= df_communes_extract.shape[0]) :
    begining_loop = perf_counter()
    communes,codes_postaux = [list (df_communes_extract["nom_standard"][current:current+n_threads]) ,  list (df_communes_extract["code_postal"][current:current+n_threads])]
    try :
        with concurrent.futures.ThreadPoolExecutor() as executor :
            executions  = [(executor.submit(saisi_commune, commune,code_postal),commune) for commune,code_postal in zip (communes,codes_postaux) ]
            results  = [execution[0].result() for execution in executions ]

    except Exception as e : # Différentes erreurs de sélénium qui ne sont pas blocantes après avoir relancer le script, erreurs généralement dûes au chargement de la page web
        for exec in executions :
            if exec[0].exception() is not None :
                with open(r'logs\error_logs.txt','a') as logs :
                    logs.write(f"Commune matchant l'erreur : {exec[1]} , Nom Exception : {exec[0].exception()} , Ligne de début de batch : {row_begining+current+communes.index(exec[1])} , Heure : {datetime.datetime.now()}" )

        try :
            with open(f'logs\\error_counter_{current+row_begining +communes.index(exec[1])}','r') as file :
                number_try = int(file.read())

        except FileNotFoundError :
            with open(f'logs\\error_counter_{current+row_begining +communes.index(exec[1])}','w') as file :
                file.write(str(1))
                number_try = 1
        else :
            with open(f'logs\\error_counter_{current+row_begining +communes.index(exec[1])}','w') as file :
                file.write(str(number_try+1))
        if number_try <= 2 :
            subprocess.run("py" + " Scrapping_by_threads.py", shell=True) # Je relance le script, mais pas plus de deux fois
        else : 
            quit()



    #2 ajout des requetes aux différentes tables

    for out in results :

        if out[0]== 1 :
            #print(f" {nom_compmune} ajouté")
            if out[2] is not None :
                df_logement_par_type = pd.concat([df_logement_par_type,out[2],])
            if out[3] is not None :
                df_logement_par_organisme = pd.concat([df_logement_par_organisme,out[3]])

        else :
            #print(f" {nom_compmune} sans logements")
            df_communes_non_renseignes_liste["commune"].append(out[1][0])
            df_communes_non_renseignes_liste["code_postal"].append(out[1][1])



    df_logement_par_type.to_csv(f"data\\df_logement_par_type_homonymes_&_Villes_a_arrondissements_{row_begining}_",index=False)
    df_logement_par_organisme.to_csv(f"data\\df_logement_par_organisme_homonymes_&_Villes_a_arrondissements_{row_begining}_",index=False)
    pd.DataFrame(df_communes_non_renseignes_liste).to_csv(f"data\\df_Communes_non_renseignes_liste_homonymes_&_Villes_a_arrondissements_{row_begining}_",index=False)

    # Mise à jour ligne actuelle, fin du chunck 
    current += n_threads
    with open(r'logs\last_row.txt','w') as file_row :
        file_row.write(str(row_begining+ current))

    # Informations CLI 
     
    ending_loop =perf_counter()
    #print( f"Scrapping finished in {(ending_loop - begining_loop)} seconds()")
    print( f"Fini à :  {round(((current +row_begining) / df_communes.shape[0])*100,2)} %, temps de la dernière boucle : { round(ending_loop - begining_loop,1)} second(s)"  )
    print( f"Temps restant estimé :   {round( ((df_communes[current+row_begining :].shape[0] / n_threads )*(ending_loop - begining_loop)) /3600,1)  } heure(s)")




print("Scrapping Terminé, jusqu'au bout cette fois--ci")