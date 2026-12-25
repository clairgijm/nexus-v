*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME1_005
...    @author: C. Bernard
...    @writingStatus: brouillon
...    @requirements: SSS_TOME1_REQ_009, SSS_TOME1_REQ_018, SSS_TOME1_REQ_015, SSS_TOME1_REQ_070,
...    SSS_TOME1_REQ_075, SSS_TOME1_REQ_125, SSS_TOME1_REQ_139, SSS_TOME1_REQ_043,
...    SSS_TOME1_REQ_104, SSS_TOME1_REQ_116, SSS_TOME1_REQ_119, SSS_TOME1_REQ_130,
...    ${exigences_cas_9}, SSS_TOME1_REQ_042, ${exigences_cas_11}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME1_REQ_070
${exigences_cas_8}    SSS_TOME1_REQ_130
${exigences_cas_9}    SSS_TOME1_REQ_139
${exigences_cas_11}    SSS_TOME1_REQ_064

*** Test Cases ***
Provoquer le cas dégradé 1
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME1_REQ_009,SSS_TOME1_REQ_018,SSS_TOME1_REQ_015
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 2
    Couper puis rétablir la liaison    requirements=${exigences_cas_2},SSS_TOME1_REQ_015,SSS_TOME1_REQ_075
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 3
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=SSS_TOME1_REQ_125, SSS_TOME1_REQ_075, SSS_TOME1_REQ_139    mode=nominal
    Contrôler les journaux

Vérifier l'affichage de l'IHM 4
    Lancer le scénario nominal    requirements=SSS_TOME1_REQ_043
    Contrôler les journaux

Couper puis rétablir la liaison 5
    Contrôler les journaux
    ...    requirements=SSS_TOME1_REQ_104

Rejouer la séquence opérateur 6
    Contrôler les journaux
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME1_REQ_116,SSS_TOME1_REQ_018    mode=nominal

Lancer le scénario nominal 7
    Couper puis rétablir la liaison    requirements=SSS_TOME1_REQ_119    mode=nominal

Couper puis rétablir la liaison 8
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    requirements=${exigences_cas_8}

Lancer le scénario nominal 9
    Lancer le scénario nominal    requirements=${exigences_cas_9}
    Vérifier l'affichage de l'IHM

Contrôler les journaux 10
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME1_REQ_042    mode=nominal
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 11
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_11}    retries=3

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
