*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME8_004
...    @requirements: SSS_TOME8_REQ_101, ${exigences_cas_2}, SSS_TOME8_REQ_001, ${exigences_cas_4},
...    SSS_TOME8_REQ_033, ${exigences_cas_6}, ${exigences_cas_7}, SSS_TOME8_REQ_035,
...    SSS_TOME8_REQ_017, SSS_TOME8_REQ_038, SSS_TOME8_REQ_111, ${exigences_cas_11},
...    ${exigences_cas_12}, SSS_TOME8_REQ_020, SSS_TOME8_REQ_065, SSS_TOME8_REQ_064,
...    ${exigences_cas_15}, SSS_TOME8_REQ_130, SSS_TOME8_REQ_014, ${exigences_cas_18}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${base_cas_2}    SSS_TOME8_REQ_050
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_4}    SSS_TOME8_REQ_111
${exigences_cas_6}    SSS_TOME8_REQ_090
${exigences_cas_7}    SSS_TOME8_REQ_060,SSS_TOME8_REQ_101
${base_cas_11}    SSS_TOME8_REQ_089
${exigences_cas_11}    ${base_cas_11}
${exigences_cas_12}    SSS_TOME8_REQ_064
${exigences_cas_14}    SSS_TOME8_REQ_065,SSS_TOME8_REQ_064
${exigences_cas_15}    SSS_TOME8_REQ_071, SSS_TOME8_REQ_001, SSS_TOME8_REQ_060
${base_cas_17}    SSS_TOME8_REQ_014
${exigences_cas_17}    ${base_cas_17}
${exigences_cas_18}    SSS_TOME8_REQ_022

*** Test Cases ***
Couper puis rétablir la liaison 1
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    ...    requirements=SSS_TOME8_REQ_101

Couper puis rétablir la liaison 2
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_2}
    Provoquer le cas dégradé

Contrôler les journaux 3
    Contrôler les journaux
    ...    requirements=SSS_TOME8_REQ_001

Rejouer la séquence opérateur 4
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    requirements=${exigences_cas_4}
    Rejouer la séquence opérateur    ${DELAI}

Provoquer le cas dégradé 5
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME8_REQ_033    timeout=30

Vérifier l'affichage de l'IHM 6
    Provoquer le cas dégradé    requirements=${exigences_cas_6}

Couper puis rétablir la liaison 7
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_7}

Provoquer le cas dégradé 8
    Lancer le scénario nominal
    Rejouer la séquence opérateur    requirements=SSS_TOME8_REQ_035

Rejouer la séquence opérateur 9
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=SSS_TOME8_REQ_017    timeout=30

Contrôler les journaux 10
    Lancer le scénario nominal    requirements=SSS_TOME8_REQ_038, SSS_TOME8_REQ_111
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_11}

Vérifier l'affichage de l'IHM 12
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_12}    retries=3
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 13
    Lancer le scénario nominal    requirements=SSS_TOME8_REQ_020
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux

Couper puis rétablir la liaison 14
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_14}

Rejouer la séquence opérateur 15
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_15}
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 16
    Lancer le scénario nominal    requirements=SSS_TOME8_REQ_130
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 17
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux    ${DELAI}
    ...    requirements=${exigences_cas_17}
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 18
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_18}    mode=nominal
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
