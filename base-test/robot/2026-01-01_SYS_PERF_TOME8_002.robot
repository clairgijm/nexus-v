*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME8_002
...    @requirements: ${exigences_cas_1}, SSS_TOME8_REQ_127, SSS_TOME8_REQ_044, SSS_TOME8_REQ_024,
...    SSS_TOME8_REQ_117, SSS_TOME8_REQ_019, SSS_TOME8_REQ_011, SSS_TOME8_REQ_049,
...    SSS_TOME8_REQ_050, ${exigences_cas_7}, SSS_TOME8_REQ_118
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME8_REQ_015
${exigences_cas_6}    SSS_TOME8_REQ_049
${exigences_cas_7}    SSS_TOME8_REQ_056

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Provoquer le cas dégradé    requirements=${exigences_cas_1},SSS_TOME8_REQ_127
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=SSS_TOME8_REQ_044,SSS_TOME8_REQ_024
    Vérifier l'affichage de l'IHM

Contrôler les journaux 3
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    requirements=SSS_TOME8_REQ_117

Lancer le scénario nominal 4
    Rejouer la séquence opérateur    requirements=SSS_TOME8_REQ_019

Rejouer la séquence opérateur 5
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=SSS_TOME8_REQ_011, SSS_TOME8_REQ_127    retries=3
    Contrôler les journaux

Vérifier l'affichage de l'IHM 6
    Lancer le scénario nominal    requirements=${exigences_cas_6}, SSS_TOME8_REQ_050

Rejouer la séquence opérateur 7
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_7}

Contrôler les journaux 8
    Contrôler les journaux
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=SSS_TOME8_REQ_118    timeout=30

Rejouer la séquence opérateur 9
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    ...    requirements=SSS_TOME8_REQ_050, SSS_TOME8_REQ_049

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
