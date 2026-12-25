*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME1_001
...    @requirements: SSS_TOME1_REQ_110, SSS_TOME1_REQ_130, SSS_TOME1_REQ_101, SSS_TOME1_REQ_030,
...    SSS_TOME1_REQ_134, SSS_TOME1_REQ_133, SSS_TOME1_REQ_056, SSS_TOME1_REQ_008,
...    SSS_TOME1_REQ_119, SSS_TOME1_REQ_003, SSS_TOME1_REQ_067, ${exigences_cas_10},
...    ${exigences_cas_12}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_4}    SSS_TOME1_REQ_134,SSS_TOME1_REQ_133
${exigences_cas_5}    SSS_TOME1_REQ_008
${exigences_cas_10}    SSS_TOME1_REQ_035
${base_cas_12}    SSS_TOME1_REQ_130
${exigences_cas_12}    ${base_cas_12}

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME1_REQ_110,SSS_TOME1_REQ_130
    Provoquer le cas dégradé

Couper puis rétablir la liaison 2
    Lancer le scénario nominal
    ...    requirements=SSS_TOME1_REQ_101

Lancer le scénario nominal 3
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME1_REQ_030

Vérifier l'affichage de l'IHM 4
    Couper puis rétablir la liaison    requirements=${exigences_cas_4},SSS_TOME1_REQ_056

Vérifier l'affichage de l'IHM 5
    Lancer le scénario nominal    requirements=${exigences_cas_5}
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME1_REQ_119    retries=3

Rejouer la séquence opérateur 7
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME1_REQ_133
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Lancer le scénario nominal 8
    Couper puis rétablir la liaison    requirements=SSS_TOME1_REQ_003    timeout=30
    Lancer le scénario nominal

Contrôler les journaux 9
    Provoquer le cas dégradé    requirements=SSS_TOME1_REQ_067    mode=nominal
    Lancer le scénario nominal

Contrôler les journaux 10
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_10}    timeout=30
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME1_REQ_056
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

Contrôler les journaux 12
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_12}, SSS_TOME1_REQ_067

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
