*** Settings ***
Documentation    @title: Fiche Robot du test SYS_IHM_TOME6_003
...    @requirements: SSS_TOME6_REQ_060, SSS_TOME6_REQ_006, ${exigences_cas_3}, SSS_TOME6_REQ_070,
...    SSS_TOME6_REQ_118, SSS_TOME6_REQ_002, SSS_TOME6_REQ_027, SSS_TOME6_REQ_098,
...    SSS_TOME6_REQ_097, SSS_TOME6_REQ_013, SSS_TOME6_REQ_100, SSS_TOME6_REQ_138
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME6_REQ_006
${exigences_cas_3}    SSS_TOME6_REQ_093
${exigences_cas_9}    SSS_TOME6_REQ_002
${exigences_cas_12}    SSS_TOME6_REQ_098

*** Test Cases ***
Couper puis rétablir la liaison 1
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME6_REQ_060    retries=3

Rejouer la séquence opérateur 2
    Rejouer la séquence opérateur    requirements=${exigences_cas_2}    retries=3
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 3
    Contrôler les journaux
    Rejouer la séquence opérateur    requirements=${exigences_cas_3}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 4
    Provoquer le cas dégradé    requirements=SSS_TOME6_REQ_070

Couper puis rétablir la liaison 5
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM
    ...    requirements=SSS_TOME6_REQ_118, SSS_TOME6_REQ_002

Provoquer le cas dégradé 6
    Vérifier l'affichage de l'IHM    ${DELAI}
    ...    requirements=SSS_TOME6_REQ_027,SSS_TOME6_REQ_098

Provoquer le cas dégradé 7
    Couper puis rétablir la liaison
    Provoquer le cas dégradé    requirements=SSS_TOME6_REQ_097,SSS_TOME6_REQ_013    timeout=30

Lancer le scénario nominal 8
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME6_REQ_100
    Lancer le scénario nominal

Rejouer la séquence opérateur 9
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal    requirements=${exigences_cas_9}, SSS_TOME6_REQ_070    mode=nominal
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 10
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME6_REQ_138

Couper puis rétablir la liaison 11
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME6_REQ_013    retries=3
    Couper puis rétablir la liaison

Contrôler les journaux 12
    Lancer le scénario nominal    requirements=${exigences_cas_12}
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
