*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME6_002
...    @requirements: SSS_TOME6_REQ_086, ${exigences_cas_2}, SSS_TOME6_REQ_031, SSS_TOME6_REQ_101,
...    SSS_TOME6_REQ_037, SSS_TOME6_REQ_072, ${exigences_cas_6}, SSS_TOME6_REQ_046,
...    SSS_TOME6_REQ_119, SSS_TOME6_REQ_011, SSS_TOME6_REQ_001
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME6_REQ_128
${exigences_cas_4}    SSS_TOME6_REQ_037
${base_cas_6}    SSS_TOME6_REQ_001
${exigences_cas_6}    ${base_cas_6}
${base_cas_9}    SSS_TOME6_REQ_011
${exigences_cas_9}    ${base_cas_9}

*** Test Cases ***
Couper puis rétablir la liaison 1
    Couper puis rétablir la liaison    requirements=SSS_TOME6_REQ_086
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 2
    Rejouer la séquence opérateur    requirements=${exigences_cas_2}    timeout=30

Provoquer le cas dégradé 3
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    ...    requirements=SSS_TOME6_REQ_031,SSS_TOME6_REQ_101
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 4
    Rejouer la séquence opérateur    requirements=${exigences_cas_4}

Vérifier l'affichage de l'IHM 5
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=SSS_TOME6_REQ_072    retries=3
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Lancer le scénario nominal    ${DELAI}    requirements=${exigences_cas_6}

Provoquer le cas dégradé 7
    Couper puis rétablir la liaison    requirements=SSS_TOME6_REQ_046    mode=nominal

Lancer le scénario nominal 8
    Provoquer le cas dégradé    ${DELAI}    requirements=SSS_TOME6_REQ_119,SSS_TOME6_REQ_037

Rejouer la séquence opérateur 9
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_9}, SSS_TOME6_REQ_001

Couper puis rétablir la liaison 10
    Rejouer la séquence opérateur
    ...    requirements=SSS_TOME6_REQ_101

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
