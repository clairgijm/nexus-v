*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME5_002
...    @author: L. Petit
...    @writingStatus: relu
...    @comment: repris de la campagne V1
...    @requirements: ${exigences_cas_1}, SSS_TOME5_REQ_011, ${exigences_cas_3}, SSS_TOME5_REQ_076,
...    SSS_TOME5_REQ_138, SSS_TOME5_REQ_069, SSS_TOME5_REQ_021, ${exigences_cas_7},
...    ${exigences_cas_8}, SSS_TOME5_REQ_071, ${exigences_cas_10}, SSS_TOME5_REQ_044,
...    SSS_TOME5_REQ_003, SSS_TOME5_REQ_061, SSS_TOME5_REQ_091, SSS_TOME5_REQ_105,
...    SSS_TOME5_REQ_052
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME5_REQ_020
${exigences_cas_3}    SSS_TOME5_REQ_119
${exigences_cas_7}    SSS_TOME5_REQ_091
${exigences_cas_8}    SSS_TOME5_REQ_021
${exigences_cas_10}    SSS_TOME5_REQ_128
${exigences_cas_11}    SSS_TOME5_REQ_044
${exigences_cas_12}    SSS_TOME5_REQ_061,SSS_TOME5_REQ_091,SSS_TOME5_REQ_105

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_1}
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 2
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME5_REQ_011    timeout=30

Contrôler les journaux 3
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_3}

Rejouer la séquence opérateur 4
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME5_REQ_076    timeout=30

Vérifier l'affichage de l'IHM 5
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    requirements=SSS_TOME5_REQ_138
    Rejouer la séquence opérateur

Contrôler les journaux 6
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME5_REQ_069, SSS_TOME5_REQ_021    retries=3

Rejouer la séquence opérateur 7
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_7}
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 8
    Lancer le scénario nominal
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_8}

Rejouer la séquence opérateur 9
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME5_REQ_071    timeout=30
    Rejouer la séquence opérateur

Lancer le scénario nominal 10
    Provoquer le cas dégradé
    ...    requirements=${exigences_cas_10}
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 11
    Lancer le scénario nominal    requirements=${exigences_cas_11}, SSS_TOME5_REQ_003    timeout=30

Provoquer le cas dégradé 12
    Lancer le scénario nominal
    Lancer le scénario nominal    requirements=${exigences_cas_12}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 13
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME5_REQ_105

Vérifier l'affichage de l'IHM 14
    Provoquer le cas dégradé    requirements=SSS_TOME5_REQ_052

Rejouer la séquence opérateur 15
    Couper puis rétablir la liaison
    Provoquer le cas dégradé
    Provoquer le cas dégradé    requirements=SSS_TOME5_REQ_003

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
