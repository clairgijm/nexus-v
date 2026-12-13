*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT1_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_3}    SSS_FCT1_REQ_098
${exigences_cas_6}    SSS_FCT1_REQ_044
${exigences_cas_8}    SSS_FCT1_REQ_017

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT1_REQ_023 SSS_FCT1_REQ_072
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Provoquer le cas dégradé

Contrôler les journaux 2
    Documentation    @requirements: SSS_FCT1_REQ_009 SSS_FCT1_REQ_023
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: ${exigences_cas_3}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 4
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT1_REQ_053
    ...    @writingStatus: relu
    Couper puis rétablir la liaison    ${DELAI}

Lancer le scénario nominal 5
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT1_REQ_101 SSS_FCT1_REQ_052
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 6
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_6}
    ...    @comment: cas limite
    Contrôler les journaux
    Provoquer le cas dégradé

Provoquer le cas dégradé 7
    Documentation    @requirements: SSS_FCT1_REQ_052 SSS_FCT1_REQ_072
    Rejouer la séquence opérateur
    Contrôler les journaux
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 8
    Documentation    @requirements: ${exigences_cas_8}
    ...    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
