*** Settings ***
Documentation    @title: Fiche Robot du test SYS_SECU_TOME3_004
...    @author: C. Bernard
...    @writingStatus: relu
...    @comment: repris de la campagne V1
...    @requirements: SSS_TOME3_REQ_047, SSS_TOME3_REQ_081, ${exigences_cas_2}, SSS_TOME3_REQ_114,
...    SSS_TOME3_REQ_123, SSS_TOME3_REQ_037, SSS_TOME3_REQ_074, SSS_TOME3_REQ_061,
...    SSS_TOME3_REQ_090, SSS_TOME3_REQ_102, SSS_TOME3_REQ_024, SSS_TOME3_REQ_130,
...    SSS_TOME3_REQ_096, SSS_TOME3_REQ_039
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME3_REQ_078,SSS_TOME3_REQ_031,SSS_TOME3_REQ_074,SSS_TOME3_REQ_130
${exigences_cas_4}    SSS_TOME3_REQ_123
${exigences_cas_8}    SSS_TOME3_REQ_102
${exigences_cas_12}    SSS_TOME3_REQ_096

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Couper puis rétablir la liaison    requirements=SSS_TOME3_REQ_047,SSS_TOME3_REQ_081    timeout=30
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 2
    Contrôler les journaux
    Rejouer la séquence opérateur    ${DELAI}    requirements=${exigences_cas_2}    retries=3

Contrôler les journaux 3
    Lancer le scénario nominal
    Contrôler les journaux    requirements=SSS_TOME3_REQ_114    mode=nominal

Provoquer le cas dégradé 4
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_4}
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 5
    Lancer le scénario nominal
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=SSS_TOME3_REQ_037,SSS_TOME3_REQ_047    mode=nominal

Lancer le scénario nominal 6
    Contrôler les journaux
    Lancer le scénario nominal    requirements=SSS_TOME3_REQ_074, SSS_TOME3_REQ_061    timeout=30

Contrôler les journaux 7
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME3_REQ_090    mode=nominal
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 8
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=${exigences_cas_8}
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 9
    Lancer le scénario nominal    requirements=SSS_TOME3_REQ_061
    Rejouer la séquence opérateur

Lancer le scénario nominal 10
    Couper puis rétablir la liaison    requirements=SSS_TOME3_REQ_024    timeout=30

Rejouer la séquence opérateur 11
    Couper puis rétablir la liaison    requirements=SSS_TOME3_REQ_130

Contrôler les journaux 12
    Lancer le scénario nominal
    Lancer le scénario nominal    requirements=${exigences_cas_12}
    Couper puis rétablir la liaison

Contrôler les journaux 13
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME3_REQ_039

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
