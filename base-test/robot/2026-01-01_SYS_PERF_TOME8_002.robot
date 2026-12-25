*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME8_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_TOME8_REQ_015
${base_cas_5}    SSS_TOME8_REQ_056
${exigences_cas_5}    ${base_cas_5}

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME8_REQ_019
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 2
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_2}
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @requirements: SSS_TOME8_REQ_049
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 4
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME8_REQ_127
    ...    @writingStatus: relu
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5}
    Lancer le scénario nominal

Provoquer le cas dégradé 6
    Documentation    @requirements: SSS_TOME8_REQ_044
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_TOME8_REQ_117 SSS_TOME8_REQ_056
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Contrôler les journaux 8
    Documentation    @requirements: SSS_TOME8_REQ_050 SSS_TOME8_REQ_015
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 9
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME8_REQ_118
    ...    @writingStatus: en cours
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 10
    Documentation    @requirements: SSS_TOME8_REQ_011
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 11
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME8_REQ_024 SSS_TOME8_REQ_050
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
