*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT2_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_FCT2_REQ_035 SSS_FCT2_REQ_123 SSS_FCT2_REQ_077 SSS_FCT2_REQ_072
    Contrôler les journaux
    Contrôler les journaux
    Lancer le scénario nominal

Contrôler les journaux 2
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT2_REQ_100 SSS_FCT2_REQ_065 SSS_FCT2_REQ_036 SSS_FCT2_REQ_072
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @requirements: SSS_FCT2_REQ_014 SSS_FCT2_REQ_071 SSS_FCT2_REQ_056 SSS_FCT2_REQ_132
    ...    @author: P. Durand
    ...    @writingStatus: validé
    Couper puis rétablir la liaison
    Provoquer le cas dégradé

Rejouer la séquence opérateur 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT2_REQ_043 SSS_FCT2_REQ_078 SSS_FCT2_REQ_132 SSS_FCT2_REQ_065
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Lancer le scénario nominal 5
    Documentation    @requirements: SSS_FCT2_REQ_055 SSS_FCT2_REQ_094 SSS_FCT2_REQ_005 SSS_FCT2_REQ_071 SSS_FCT2_REQ_077
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
