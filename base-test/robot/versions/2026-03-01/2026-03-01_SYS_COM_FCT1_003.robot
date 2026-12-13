*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT1_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT1_REQ_031,SSS_FCT1_REQ_037,SSS_FCT1_REQ_010

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: SSS_FCT1_REQ_004 SSS_FCT1_REQ_012
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 2
    Documentation    @requirements: ${exigences_cas_2}
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @requirements: SSS_FCT1_REQ_022 SSS_FCT1_REQ_018 SSS_FCT1_REQ_015
    ...    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur

Lancer le scénario nominal 4
    Documentation    @requirements: SSS_FCT1_REQ_069 SSS_FCT1_REQ_063 SSS_FCT1_REQ_031
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_FCT1_REQ_025 SSS_FCT1_REQ_015 SSS_FCT1_REQ_069
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Provoquer le cas dégradé 6
    Documentation    @requirements: SSS_FCT1_REQ_098
    Lancer le scénario nominal

Contrôler les journaux 7
    Documentation    @requirements: SSS_FCT1_REQ_010
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
