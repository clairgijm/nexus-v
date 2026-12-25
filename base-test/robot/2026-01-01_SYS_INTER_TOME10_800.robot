*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME10_800
...    @requirements: SSS_TOME1_REQ_042
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms

*** Test Cases ***
Couper puis rétablir la liaison 1
    Contrôler les journaux    requirements=SSS_TOME1_REQ_042    mode=nominal
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
