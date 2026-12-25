*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME5_002
...    @author: C. Bernard
...    @writingStatus: validé
...    @requirements: SSS_TOME5_REQ_020, SSS_TOME5_REQ_091, SSS_TOME5_REQ_003, SSS_TOME5_REQ_044,
...    SSS_TOME5_REQ_119, SSS_TOME5_REQ_052, SSS_TOME5_REQ_021, SSS_TOME5_REQ_061,
...    ${exigences_cas_7}, SSS_TOME5_REQ_138, ${exigences_cas_9}, ${exigences_cas_11},
...    SSS_TOME5_REQ_105, SSS_TOME5_REQ_076
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME5_REQ_003
${base_cas_4}    SSS_TOME5_REQ_052
${exigences_cas_4}    ${base_cas_4}
${exigences_cas_7}    SSS_TOME5_REQ_128
${exigences_cas_9}    SSS_TOME5_REQ_071
${exigences_cas_11}    SSS_TOME5_REQ_011, SSS_TOME5_REQ_021
${exigences_cas_12}    SSS_TOME5_REQ_076
${exigences_cas_13}    SSS_TOME5_REQ_105

*** Test Cases ***
Provoquer le cas dégradé 1
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal
    ...    requirements=SSS_TOME5_REQ_020,SSS_TOME5_REQ_091

Provoquer le cas dégradé 2
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_2}, SSS_TOME5_REQ_044

Contrôler les journaux 3
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME5_REQ_044,SSS_TOME5_REQ_119
    Lancer le scénario nominal

Couper puis rétablir la liaison 4
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_4}    mode=nominal
    Lancer le scénario nominal

Lancer le scénario nominal 5
    Contrôler les journaux    ${DELAI}    requirements=SSS_TOME5_REQ_021    timeout=30
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 6
    Lancer le scénario nominal    requirements=SSS_TOME5_REQ_061
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 7
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal    requirements=${exigences_cas_7}
    Contrôler les journaux

Provoquer le cas dégradé 8
    Couper puis rétablir la liaison    requirements=SSS_TOME5_REQ_138    mode=nominal
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison    ${DELAI}

Lancer le scénario nominal 9
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=${exigences_cas_9}    timeout=30

Lancer le scénario nominal 10
    Rejouer la séquence opérateur    requirements=SSS_TOME5_REQ_119    timeout=30
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 11
    Rejouer la séquence opérateur    requirements=${exigences_cas_11},SSS_TOME5_REQ_105
    Provoquer le cas dégradé
    Provoquer le cas dégradé

Couper puis rétablir la liaison 12
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    requirements=${exigences_cas_12}

Vérifier l'affichage de l'IHM 13
    Rejouer la séquence opérateur    requirements=${exigences_cas_13}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
