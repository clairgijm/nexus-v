*** Settings ***
Documentation    Fiche Robot du test SYS_SUP_FCT3_962.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_6}    SSS_FCT3_REQ_119
${exigences_cas_6}    ${base_cas_6}

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT3_REQ_012
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Lancer le scénario nominal 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT3_REQ_058 SSS_FCT3_REQ_019
    Contrôler les journaux

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_FCT3_REQ_048
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé

Contrôler les journaux 4
    Documentation    @requirements: SSS_FCT3_REQ_019
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Contrôler les journaux

Provoquer le cas dégradé 5
    Documentation    @requirements: SSS_FCT3_REQ_039
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur
    Contrôler les journaux

Provoquer le cas dégradé 7
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_FCT3_REQ_076 SSS_FCT3_REQ_119
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
