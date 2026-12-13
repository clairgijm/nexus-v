*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT1_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_FCT1_REQ_045
${exigences_cas_5}    SSS_FCT1_REQ_017
${exigences_cas_7}    SSS_FCT1_REQ_111
${exigences_cas_9}    SSS_FCT1_REQ_020
${exigences_cas_10}    SSS_FCT1_REQ_007

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @requirements: SSS_FCT1_REQ_013
    Contrôler les journaux
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT1_REQ_024 SSS_FCT1_REQ_007
    ...    @comment: cas limite
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Provoquer le cas dégradé 3
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_3}
    Lancer le scénario nominal    ${DELAI}

Contrôler les journaux 4
    Documentation    @requirements: SSS_FCT1_REQ_095
    ...    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux

Couper puis rétablir la liaison 5
    Documentation    @requirements: ${exigences_cas_5}
    Provoquer le cas dégradé    ${DELAI}

Vérifier l'affichage de l'IHM 6
    Documentation    @requirements: SSS_FCT1_REQ_076 SSS_FCT1_REQ_107
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: ${exigences_cas_7} SSS_FCT1_REQ_076
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Contrôler les journaux 8
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT1_REQ_087
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 9
    Documentation    @requirements: ${exigences_cas_9}
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM

Contrôler les journaux 10
    Documentation    @requirements: ${exigences_cas_10}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Contrôler les journaux
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 11
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT1_REQ_107
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
