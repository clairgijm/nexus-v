*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_TOME3_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @requirements: SSS_TOME4_REQ_061 SSS_TOME4_REQ_025
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 2
    Documentation    @requirements: SSS_TOME3_REQ_099
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé

Couper puis rétablir la liaison 3
    Documentation    @requirements: SSS_TOME4_REQ_088
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 4
    Documentation    @requirements: SSS_TOME4_REQ_025
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
