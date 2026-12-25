*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME2_004
...    @author: M. Moreau
...    @writingStatus: brouillon
...    @requirements: ${exigences_cas_1}, SSS_TOME2_REQ_024, SSS_TOME2_REQ_053, SSS_TOME2_REQ_003,
...    SSS_TOME2_REQ_017, ${exigences_cas_3}, SSS_TOME2_REQ_078, SSS_TOME2_REQ_055,
...    SSS_TOME2_REQ_092, SSS_TOME2_REQ_014, ${exigences_cas_6}, ${exigences_cas_8}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME2_REQ_012
${base_cas_3}    SSS_TOME2_REQ_045
${exigences_cas_3}    ${base_cas_3}, SSS_TOME2_REQ_049
${exigences_cas_6}    SSS_TOME2_REQ_052
${exigences_cas_8}    SSS_TOME2_REQ_014

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1},SSS_TOME2_REQ_024
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    ${DELAI}

Provoquer le cas dégradé 2
    Rejouer la séquence opérateur    requirements=SSS_TOME2_REQ_053, SSS_TOME2_REQ_003, SSS_TOME2_REQ_017
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 3
    Provoquer le cas dégradé    ${DELAI}
    Provoquer le cas dégradé    requirements=${exigences_cas_3}, SSS_TOME2_REQ_078

Lancer le scénario nominal 4
    Lancer le scénario nominal    requirements=SSS_TOME2_REQ_055,SSS_TOME2_REQ_092

Lancer le scénario nominal 5
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME2_REQ_078, SSS_TOME2_REQ_014    timeout=30

Vérifier l'affichage de l'IHM 6
    Contrôler les journaux
    Provoquer le cas dégradé    requirements=${exigences_cas_6}

Rejouer la séquence opérateur 7
    Contrôler les journaux
    ...    requirements=SSS_TOME2_REQ_017, SSS_TOME2_REQ_003

Rejouer la séquence opérateur 8
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_8}    timeout=30
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
