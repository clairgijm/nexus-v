*** Settings ***
Documentation    @title: Fiche Robot du test SYS_INTER_TOME4_800
...    @author: L. Petit
...    @writingStatus: relu
...    @requirements: SSS_TOME5_REQ_021, SSS_TOME5_REQ_034, SSS_TOME4_REQ_017, SSS_TOME5_REQ_020,
...    SSS_TOME5_REQ_082, ${exigences_cas_5}
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_TOME5_REQ_034

*** Test Cases ***
Rejouer la séquence opérateur 1
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}
    ...    requirements=SSS_TOME5_REQ_021,SSS_TOME5_REQ_034    retries=3

Contrôler les journaux 2
    Lancer le scénario nominal    ${DELAI}    requirements=SSS_TOME4_REQ_017

Contrôler les journaux 3
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux    requirements=SSS_TOME5_REQ_020,SSS_TOME5_REQ_021    timeout=30
    Contrôler les journaux

Provoquer le cas dégradé 4
    Vérifier l'affichage de l'IHM    ${DELAI}    requirements=SSS_TOME5_REQ_082    retries=3
    Contrôler les journaux

Couper puis rétablir la liaison 5
    Couper puis rétablir la liaison
    ...    requirements=${exigences_cas_5}
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
