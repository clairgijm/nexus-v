*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME3_003
...    @author: C. Bernard
...    @writingStatus: en cours
...    @requirements: SSS_TOME3_REQ_072, ${exigences_cas_2}, SSS_TOME3_REQ_024, ${exigences_cas_4},
...    SSS_TOME3_REQ_098, SSS_TOME3_REQ_059, SSS_TOME3_REQ_002, ${exigences_cas_7},
...    SSS_TOME3_REQ_096, SSS_TOME3_REQ_033, SSS_TOME3_REQ_111, SSS_TOME3_REQ_018,
...    SSS_TOME3_REQ_104, SSS_TOME3_REQ_023, SSS_TOME3_REQ_107, SSS_TOME3_REQ_106
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME3_REQ_072
${exigences_cas_2}    SSS_TOME3_REQ_006
${exigences_cas_4}    SSS_TOME3_REQ_086,SSS_TOME3_REQ_018
${exigences_cas_6}    SSS_TOME3_REQ_059, SSS_TOME3_REQ_002
${exigences_cas_7}    SSS_TOME3_REQ_023
${exigences_cas_8}    SSS_TOME3_REQ_096
${exigences_cas_14}    SSS_TOME3_REQ_107
${exigences_cas_15}    SSS_TOME3_REQ_106

*** Test Cases ***
Lancer le scénario nominal 1
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_1}    timeout=30

Couper puis rétablir la liaison 2
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_2}    mode=nominal
    Contrôler les journaux

Lancer le scénario nominal 3
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME3_REQ_024
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_4}    retries=3

Couper puis rétablir la liaison 5
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME3_REQ_098    timeout=30

Couper puis rétablir la liaison 6
    Couper puis rétablir la liaison    requirements=${exigences_cas_6},SSS_TOME3_REQ_098
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 7
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_7}

Vérifier l'affichage de l'IHM 8
    Rejouer la séquence opérateur    requirements=${exigences_cas_8}    retries=3
    Couper puis rétablir la liaison

Provoquer le cas dégradé 9
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME3_REQ_002

Lancer le scénario nominal 10
    Rejouer la séquence opérateur    ${DELAI}
    ...    requirements=SSS_TOME3_REQ_033    retries=3

Rejouer la séquence opérateur 11
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME3_REQ_111

Couper puis rétablir la liaison 12
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal    requirements=SSS_TOME3_REQ_018    timeout=30
    Lancer le scénario nominal

Rejouer la séquence opérateur 13
    Couper puis rétablir la liaison    requirements=SSS_TOME3_REQ_104, SSS_TOME3_REQ_023

Lancer le scénario nominal 14
    Provoquer le cas dégradé    requirements=${exigences_cas_14}    timeout=30
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 15
    Lancer le scénario nominal
    Provoquer le cas dégradé    requirements=${exigences_cas_15}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
