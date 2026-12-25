*** Settings ***
Documentation    @title: Fiche Robot du test SYS_COM_TOME4_004
...    @author: L. Petit
...    @writingStatus: en cours
...    @requirements: SSS_TOME4_REQ_112, SSS_TOME4_REQ_097, SSS_TOME4_REQ_122, SSS_TOME4_REQ_093,
...    SSS_TOME4_REQ_094, SSS_TOME4_REQ_085, SSS_TOME4_REQ_079, SSS_TOME4_REQ_100,
...    ${exigences_cas_3}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_3}    SSS_TOME4_REQ_084,SSS_TOME4_REQ_118,SSS_TOME4_REQ_088,SSS_TOME4_REQ_094,SSS_TOME4_REQ_079

*** Test Cases ***
Lancer le scénario nominal 1
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}    requirements=SSS_TOME4_REQ_112,SSS_TOME4_REQ_097,SSS_TOME4_REQ_122,SSS_TOME4_REQ_093    timeout=30
    Contrôler les journaux

Vérifier l'affichage de l'IHM 2
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME4_REQ_094, SSS_TOME4_REQ_085, SSS_TOME4_REQ_079, SSS_TOME4_REQ_100, SSS_TOME4_REQ_112
    Lancer le scénario nominal
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 3
    Provoquer le cas dégradé    requirements=${exigences_cas_3}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Lancer le scénario nominal    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
