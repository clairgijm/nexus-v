*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME3_800
...    @requirements: SSS_TOME4_REQ_025, SSS_TOME4_REQ_061, SSS_TOME4_REQ_088, ${exigences_cas_4}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_4}    SSS_TOME3_REQ_099

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME4_REQ_025, SSS_TOME4_REQ_061    retries=3
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
    Provoquer le cas dégradé    requirements=SSS_TOME4_REQ_061
    Lancer le scénario nominal

Lancer le scénario nominal 3
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM    requirements=SSS_TOME4_REQ_088

Couper puis rétablir la liaison 4
    Couper puis rétablir la liaison    ${DELAI}    requirements=${exigences_cas_4}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
