*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME3_004
...    @author: J. Martin
...    @writingStatus: relu
...    @requirements: SSS_TOME3_REQ_102, SSS_TOME3_REQ_078, SSS_TOME3_REQ_061, SSS_TOME3_REQ_081,
...    SSS_TOME3_REQ_090, SSS_TOME3_REQ_114, SSS_TOME3_REQ_128, SSS_TOME3_REQ_123,
...    SSS_TOME3_REQ_031, SSS_TOME3_REQ_024, SSS_TOME3_REQ_096, SSS_TOME3_REQ_130,
...    SSS_TOME3_REQ_074, SSS_TOME3_REQ_047, SSS_TOME3_REQ_037, SSS_TOME3_REQ_039
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME3_REQ_102,SSS_TOME3_REQ_078
${exigences_cas_5}    SSS_TOME3_REQ_090, SSS_TOME3_REQ_024

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Rejouer la séquence opérateur    requirements=${exigences_cas_1}

Lancer le scénario nominal 2
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME3_REQ_061, SSS_TOME3_REQ_081, SSS_TOME3_REQ_090    retries=3
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 3
    Rejouer la séquence opérateur    requirements=SSS_TOME3_REQ_114, SSS_TOME3_REQ_128    mode=nominal
    Couper puis rétablir la liaison

Provoquer le cas dégradé 4
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME3_REQ_123, SSS_TOME3_REQ_031    mode=nominal

Rejouer la séquence opérateur 5
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    requirements=${exigences_cas_5}
    Rejouer la séquence opérateur

Contrôler les journaux 6
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME3_REQ_096,SSS_TOME3_REQ_130,SSS_TOME3_REQ_024
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 7
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé    requirements=SSS_TOME3_REQ_074,SSS_TOME3_REQ_061    retries=3

Couper puis rétablir la liaison 8
    Lancer le scénario nominal    requirements=SSS_TOME3_REQ_047, SSS_TOME3_REQ_123    retries=3

Lancer le scénario nominal 9
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME3_REQ_037

Lancer le scénario nominal 10
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME3_REQ_039,SSS_TOME3_REQ_128
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
