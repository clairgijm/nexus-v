*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME5_800
...    @author: M. Moreau
...    @writingStatus: relu
...    @requirements: SSS_TOME5_REQ_076, SSS_TOME6_REQ_061, SSS_TOME6_REQ_031, SSS_TOME6_REQ_016,
...    ${exigences_cas_5}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_5}    SSS_TOME6_REQ_097

*** Test Cases ***
Lancer le scénario nominal 1
    Couper puis rétablir la liaison
    Provoquer le cas dégradé    requirements=SSS_TOME5_REQ_076

Lancer le scénario nominal 2
    Provoquer le cas dégradé    ${DELAI}
    ...    requirements=SSS_TOME6_REQ_061,SSS_TOME6_REQ_031
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 3
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}    requirements=SSS_TOME6_REQ_031, SSS_TOME6_REQ_016
    Provoquer le cas dégradé

Contrôler les journaux 4
    Rejouer la séquence opérateur    requirements=SSS_TOME6_REQ_016

Rejouer la séquence opérateur 5
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    requirements=${exigences_cas_5}
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
