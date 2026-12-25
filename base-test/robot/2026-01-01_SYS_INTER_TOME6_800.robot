*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME6_800
...    @author: L. Petit
...    @writingStatus: brouillon
...    @requirements: SSS_TOME7_REQ_061, SSS_TOME7_REQ_013, SSS_TOME6_REQ_012, SSS_TOME6_REQ_099,
...    SSS_TOME7_REQ_086
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME7_REQ_061
${exigences_cas_5}    SSS_TOME7_REQ_086

*** Test Cases ***
Lancer le scénario nominal 1
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=${exigences_cas_1}

Rejouer la séquence opérateur 2
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME7_REQ_013, SSS_TOME7_REQ_061    retries=3

Couper puis rétablir la liaison 3
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME6_REQ_012
    Vérifier l'affichage de l'IHM

Contrôler les journaux 4
    Lancer le scénario nominal
    ...    requirements=SSS_TOME6_REQ_099    retries=3
    Lancer le scénario nominal    ${DELAI}

Provoquer le cas dégradé 5
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_5}, SSS_TOME7_REQ_013

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
