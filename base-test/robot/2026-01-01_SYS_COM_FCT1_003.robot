*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT1_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_FCT1_REQ_004
${exigences_cas_3}    SSS_FCT1_REQ_031
${exigences_cas_10}    SSS_FCT1_REQ_022,SSS_FCT1_REQ_004
${exigences_cas_11}    SSS_FCT1_REQ_012

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_FCT1_REQ_018 SSS_FCT1_REQ_031
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 3
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_3}
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 4
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT1_REQ_063
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT1_REQ_098 SSS_FCT1_REQ_010
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Contrôler les journaux 6
    Documentation    @requirements: SSS_FCT1_REQ_037
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_FCT1_REQ_069
    Provoquer le cas dégradé
    Contrôler les journaux

Vérifier l'affichage de l'IHM 8
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT1_REQ_025
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 9
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT1_REQ_010
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Contrôler les journaux
    Couper puis rétablir la liaison

Lancer le scénario nominal 10
    Documentation    @requirements: ${exigences_cas_10}
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Rejouer la séquence opérateur 11
    Documentation    @requirements: ${exigences_cas_11}
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
