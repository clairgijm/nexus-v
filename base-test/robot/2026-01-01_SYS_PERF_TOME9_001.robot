*** Settings ***
Documentation    @title: Fiche Robot du test SYS_PERF_TOME9_001
...    @author: P. Durand
...    @writingStatus: en cours
...    @requirements: ${exigences_cas_1}, SSS_TOME9_REQ_038, SSS_TOME9_REQ_025, ${exigences_cas_4},
...    SSS_TOME9_REQ_109, SSS_TOME9_REQ_054, ${exigences_cas_7}, SSS_TOME9_REQ_120,
...    ${exigences_cas_9}, SSS_TOME9_REQ_061, SSS_TOME9_REQ_102, SSS_TOME9_REQ_068,
...    SSS_TOME9_REQ_036, SSS_TOME9_REQ_045, SSS_TOME9_REQ_137
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME9_REQ_126
${base_cas_2}    SSS_TOME9_REQ_038
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_4}    SSS_TOME9_REQ_135
${exigences_cas_5}    SSS_TOME9_REQ_109
${exigences_cas_7}    SSS_TOME9_REQ_144
${exigences_cas_9}    SSS_TOME9_REQ_146, SSS_TOME9_REQ_045, SSS_TOME9_REQ_135
${exigences_cas_11}    SSS_TOME9_REQ_102
${exigences_cas_13}    SSS_TOME9_REQ_036

*** Test Cases ***
Provoquer le cas dégradé 1
    Contrôler les journaux
    Provoquer le cas dégradé    requirements=${exigences_cas_1}

Contrôler les journaux 2
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_2}

Couper puis rétablir la liaison 3
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME9_REQ_025    timeout=30

Rejouer la séquence opérateur 4
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=${exigences_cas_4}
    Contrôler les journaux

Couper puis rétablir la liaison 5
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_5}

Couper puis rétablir la liaison 6
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=SSS_TOME9_REQ_054, SSS_TOME9_REQ_109    timeout=30

Contrôler les journaux 7
    Lancer le scénario nominal    requirements=${exigences_cas_7}
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 8
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME9_REQ_120
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 9
    Couper puis rétablir la liaison
    Contrôler les journaux
    Rejouer la séquence opérateur
    ...    requirements=${exigences_cas_9}

Lancer le scénario nominal 10
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME9_REQ_061

Rejouer la séquence opérateur 11
    Rejouer la séquence opérateur    requirements=${exigences_cas_11}    timeout=30
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 12
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison    requirements=SSS_TOME9_REQ_068

Rejouer la séquence opérateur 13
    Contrôler les journaux
    Provoquer le cas dégradé
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_13}    mode=nominal

Lancer le scénario nominal 14
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME9_REQ_045, SSS_TOME9_REQ_061    mode=nominal

Provoquer le cas dégradé 15
    Rejouer la séquence opérateur    ${DELAI}
    ...    requirements=SSS_TOME9_REQ_137
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
