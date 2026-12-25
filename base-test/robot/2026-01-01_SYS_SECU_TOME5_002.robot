*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME5_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME5_REQ_091
${exigences_cas_4}    SSS_TOME5_REQ_061 SSS_TOME5_REQ_119

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_1} SSS_TOME5_REQ_128 SSS_TOME5_REQ_076 SSS_TOME5_REQ_105 SSS_TOME5_REQ_011
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Couper puis rétablir la liaison 2
    Documentation    @requirements: SSS_TOME5_REQ_052 SSS_TOME5_REQ_138 SSS_TOME5_REQ_021 SSS_TOME5_REQ_020 SSS_TOME5_REQ_105
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_TOME5_REQ_011 SSS_TOME5_REQ_003 SSS_TOME5_REQ_044 SSS_TOME5_REQ_091
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Couper puis rétablir la liaison

Lancer le scénario nominal 4
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_4} SSS_TOME5_REQ_071 SSS_TOME5_REQ_020
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
