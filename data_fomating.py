import pandas as pd
from  pathlib import Path
from os import chdir, listdir


# Configuration path
current_file_dir_path  = Path(__file__).parent.resolve()
chdir(current_file_dir_path)

# config affichage pandas
pd.set_option("display.max_columns",6)

# Chargement données classique

fichiers_data = listdir(r'data\raw_data')

df_communes = pd.read_csv(r'data\communes-france-2026.csv',low_memory=False)

Liste_communes_non_renseignees = [pd.read_csv(f'data\\raw_data\\{nom}') for nom in fichiers_data if ('df_Communes_non_renseignes' in nom ) and ('arrondissements' not in nom)]
df_communes_non_renseignes= pd.concat(Liste_communes_non_renseignees)

Liste_logement_par_organisme= [pd.read_csv(f'data\\raw_data\\{nom}') for nom in fichiers_data if ('df_logement_par_organisme' in nom) and ('arrondissements' not in nom)]
df_logement_par_organisme = pd.concat(Liste_logement_par_organisme)

Liste_logement_par_type= [pd.read_csv(f'data\\raw_data\\{nom}') for nom in fichiers_data if ('df_logement_par_type' in nom ) and ('arrondissements' not in nom)]
df_logement_par_type=  pd.concat(Liste_logement_par_type)

# Sélection colonnes et renommage
df_communes_non_renseignes.rename(columns={"Commune":"commune"},inplace=True)

df_logement_par_type.rename(columns={"Type_de_logement":"type" ,
                             "Nombre_de_logements_dans_cette_commune_au_01/01/2025":"nb_logements_total",
                             "Nombre_de_demandes_de_logement_en_attente_dans_cette_commune_au_31/12/2025":"nb_logements_attente",
                             "Nombre_de_logements_attribués_dans_cette_commune_en_2025":"nb_logements_attribue" },
                             inplace=True)

df_logement_par_organisme.rename(columns={"Intitulé_de_l'organisme":"organisme" ,
                             "Nombre_de_logements_dans_cette_commune_au_01/01/2025":"nb_logements_total",
                             "Nombre_de_logements_attribués_dans_cette_commune_en_2025":"nb_logements_attribue" },
                             inplace=True)


df_communes = df_communes[["nom_standard","code_postal","codes_postaux","reg_code","reg_nom","dep_code","dep_nom",'zone_emploi', 'zone_emploi_nom', 'code_insee_centre_zone_emploi', 'population', 'latitude_mairie', 'longitude_mairie', 'latitude_centre', 'longitude_centre','gentile', 'url_wikipedia']]

######## Changement format departemment dans le fichier des communes : tous en type str et au format sur 5 chiffres

df_communes['code_postal'] = df_communes['code_postal'].astype(str)
df_communes.loc[df_communes["code_postal"].apply(len) == 4,["code_postal"] ] = "0" +  df_communes.loc[df_communes["code_postal"].apply(len) == 4,["code_postal"] ]

# Correction tables communes avec l'erreur sur Thièvres
df_communes.loc[(df_communes["nom_standard"] == "Thièvres") & (df_communes["dep_code"] == '80' ),["code_postal","codes_postaux"] ] = ["80560","80560"]

# Ajout de la colonne code postal aux tables
df_communes_non_renseignes = df_communes_non_renseignes.merge(how="inner",right=df_communes, left_on="commune",right_on="nom_standard")[["commune","code_postal"]]
df_logement_par_organisme= df_logement_par_organisme.merge(how="inner",right=df_communes,left_on="commune",right_on="nom_standard")[["organisme","nb_logements_total","nb_logements_attribue" ,"commune","code_postal"]]
df_logement_par_type= df_logement_par_type.merge(how="inner",right=df_communes,left_on="commune",right_on="nom_standard")[["type","nb_logements_total","nb_logements_attente","nb_logements_attribue" ,"commune","code_postal"]]

###### Retrait des communes ayant des doublons mal attribuées et des villes à arrondissements

