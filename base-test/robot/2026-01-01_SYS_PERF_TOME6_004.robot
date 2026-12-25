*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME6_004
...    @requirements: SSS_TOME6_REQ_086, SSS_TOME6_REQ_030, SSS_TOME6_REQ_069, SSS_TOME6_REQ_110,
...    SSS_TOME6_REQ_062, SSS_TOME6_REQ_040, SSS_TOME6_REQ_084, SSS_TOME6_REQ_036,
...    SSS_TOME6_REQ_047, SSS_TOME6_REQ_099, SSS_TOME6_REQ_138, SSS_TOME6_REQ_061,
...    SSS_TOME6_REQ_014, SSS_TOME6_REQ_028, ${exigences_cas_6}, SSS_TOME6_REQ_091,
...    SSS_TOME6_REQ_115
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME6_REQ_084, SSS_TOME6_REQ_036, SSS_TOME6_REQ_047
${exigences_cas_6}    SSS_TOME6_REQ_037,SSS_TOME6_REQ_028,SSS_TOME6_REQ_084

*** Test Cases ***
Provoquer le cas dégradé 1
    Rejouer la séquence opérateur    requirements=SSS_TOME6_REQ_086, SSS_TOME6_REQ_030, SSS_TOME6_REQ_069

Provoquer le cas dégradé 2
    Couper puis rétablir la liaison    requirements=SSS_TOME6_REQ_110,SSS_TOME6_REQ_062,SSS_TOME6_REQ_040    timeout=30
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 3
    Couper puis rétablir la liaison    requirements=${exigences_cas_3}
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME6_REQ_099, SSS_TOME6_REQ_138, SSS_TOME6_REQ_040, SSS_TOME6_REQ_036
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 5
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME6_REQ_061,SSS_TOME6_REQ_014,SSS_TOME6_REQ_028    timeout=30
    Vérifier l'affichage de l'IHM

Contrôler les journaux 6
    Rejouer la séquence opérateur    requirements=${exigences_cas_6}, SSS_TOME6_REQ_014
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 7
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME6_REQ_091, SSS_TOME6_REQ_115

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
