*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT1_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_7}    SSS_FCT1_REQ_024

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT1_REQ_013 SSS_FCT1_REQ_107
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 2
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT1_REQ_045 SSS_FCT1_REQ_087 SSS_FCT1_REQ_020
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Contrôler les journaux

Couper puis rétablir la liaison 3
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT1_REQ_111 SSS_FCT1_REQ_007 SSS_FCT1_REQ_055
    ...    @writingStatus: validé
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 4
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT1_REQ_017 SSS_FCT1_REQ_055
    Vérifier l'affichage de l'IHM

Contrôler les journaux 5
    Documentation    @requirements: SSS_FCT1_REQ_095 SSS_FCT1_REQ_076
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 6
    Documentation    @requirements: SSS_FCT1_REQ_020 SSS_FCT1_REQ_111 SSS_FCT1_REQ_076
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Provoquer le cas dégradé

Lancer le scénario nominal 7
    Documentation    @requirements: ${exigences_cas_7}
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
