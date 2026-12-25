*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME10_004
...    @requirements: ${exigences_cas_1}, SSS_TOME10_REQ_092, SSS_TOME10_REQ_095, SSS_TOME10_REQ_099,
...    SSS_TOME10_REQ_108, SSS_TOME10_REQ_007, SSS_TOME10_REQ_106, SSS_TOME10_REQ_040,
...    SSS_TOME10_REQ_013, SSS_TOME10_REQ_031, ${exigences_cas_6}, ${exigences_cas_7},
...    SSS_TOME10_REQ_076, ${exigences_cas_8}, SSS_TOME10_REQ_062
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${base_cas_1}    SSS_TOME10_REQ_012
${exigences_cas_1}    ${base_cas_1}, SSS_TOME10_REQ_099
${exigences_cas_5}    SSS_TOME10_REQ_031
${exigences_cas_6}    SSS_TOME10_REQ_036
${exigences_cas_7}    SSS_TOME10_REQ_021
${exigences_cas_8}    SSS_TOME10_REQ_106

*** Test Cases ***
Contrôler les journaux 1
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_1}

Rejouer la séquence opérateur 2
    Lancer le scénario nominal
    Couper puis rétablir la liaison    requirements=SSS_TOME10_REQ_092,SSS_TOME10_REQ_095,SSS_TOME10_REQ_099
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 3
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME10_REQ_108, SSS_TOME10_REQ_007, SSS_TOME10_REQ_106
    Lancer le scénario nominal
    Contrôler les journaux

Provoquer le cas dégradé 4
    Provoquer le cas dégradé    requirements=SSS_TOME10_REQ_040,SSS_TOME10_REQ_013
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 5
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_5}    mode=nominal
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 6
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_6}

Contrôler les journaux 7
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    requirements=${exigences_cas_7}, SSS_TOME10_REQ_076    timeout=30

Vérifier l'affichage de l'IHM 8
    Rejouer la séquence opérateur
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_8}

Contrôler les journaux 9
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME10_REQ_062, SSS_TOME10_REQ_007

Couper puis rétablir la liaison 10
    Provoquer le cas dégradé
    Contrôler les journaux
    ...    requirements=SSS_TOME10_REQ_076

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
