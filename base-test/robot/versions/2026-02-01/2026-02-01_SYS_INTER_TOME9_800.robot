*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME9_800
...    @author: L. Petit
...    @writingStatus: brouillon
...    @requirements: SSS_TOME10_REQ_056, SSS_TOME10_REQ_031, SSS_TOME10_REQ_033, SSS_TOME9_REQ_030
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Provoquer le cas dégradé
    ...    requirements=SSS_TOME10_REQ_056    timeout=30
    Contrôler les journaux

Rejouer la séquence opérateur 2
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    requirements=SSS_TOME10_REQ_031,SSS_TOME10_REQ_056

Couper puis rétablir la liaison 3
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux    requirements=SSS_TOME10_REQ_033
    Lancer le scénario nominal

Provoquer le cas dégradé 4
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    requirements=SSS_TOME9_REQ_030    mode=nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
