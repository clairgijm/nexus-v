#   /\_/\       /\___/\    -----------------------------------------------
#  ( o.o )     ( =^.^= )   S i m o n e   &   M a r c e l   S O F T W A R E
#   > ^ <       >  ^  <    -----------------------------------------------
#  /     \     /       \
# (  | |  )   (  |   |  )  Copyright (c) 2026 Simone & Marcel Software.
# (__d_b__)   (___d_b___)  All rights reserved.

"""Couche « Accès aux données » de NEXUS-V : la base (nexus_db, son schéma nexus-v-schema.sql), sa configuration
(configuration, config_default.json), la liste des bases (bases), les journaux (journal), l'ouverture et les migrations
d'une base (ouverture, migrations), ses sauvegardes (sauvegardes), et l'import de chaque type de fichier dans sa table
(file_database, classeur, requirements_db, plans_db, stdhl_db, robot_db, fiches_db, faits_db, justifs_db, releves_db).
Une classe responsable de chaque table (NXV_CONC_REQ_011), seules ces classes contiennent du SQL (NXV_CONC_REQ_014).
Exigences : NXV_CONC_REQ_009, NXV_CONC_REQ_012.
"""
