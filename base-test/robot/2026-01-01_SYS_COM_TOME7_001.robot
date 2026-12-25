*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME7_001
...    @author: M. Moreau
...    @writingStatus: relu
...    @requirements: ${exigences_cas_1}, SSS_TOME7_REQ_078, SSS_TOME7_REQ_097, SSS_TOME7_REQ_086,
...    SSS_TOME7_REQ_099, SSS_TOME7_REQ_036, ${exigences_cas_5}, SSS_TOME7_REQ_013,
...    ${exigences_cas_7}, ${exigences_cas_9}, SSS_TOME7_REQ_113, SSS_TOME7_REQ_045,
...    SSS_TOME7_REQ_115
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME7_REQ_044
${exigences_cas_5}    SSS_TOME7_REQ_117
${exigences_cas_6}    SSS_TOME7_REQ_013
${exigences_cas_7}    SSS_TOME7_REQ_097
${exigences_cas_8}    SSS_TOME7_REQ_036
${exigences_cas_9}    SSS_TOME7_REQ_077
${exigences_cas_11}    SSS_TOME7_REQ_045
${exigences_cas_12}    SSS_TOME7_REQ_115

*** Test Cases ***
Rejouer la séquence opérateur 1
    Lancer le scénario nominal
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_1},SSS_TOME7_REQ_078,SSS_TOME7_REQ_097

Couper puis rétablir la liaison 2
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME7_REQ_078

Provoquer le cas dégradé 3
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME7_REQ_086
    Couper puis rétablir la liaison

Lancer le scénario nominal 4
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    requirements=SSS_TOME7_REQ_099,SSS_TOME7_REQ_036

Vérifier l'affichage de l'IHM 5
    Rejouer la séquence opérateur    requirements=${exigences_cas_5}

Vérifier l'affichage de l'IHM 6
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_6}, SSS_TOME7_REQ_086    retries=3

Provoquer le cas dégradé 7
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    requirements=${exigences_cas_7}    mode=nominal

Rejouer la séquence opérateur 8
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_8}
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 9
    Lancer le scénario nominal
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}
    ...    requirements=${exigences_cas_9}

Vérifier l'affichage de l'IHM 10
    Rejouer la séquence opérateur    ${DELAI}
    ...    requirements=SSS_TOME7_REQ_113
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Lancer le scénario nominal    requirements=${exigences_cas_11}

Vérifier l'affichage de l'IHM 12
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_12}    retries=3

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
