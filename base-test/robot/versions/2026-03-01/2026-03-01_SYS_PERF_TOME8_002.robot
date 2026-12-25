*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME8_002
...    @requirements: ${exigences_cas_1}, SSS_TOME8_REQ_049, SSS_TOME8_REQ_024, SSS_TOME8_REQ_011,
...    SSS_TOME8_REQ_050, SSS_TOME8_REQ_019, SSS_TOME8_REQ_111, SSS_TOME8_REQ_117,
...    ${exigences_cas_5}, SSS_TOME8_REQ_044, SSS_TOME8_REQ_056, SSS_TOME8_REQ_118,
...    SSS_TOME8_REQ_015
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME8_REQ_127, SSS_TOME8_REQ_118, SSS_TOME8_REQ_049
${exigences_cas_5}    SSS_TOME8_REQ_117

*** Test Cases ***
Provoquer le cas dégradé 1
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1}

Couper puis rétablir la liaison 2
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=SSS_TOME8_REQ_049, SSS_TOME8_REQ_024

Provoquer le cas dégradé 3
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME8_REQ_011, SSS_TOME8_REQ_050

Contrôler les journaux 4
    Lancer le scénario nominal
    Rejouer la séquence opérateur    requirements=SSS_TOME8_REQ_019, SSS_TOME8_REQ_111, SSS_TOME8_REQ_050, SSS_TOME8_REQ_117    timeout=30

Contrôler les journaux 5
    Contrôler les journaux    requirements=${exigences_cas_5},SSS_TOME8_REQ_044

Contrôler les journaux 6
    Provoquer le cas dégradé
    Lancer le scénario nominal
    ...    requirements=SSS_TOME8_REQ_056,SSS_TOME8_REQ_118

Vérifier l'affichage de l'IHM 7
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME8_REQ_015

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
