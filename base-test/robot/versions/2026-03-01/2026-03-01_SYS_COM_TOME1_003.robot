*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME1_003
...    @requirements: ${exigences_cas_1}, SSS_TOME1_REQ_093, SSS_TOME1_REQ_087, SSS_TOME1_REQ_109,
...    ${exigences_cas_4}, SSS_TOME1_REQ_010, SSS_TOME1_REQ_047, SSS_TOME1_REQ_070,
...    SSS_TOME1_REQ_062, SSS_TOME1_REQ_096, SSS_TOME1_REQ_011, SSS_TOME1_REQ_023,
...    ${exigences_cas_11}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME1_REQ_087
${exigences_cas_2}    SSS_TOME1_REQ_093, SSS_TOME1_REQ_087
${exigences_cas_4}    SSS_TOME1_REQ_084
${base_cas_11}    SSS_TOME1_REQ_062
${exigences_cas_11}    ${base_cas_11}

*** Test Cases ***
Provoquer le cas dégradé 1
    Rejouer la séquence opérateur    requirements=${exigences_cas_1}    mode=nominal

Lancer le scénario nominal 2
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_2}

Contrôler les journaux 3
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux
    Rejouer la séquence opérateur    requirements=SSS_TOME1_REQ_109

Lancer le scénario nominal 4
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_4}

Rejouer la séquence opérateur 5
    Couper puis rétablir la liaison    requirements=SSS_TOME1_REQ_010
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Rejouer la séquence opérateur 6
    Contrôler les journaux    requirements=SSS_TOME1_REQ_047
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 7
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME1_REQ_070, SSS_TOME1_REQ_062, SSS_TOME1_REQ_096    mode=nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 8
    Couper puis rétablir la liaison    requirements=SSS_TOME1_REQ_011
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Couper puis rétablir la liaison 9
    Couper puis rétablir la liaison
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME1_REQ_096

Vérifier l'affichage de l'IHM 10
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME1_REQ_023
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 11
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    requirements=${exigences_cas_11}
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
