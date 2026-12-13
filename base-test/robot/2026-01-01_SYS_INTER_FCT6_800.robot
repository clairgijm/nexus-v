*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT6_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT7_REQ_004 SSS_FCT7_REQ_051
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_FCT7_REQ_066 SSS_FCT6_REQ_097 SSS_FCT7_REQ_004 SSS_FCT7_REQ_051
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Provoquer le cas dégradé    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT7_REQ_104
    Contrôler les journaux
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
