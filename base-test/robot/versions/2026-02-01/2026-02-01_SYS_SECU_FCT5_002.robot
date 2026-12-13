*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT5_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_FCT5_REQ_022
${exigences_cas_7}    SSS_FCT5_REQ_078
${exigences_cas_9}    SSS_FCT5_REQ_019
${exigences_cas_13}    SSS_FCT5_REQ_099

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_FCT5_REQ_116 SSS_FCT5_REQ_022
    ...    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_FCT5_REQ_044
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 3
    Documentation    @requirements: SSS_FCT5_REQ_137 SSS_FCT5_REQ_019
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

Contrôler les journaux 4
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_FCT5_REQ_016
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5}
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 6
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT5_REQ_084
    ...    @writingStatus: validé
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 7
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_7}
    Rejouer la séquence opérateur

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_FCT5_REQ_037
    ...    @author: M. Moreau
    ...    @writingStatus: brouillon
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 9
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_9}
    ...    @writingStatus: relu
    Contrôler les journaux

Lancer le scénario nominal 10
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT5_REQ_067 SSS_FCT5_REQ_060
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison    ${DELAI}

Lancer le scénario nominal 11
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT5_REQ_128
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Provoquer le cas dégradé 12
    Documentation    @requirements: SSS_FCT5_REQ_060 SSS_FCT5_REQ_078
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

Lancer le scénario nominal 13
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_13}
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
