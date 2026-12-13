*** Settings ***
Documentation    Fiche Robot du test SYS_INTER_FCT6_800.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT6_REQ_097

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_FCT7_REQ_070
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_2}
    Contrôler les journaux
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Vérifier l'affichage de l'IHM 3
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT7_REQ_104
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 4
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT7_REQ_004
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Lancer le scénario nominal

Contrôler les journaux 5
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT7_REQ_066 SSS_FCT6_REQ_097
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 6
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT7_REQ_051 SSS_FCT7_REQ_066
    Rejouer la séquence opérateur
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
