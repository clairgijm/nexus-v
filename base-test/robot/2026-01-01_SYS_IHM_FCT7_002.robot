*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT7_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_FCT7_REQ_017
${exigences_cas_2}    SSS_FCT7_REQ_001
${exigences_cas_4}    SSS_FCT7_REQ_051
${exigences_cas_8}    SSS_FCT7_REQ_121
${exigences_cas_13}    SSS_FCT7_REQ_084

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_1}
    Contrôler les journaux
    Provoquer le cas dégradé    ${DELAI}
    Lancer le scénario nominal

Provoquer le cas dégradé 2
    Documentation    @requirements: ${exigences_cas_2} SSS_FCT7_REQ_076
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT7_REQ_083 SSS_FCT7_REQ_001
    ...    @comment: repris de la campagne V1
    Contrôler les journaux
    Lancer le scénario nominal
    Provoquer le cas dégradé

Rejouer la séquence opérateur 4
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_4}
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Contrôler les journaux 5
    Documentation    @requirements: SSS_FCT7_REQ_076 SSS_FCT7_REQ_031
    ...    @author: L. Petit
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 6
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT7_REQ_080
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 7
    Documentation    @requirements: SSS_FCT7_REQ_064
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Rejouer la séquence opérateur 8
    Documentation    @requirements: ${exigences_cas_8}
    Rejouer la séquence opérateur
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 9
    Documentation    @requirements: SSS_FCT7_REQ_057
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 10
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT7_REQ_031
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 11
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT7_REQ_004 SSS_FCT7_REQ_064
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

Lancer le scénario nominal 12
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT7_REQ_033
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 13
    Documentation    @requirements: ${exigences_cas_13}
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison
    Provoquer le cas dégradé

Lancer le scénario nominal 14
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT7_REQ_071
    ...    @comment: cas limite
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
