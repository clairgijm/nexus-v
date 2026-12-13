*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT6_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_FCT6_REQ_042, SSS_FCT6_REQ_103, SSS_FCT6_REQ_007
${exigences_cas_2}    SSS_FCT6_REQ_007
${base_cas_5}    SSS_FCT6_REQ_076
${exigences_cas_5}    ${base_cas_5}, SSS_FCT6_REQ_026
${exigences_cas_8}    SSS_FCT6_REQ_101
${exigences_cas_10}    SSS_FCT6_REQ_005
${base_cas_12}    SSS_FCT6_REQ_094
${exigences_cas_12}    ${base_cas_12}

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_1}
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal    ${DELAI}

Provoquer le cas dégradé 2
    Documentation    @requirements: ${exigences_cas_2} SSS_FCT6_REQ_084
    Contrôler les journaux
    Lancer le scénario nominal

Lancer le scénario nominal 3
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT6_REQ_026
    ...    @writingStatus: en cours
    Lancer le scénario nominal

Rejouer la séquence opérateur 4
    Documentation    @requirements: SSS_FCT6_REQ_097 SSS_FCT6_REQ_005
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 5
    Documentation    @requirements: ${exigences_cas_5} SSS_FCT6_REQ_049
    Contrôler les journaux
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 6
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT6_REQ_049
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Provoquer le cas dégradé 7
    Documentation    @requirements: SSS_FCT6_REQ_106
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

Rejouer la séquence opérateur 8
    Documentation    @requirements: ${exigences_cas_8}
    Rejouer la séquence opérateur    ${DELAI}
    Lancer le scénario nominal
    Contrôler les journaux

Couper puis rétablir la liaison 9
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT6_REQ_102
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Contrôler les journaux

Contrôler les journaux 10
    Documentation    @requirements: ${exigences_cas_10}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Lancer le scénario nominal 11
    Documentation    @requirements: SSS_FCT6_REQ_071
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 12
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_12}
    Lancer le scénario nominal    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
