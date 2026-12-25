*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME3_001
...    @requirements: SSS_TOME3_REQ_104, SSS_TOME3_REQ_053, SSS_TOME3_REQ_034, SSS_TOME3_REQ_124,
...    SSS_TOME3_REQ_113, SSS_TOME3_REQ_128, SSS_TOME3_REQ_038, SSS_TOME3_REQ_035,
...    SSS_TOME3_REQ_057, SSS_TOME3_REQ_080, SSS_TOME3_REQ_007, SSS_TOME3_REQ_013,
...    SSS_TOME3_REQ_126
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME3_REQ_124, SSS_TOME3_REQ_038
${exigences_cas_6}    SSS_TOME3_REQ_007
${base_cas_7}    SSS_TOME3_REQ_126
${exigences_cas_7}    ${base_cas_7}, SSS_TOME3_REQ_013

*** Test Cases ***
Couper puis rétablir la liaison 1
    Contrôler les journaux    requirements=SSS_TOME3_REQ_104, SSS_TOME3_REQ_053, SSS_TOME3_REQ_034, SSS_TOME3_REQ_124    retries=3

Couper puis rétablir la liaison 2
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME3_REQ_113, SSS_TOME3_REQ_128

Lancer le scénario nominal 3
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison    requirements=${exigences_cas_3}, SSS_TOME3_REQ_113
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 4
    Contrôler les journaux    requirements=SSS_TOME3_REQ_035,SSS_TOME3_REQ_057

Rejouer la séquence opérateur 5
    Provoquer le cas dégradé
    Rejouer la séquence opérateur    requirements=SSS_TOME3_REQ_080, SSS_TOME3_REQ_034

Vérifier l'affichage de l'IHM 6
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    ...    requirements=${exigences_cas_6},SSS_TOME3_REQ_013
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 7
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal
    ...    requirements=${exigences_cas_7}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
