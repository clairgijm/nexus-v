*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME4_004
...    @requirements: ${exigences_cas_1}, SSS_TOME4_REQ_078, SSS_TOME4_REQ_088, SSS_TOME4_REQ_112,
...    ${exigences_cas_2}, SSS_TOME4_REQ_122, SSS_TOME4_REQ_097, SSS_TOME4_REQ_079,
...    SSS_TOME4_REQ_085, SSS_TOME4_REQ_093, ${exigences_cas_5}, SSS_TOME4_REQ_094,
...    SSS_TOME4_REQ_084
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME4_REQ_093
${base_cas_2}    SSS_TOME4_REQ_112
${exigences_cas_2}    ${base_cas_2}
${exigences_cas_5}    SSS_TOME4_REQ_118,SSS_TOME4_REQ_100
${exigences_cas_6}    SSS_TOME4_REQ_094

*** Test Cases ***
Couper puis rétablir la liaison 1
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_1}, SSS_TOME4_REQ_078, SSS_TOME4_REQ_088, SSS_TOME4_REQ_112
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 2
    Provoquer le cas dégradé    requirements=${exigences_cas_2}, SSS_TOME4_REQ_088    retries=3

Lancer le scénario nominal 3
    Rejouer la séquence opérateur
    Contrôler les journaux
    ...    requirements=SSS_TOME4_REQ_122,SSS_TOME4_REQ_097

Lancer le scénario nominal 4
    Provoquer le cas dégradé
    Contrôler les journaux
    ...    requirements=SSS_TOME4_REQ_079, SSS_TOME4_REQ_085, SSS_TOME4_REQ_093

Vérifier l'affichage de l'IHM 5
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=${exigences_cas_5}, SSS_TOME4_REQ_097

Contrôler les journaux 6
    Vérifier l'affichage de l'IHM    requirements=${exigences_cas_6},SSS_TOME4_REQ_084
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
