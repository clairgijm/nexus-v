*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME8_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_4}    SSS_TOME8_REQ_050 SSS_TOME8_REQ_090 SSS_TOME8_REQ_089
${exigences_cas_5}    SSS_TOME8_REQ_130, SSS_TOME8_REQ_060, SSS_TOME8_REQ_001, SSS_TOME8_REQ_065

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME8_REQ_065 SSS_TOME8_REQ_020 SSS_TOME8_REQ_033 SSS_TOME8_REQ_017
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 2
    Documentation    @requirements: SSS_TOME8_REQ_014 SSS_TOME8_REQ_101 SSS_TOME8_REQ_022 SSS_TOME8_REQ_038 SSS_TOME8_REQ_071
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Contrôler les journaux 3
    Documentation    @requirements: SSS_TOME8_REQ_038 SSS_TOME8_REQ_035 SSS_TOME8_REQ_064
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Rejouer la séquence opérateur

Lancer le scénario nominal 4
    Documentation    @requirements: ${exigences_cas_4}
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 5
    Documentation    @requirements: ${exigences_cas_5}
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 6
    Documentation    @requirements: SSS_TOME8_REQ_071 SSS_TOME8_REQ_017 SSS_TOME8_REQ_111 SSS_TOME8_REQ_101
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
