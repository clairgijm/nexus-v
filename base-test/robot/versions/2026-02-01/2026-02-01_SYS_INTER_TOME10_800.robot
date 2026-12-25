*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME10_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME1_REQ_091, SSS_TOME1_REQ_134

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_TOME1_REQ_134 SSS_TOME1_REQ_035
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Contrôler les journaux 2
    Documentation    @requirements: SSS_TOME1_REQ_042
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Couper puis rétablir la liaison

Contrôler les journaux 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_3}
    ...    @comment: cas limite
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
