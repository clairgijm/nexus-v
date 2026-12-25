*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_TOME10_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME10_REQ_076 SSS_TOME10_REQ_021 SSS_TOME10_REQ_007 SSS_TOME10_REQ_031
${exigences_cas_3}    SSS_TOME10_REQ_099,SSS_TOME10_REQ_095

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_1}
    ...    @writingStatus: en cours
    Contrôler les journaux
    Rejouer la séquence opérateur

Provoquer le cas dégradé 2
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME10_REQ_036 SSS_TOME10_REQ_012 SSS_TOME10_REQ_031 SSS_TOME10_REQ_040
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison

Provoquer le cas dégradé 3
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_3}
    ...    @writingStatus: en cours
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 4
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME10_REQ_092 SSS_TOME10_REQ_106 SSS_TOME10_REQ_062
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Lancer le scénario nominal

Provoquer le cas dégradé 5
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME10_REQ_108 SSS_TOME10_REQ_013 SSS_TOME10_REQ_021
    Provoquer le cas dégradé
    Provoquer le cas dégradé
    Lancer le scénario nominal

Lancer le scénario nominal 6
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: cas limite
    ...    @requirements: SSS_TOME10_REQ_062 SSS_TOME10_REQ_040
    Rejouer la séquence opérateur
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
