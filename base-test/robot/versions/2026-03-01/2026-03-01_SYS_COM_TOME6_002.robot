*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME6_002
...    @requirements: SSS_TOME6_REQ_101, SSS_TOME6_REQ_072, SSS_TOME6_REQ_086, SSS_TOME6_REQ_001,
...    SSS_TOME6_REQ_031, SSS_TOME6_REQ_128, SSS_TOME6_REQ_093, SSS_TOME6_REQ_037,
...    SSS_TOME6_REQ_046, SSS_TOME6_REQ_119, SSS_TOME6_REQ_011
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${base_cas_2}    SSS_TOME6_REQ_072
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_5}    SSS_TOME6_REQ_031
${exigences_cas_7}    SSS_TOME6_REQ_093
${exigences_cas_9}    SSS_TOME6_REQ_119,SSS_TOME6_REQ_072

*** Test Cases ***
Contrôler les journaux 1
    Contrôler les journaux
    ...    requirements=SSS_TOME6_REQ_101
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Provoquer le cas dégradé    requirements=${exigences_cas_2}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 3
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME6_REQ_086
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    ${DELAI}

Rejouer la séquence opérateur 4
    Couper puis rétablir la liaison    requirements=SSS_TOME6_REQ_001    mode=nominal
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Provoquer le cas dégradé 5
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_5}
    Provoquer le cas dégradé

Rejouer la séquence opérateur 6
    Lancer le scénario nominal
    Provoquer le cas dégradé    requirements=SSS_TOME6_REQ_128
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_7}, SSS_TOME6_REQ_037    timeout=30
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 8
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME6_REQ_046
    Contrôler les journaux

Rejouer la séquence opérateur 9
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    ...    requirements=${exigences_cas_9},SSS_TOME6_REQ_031
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 10
    Rejouer la séquence opérateur    requirements=SSS_TOME6_REQ_037

Vérifier l'affichage de l'IHM 11
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME6_REQ_011
    Lancer le scénario nominal
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
