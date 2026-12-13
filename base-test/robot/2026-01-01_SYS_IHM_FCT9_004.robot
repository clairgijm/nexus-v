*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_FCT9_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${base_cas_5}    SSS_FCT9_REQ_047
${exigences_cas_5}    ${base_cas_5}
${base_cas_7}    SSS_FCT9_REQ_117
${exigences_cas_7}    ${base_cas_7}
${exigences_cas_10}    SSS_FCT9_REQ_034 SSS_FCT9_REQ_019

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT9_REQ_072
    Contrôler les journaux

Rejouer la séquence opérateur 2
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT9_REQ_019
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT9_REQ_119
    ...    @writingStatus: validé
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_FCT9_REQ_044
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Lancer le scénario nominal

Couper puis rétablir la liaison 5
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_5}
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 6
    Documentation    @requirements: SSS_FCT9_REQ_118 SSS_FCT9_REQ_044
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: ${exigences_cas_7}
    ...    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM

Contrôler les journaux 8
    Documentation    @requirements: SSS_FCT9_REQ_042 SSS_FCT9_REQ_009
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 9
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT9_REQ_009
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 10
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_10}
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 11
    Documentation    @requirements: SSS_FCT9_REQ_063
    ...    @author: P. Durand
    ...    @writingStatus: validé
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
