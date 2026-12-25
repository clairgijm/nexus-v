*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME10_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME10_REQ_092
${exigences_cas_4}    SSS_TOME10_REQ_031,SSS_TOME10_REQ_021
${exigences_cas_6}    SSS_TOME10_REQ_062
${exigences_cas_7}    SSS_TOME10_REQ_013

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: ${exigences_cas_1} SSS_TOME10_REQ_106 SSS_TOME10_REQ_007 SSS_TOME10_REQ_018
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}

Rejouer la séquence opérateur 2
    Documentation    @requirements: SSS_TOME10_REQ_099 SSS_TOME10_REQ_040 SSS_TOME10_REQ_076
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_TOME10_REQ_012 SSS_TOME10_REQ_108
    ...    @author: L. Petit
    ...    @writingStatus: validé
    Rejouer la séquence opérateur
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_4}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_TOME10_REQ_095 SSS_TOME10_REQ_018 SSS_TOME10_REQ_013 SSS_TOME10_REQ_108
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 6
    Documentation    @requirements: ${exigences_cas_6} SSS_TOME10_REQ_076
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 7
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_7} SSS_TOME10_REQ_036
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Contrôler les journaux
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
