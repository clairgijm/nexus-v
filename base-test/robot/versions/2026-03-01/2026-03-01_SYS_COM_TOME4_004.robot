*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME4_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_TOME4_REQ_094 SSS_TOME4_REQ_093

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME4_REQ_118 SSS_TOME4_REQ_085 SSS_TOME4_REQ_078 SSS_TOME4_REQ_122
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 2
    Documentation    @requirements: SSS_TOME4_REQ_100 SSS_TOME4_REQ_122 SSS_TOME4_REQ_097
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Lancer le scénario nominal 3
    Documentation    @requirements: SSS_TOME4_REQ_079 SSS_TOME4_REQ_084 SSS_TOME4_REQ_094
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Contrôler les journaux 4
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME4_REQ_112 SSS_TOME4_REQ_088 SSS_TOME4_REQ_085 SSS_TOME4_REQ_079
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur    ${DELAI}

Rejouer la séquence opérateur 5
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_5}
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
