*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME9_004
...    @author: J. Martin
...    @writingStatus: en cours
...    @requirements: SSS_TOME9_REQ_118, SSS_TOME9_REQ_019, SSS_TOME9_REQ_098, SSS_TOME9_REQ_013,
...    SSS_TOME9_REQ_088, SSS_TOME9_REQ_114, SSS_TOME9_REQ_034, ${exigences_cas_5},
...    SSS_TOME9_REQ_024, SSS_TOME9_REQ_010, SSS_TOME9_REQ_120, SSS_TOME9_REQ_144,
...    SSS_TOME9_REQ_092, ${exigences_cas_12}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME9_REQ_118,SSS_TOME9_REQ_019
${exigences_cas_5}    SSS_TOME9_REQ_094
${exigences_cas_7}    SSS_TOME9_REQ_010
${exigences_cas_12}    SSS_TOME9_REQ_146,SSS_TOME9_REQ_010

*** Test Cases ***
Couper puis rétablir la liaison 1
    Rejouer la séquence opérateur
    Contrôler les journaux    ${DELAI}
    ...    requirements=${exigences_cas_1}
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    requirements=SSS_TOME9_REQ_098,SSS_TOME9_REQ_013

Lancer le scénario nominal 3
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME9_REQ_088    mode=nominal

Couper puis rétablir la liaison 4
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur    requirements=SSS_TOME9_REQ_114, SSS_TOME9_REQ_019, SSS_TOME9_REQ_034
    Vérifier l'affichage de l'IHM

Contrôler les journaux 5
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    requirements=${exigences_cas_5}

Vérifier l'affichage de l'IHM 6
    Contrôler les journaux    requirements=SSS_TOME9_REQ_024
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 7
    Vérifier l'affichage de l'IHM
    ...    requirements=${exigences_cas_7}

Lancer le scénario nominal 8
    Couper puis rétablir la liaison    requirements=SSS_TOME9_REQ_120
    Provoquer le cas dégradé

Couper puis rétablir la liaison 9
    Lancer le scénario nominal    requirements=SSS_TOME9_REQ_034

Vérifier l'affichage de l'IHM 10
    Lancer le scénario nominal
    Lancer le scénario nominal
    ...    requirements=SSS_TOME9_REQ_144, SSS_TOME9_REQ_088    retries=3
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 11
    Provoquer le cas dégradé    requirements=SSS_TOME9_REQ_092
    Contrôler les journaux
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 12
    Lancer le scénario nominal
    Contrôler les journaux
    Provoquer le cas dégradé    ${DELAI}    requirements=${exigences_cas_12}    mode=nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
