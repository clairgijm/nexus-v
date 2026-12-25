*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME1_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME1_REQ_125 SSS_TOME1_REQ_064 SSS_TOME1_REQ_075 SSS_TOME1_REQ_042 SSS_TOME1_REQ_139 SSS_TOME1_REQ_116
    ...    @comment: cas limite
    Lancer le scénario nominal
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_TOME1_REQ_116 SSS_TOME1_REQ_119 SSS_TOME1_REQ_043 SSS_TOME1_REQ_009 SSS_TOME1_REQ_015 SSS_TOME1_REQ_064
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 3
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: cas limite
    ...    @requirements: SSS_TOME1_REQ_018 SSS_TOME1_REQ_139 SSS_TOME1_REQ_015 SSS_TOME1_REQ_104
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
