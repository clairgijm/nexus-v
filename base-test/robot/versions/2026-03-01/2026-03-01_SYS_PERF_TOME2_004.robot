*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME2_004
...    @author: L. Petit
...    @writingStatus: relu
...    @requirements: SSS_TOME2_REQ_031, ${exigences_cas_2}, SSS_TOME2_REQ_045, SSS_TOME2_REQ_053,
...    SSS_TOME2_REQ_078, ${exigences_cas_5}, SSS_TOME2_REQ_012, SSS_TOME2_REQ_003,
...    SSS_TOME2_REQ_024, SSS_TOME2_REQ_017, SSS_TOME2_REQ_055, SSS_TOME2_REQ_049,
...    ${exigences_cas_11}, SSS_TOME2_REQ_052, SSS_TOME2_REQ_014
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME2_REQ_031
${exigences_cas_2}    SSS_TOME2_REQ_053
${exigences_cas_3}    SSS_TOME2_REQ_045,SSS_TOME2_REQ_053,SSS_TOME2_REQ_031
${exigences_cas_5}    SSS_TOME2_REQ_092
${exigences_cas_6}    SSS_TOME2_REQ_012
${exigences_cas_7}    SSS_TOME2_REQ_003
${exigences_cas_10}    SSS_TOME2_REQ_049,SSS_TOME2_REQ_024
${exigences_cas_11}    SSS_TOME2_REQ_017

*** Test Cases ***
Rejouer la séquence opérateur 1
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1}
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Provoquer le cas dégradé 2
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_2}    timeout=30
    Vérifier l'affichage de l'IHM    ${DELAI}

Vérifier l'affichage de l'IHM 3
    Rejouer la séquence opérateur    requirements=${exigences_cas_3}
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 4
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=SSS_TOME2_REQ_078
    Vérifier l'affichage de l'IHM

Contrôler les journaux 5
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_5}

Contrôler les journaux 6
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal
    Contrôler les journaux    requirements=${exigences_cas_6}

Provoquer le cas dégradé 7
    Rejouer la séquence opérateur
    ...    requirements=${exigences_cas_7}    mode=nominal
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 8
    Contrôler les journaux    requirements=SSS_TOME2_REQ_024, SSS_TOME2_REQ_017

Rejouer la séquence opérateur 9
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME2_REQ_055

Vérifier l'affichage de l'IHM 10
    Lancer le scénario nominal
    Lancer le scénario nominal    requirements=${exigences_cas_10}

Rejouer la séquence opérateur 11
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_11}    mode=nominal

Lancer le scénario nominal 12
    Couper puis rétablir la liaison    requirements=SSS_TOME2_REQ_052
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 13
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME2_REQ_014
    Rejouer la séquence opérateur    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
