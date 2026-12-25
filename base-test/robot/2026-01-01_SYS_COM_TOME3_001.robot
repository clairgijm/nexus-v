*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME3_001
...    @requirements: SSS_TOME3_REQ_104, SSS_TOME3_REQ_034, ${exigences_cas_3}, SSS_TOME3_REQ_126,
...    SSS_TOME3_REQ_013, SSS_TOME3_REQ_007, SSS_TOME3_REQ_124, SSS_TOME3_REQ_035,
...    SSS_TOME3_REQ_057, SSS_TOME3_REQ_113, SSS_TOME3_REQ_038, ${exigences_cas_9},
...    SSS_TOME3_REQ_080, SSS_TOME3_REQ_053, ${exigences_cas_12}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME3_REQ_013
${exigences_cas_9}    SSS_TOME3_REQ_035
${exigences_cas_11}    SSS_TOME3_REQ_053
${exigences_cas_12}    SSS_TOME3_REQ_057

*** Test Cases ***
Rejouer la séquence opérateur 1
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME3_REQ_104    mode=nominal

Contrôler les journaux 2
    Provoquer le cas dégradé    requirements=SSS_TOME3_REQ_034    retries=3
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 3
    Lancer le scénario nominal    requirements=${exigences_cas_3}    retries=3
    Contrôler les journaux
    Contrôler les journaux

Provoquer le cas dégradé 4
    Lancer le scénario nominal
    ...    requirements=SSS_TOME3_REQ_126, SSS_TOME3_REQ_013
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 5
    Contrôler les journaux    requirements=SSS_TOME3_REQ_007
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 6
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME3_REQ_124, SSS_TOME3_REQ_035, SSS_TOME3_REQ_057    retries=3

Lancer le scénario nominal 7
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME3_REQ_113
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 8
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME3_REQ_038,SSS_TOME3_REQ_007

Vérifier l'affichage de l'IHM 9
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_9}
    Contrôler les journaux

Rejouer la séquence opérateur 10
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    requirements=SSS_TOME3_REQ_080

Provoquer le cas dégradé 11
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_11}    timeout=30

Contrôler les journaux 12
    Lancer le scénario nominal    requirements=${exigences_cas_12}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
