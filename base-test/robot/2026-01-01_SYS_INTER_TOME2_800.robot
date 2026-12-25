*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME2_800
...    @author: M. Moreau
...    @writingStatus: en cours
...    @comment: repris de la campagne V1
...    @requirements: SSS_TOME3_REQ_106, SSS_TOME3_REQ_047, SSS_TOME2_REQ_054, SSS_TOME3_REQ_113
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME2_REQ_054

*** Test Cases ***
Contrôler les journaux 1
    Provoquer le cas dégradé    requirements=SSS_TOME3_REQ_106, SSS_TOME3_REQ_047

Contrôler les journaux 2
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME3_REQ_047
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Lancer le scénario nominal 3
    Couper puis rétablir la liaison    requirements=${exigences_cas_3}    mode=nominal

Provoquer le cas dégradé 4
    Provoquer le cas dégradé    requirements=SSS_TOME3_REQ_113

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
