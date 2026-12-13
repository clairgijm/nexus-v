*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT1_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_4}    SSS_FCT1_REQ_004

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: SSS_FCT1_REQ_101 SSS_FCT1_REQ_009 SSS_FCT1_REQ_044
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Provoquer le cas dégradé 2
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT1_REQ_072 SSS_FCT1_REQ_098
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT1_REQ_044
    ...    @comment: cas limite
    Rejouer la séquence opérateur    ${DELAI}

Lancer le scénario nominal 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_4}
    Lancer le scénario nominal
    Contrôler les journaux

Provoquer le cas dégradé 5
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT1_REQ_017
    ...    @writingStatus: en cours
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 6
    Documentation    @requirements: SSS_FCT1_REQ_021
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_FCT1_REQ_052 SSS_FCT1_REQ_072
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 8
    Documentation    @requirements: SSS_FCT1_REQ_053 SSS_FCT1_REQ_052
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 9
    Documentation    @requirements: SSS_FCT1_REQ_023
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