comptage_commune = df_communes.groupby(["nom_standard"])["nom_standard"].value_counts()
communes_avec_homonymes =  list(comptage_commune[comptage_commune >1].index )
villes_a_arrondissements=["Paris","Lyon","Marseille"]
df_communes_non_renseignes = df_communes_non_renseignes[ - df_communes_non_renseignes["commune"].isin(communes_avec_homonymes + villes_a_arrondissements)]
df_logement_par_organisme = df_logement_par_organisme[ - df_logement_par_organisme["commune"].isin(communes_avec_homonymes + villes_a_arrondissements)]
df_logement_par_type = df_logement_par_type[ - df_logement_par_type["commune"].isin(communes_avec_homonymes + villes_a_arrondissements)]


# Chargement données doublons et villes a arrondissement


Liste_communes_non_renseignees_Homo = [pd.read_csv(f'data\\raw_data\\{nom}') for nom in fichiers_data if 'df_Communes_non_renseignes_liste_homonymes_&_Villes_a_arrondissements' in nom ]
df_communes_non_renseignes_Homo= pd.concat(Liste_communes_non_renseignees_Homo)

Liste_logement_par_organisme_Homo= [pd.read_csv(f'data\\raw_data\\{nom}') for nom in fichiers_data if 'df_logement_par_organisme_homonymes_&_Villes' in nom ]
df_logement_par_organisme_Homo = pd.concat(Liste_logement_par_organisme_Homo)

Liste_logement_par_type_Homo= [pd.read_csv(f'data\\raw_data\\{nom}') for nom in fichiers_data if 'df_logement_par_type_homonymes_&_Villes' in nom ]
df_logement_par_type_Homo=  pd.concat(Liste_logement_par_type_Homo)

# Sélection colonnes et renommage

df_logement_par_type_Homo.rename(columns={"Type_de_logement":"type" ,
                             "Nombre_de_logements_dans_cette_commune_au_01/01/2025":"nb_logements_total",
                             "Nombre_de_demandes_de_logement_en_attente_dans_cette_commune_au_31/12/2025":"nb_logements_attente",
                             "Nombre_de_logements_attribués_dans_cette_commune_en_2025":"nb_logements_attribue" },
                             inplace=True)

df_logement_par_organisme_Homo.rename(columns={"Intitulé_de_l'organisme":"organisme" ,
                             "Nombre_de_logements_dans_cette_commune_au_01/01/2025":"nb_logements_total",
                             "Nombre_de_logements_attribués_dans_cette_commune_en_2025":"nb_logements_attribue" },
                             inplace=True)


##### changement format des codes postaux

df_communes_non_renseignes_Homo['code_postal'] = df_communes_non_renseignes_Homo['code_postal'].astype(str)
df_communes_non_renseignes_Homo.loc[df_communes_non_renseignes_Homo["code_postal"].apply(len) == 4,["code_postal"] ] = "0" +  df_communes_non_renseignes_Homo.loc[df_communes_non_renseignes_Homo["code_postal"].apply(len) == 4,["code_postal"] ]

df_logement_par_type_Homo['code_postal'] = df_logement_par_type_Homo['code_postal'].astype(str)
df_logement_par_type_Homo.loc[df_logement_par_type_Homo["code_postal"].apply(len) == 4,["code_postal"] ] = "0" +  df_logement_par_type_Homo.loc[df_logement_par_type_Homo["code_postal"].apply(len) == 4,["code_postal"] ]

df_logement_par_organisme_Homo['code_postal'] = df_logement_par_organisme_Homo['code_postal'].astype(str)
df_logement_par_organisme_Homo.loc[df_logement_par_organisme_Homo["code_postal"].apply(len) == 4,["code_postal"] ] = "0" +  df_logement_par_organisme_Homo.loc[df_logement_par_organisme_Homo["code_postal"].apply(len) == 4,["code_postal"] ]

# Ajout données pour villes homonymes et à arrondissements

df_communes_non_renseignes = pd.concat([df_communes_non_renseignes,df_communes_non_renseignes_Homo])
df_logement_par_type = pd.concat([df_logement_par_type,df_logement_par_type_Homo])
df_logement_par_organisme = pd.concat([df_logement_par_organisme,df_logement_par_organisme_Homo])

###### Enregistrement



df_communes_non_renseignes.to_parquet( r'data\clean_df\df_communes_non_renseignes.parquet', index=False )
df_logement_par_type.to_parquet( r'data\clean_df\df_logement_par_type.parquet', index=False )
df_logement_par_organisme.to_parquet( r'data\clean_df\df_logement_par_organisme.parquet', index=False )
df_communes.to_parquet( r'data\clean_df\df_communes.parquet', index=False )