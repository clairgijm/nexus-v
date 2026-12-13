*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT1_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: SSS_FCT2_REQ_016 SSS_FCT1_REQ_087 SSS_FCT2_REQ_111
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 2
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT2_REQ_055 SSS_FCT1_REQ_086 SSS_FCT2_REQ_016 SSS_FCT1_REQ_087
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
