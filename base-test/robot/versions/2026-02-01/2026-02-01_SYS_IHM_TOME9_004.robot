*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME9_004
...    @author: L. Petit
...    @writingStatus: relu
...    @requirements: ${exigences_cas_1}, SSS_TOME9_REQ_114, SSS_TOME9_REQ_034, SSS_TOME9_REQ_118,
...    SSS_TOME9_REQ_144, ${exigences_cas_6}, SSS_TOME9_REQ_088, ${exigences_cas_8},
...    SSS_TOME9_REQ_019, SSS_TOME9_REQ_094, SSS_TOME9_REQ_010, SSS_TOME9_REQ_024,
...    ${exigences_cas_13}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME9_REQ_146,SSS_TOME9_REQ_094
${exigences_cas_3}    SSS_TOME9_REQ_034
${exigences_cas_6}    SSS_TOME9_REQ_098, SSS_TOME9_REQ_019, SSS_TOME9_REQ_092
${exigences_cas_8}    SSS_TOME9_REQ_092
${exigences_cas_11}    SSS_TOME9_REQ_010,SSS_TOME9_REQ_118
${exigences_cas_13}    SSS_TOME9_REQ_120

*** Test Cases ***
Couper puis rétablir la liaison 1
    Couper puis rétablir la liaison    requirements=${exigences_cas_1}

Contrôler les journaux 2
    Provoquer le cas dégradé    requirements=SSS_TOME9_REQ_114

Contrôler les journaux 3
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_3}
    Contrôler les journaux
    Lancer le scénario nominal

Couper puis rétablir la liaison 4
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    requirements=SSS_TOME9_REQ_118

Rejouer la séquence opérateur 5
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    ...    requirements=SSS_TOME9_REQ_144    mode=nominal

Contrôler les journaux 6
    Couper puis rétablir la liaison
    Lancer le scénario nominal    requirements=${exigences_cas_6}
    Lancer le scénario nominal

Couper puis rétablir la liaison 7
    Provoquer le cas dégradé    requirements=SSS_TOME9_REQ_088    retries=3

Provoquer le cas dégradé 8
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur    requirements=${exigences_cas_8}
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 9
    Provoquer le cas dégradé    requirements=SSS_TOME9_REQ_019
    Contrôler les journaux
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 10
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME9_REQ_094    retries=3

Vérifier l'affichage de l'IHM 11
    Lancer le scénario nominal
    Lancer le scénario nominal    requirements=${exigences_cas_11}

Lancer le scénario nominal 12
    Lancer le scénario nominal
    Contrôler les journaux    requirements=SSS_TOME9_REQ_024    retries=3

Lancer le scénario nominal 13
    Contrôler les journaux    ${DELAI}    requirements=${exigences_cas_13}
    Provoquer le cas dégradé
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
