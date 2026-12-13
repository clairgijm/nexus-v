*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT9_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${base_cas_1}    SSS_FCT9_REQ_087
${exigences_cas_1}    ${base_cas_1}
${exigences_cas_3}    SSS_FCT9_REQ_045 SSS_FCT9_REQ_104
${exigences_cas_5}    SSS_FCT9_REQ_085
${base_cas_8}    SSS_FCT9_REQ_007
${exigences_cas_8}    ${base_cas_8}
${exigences_cas_14}    SSS_FCT9_REQ_104
${exigences_cas_15}    SSS_FCT9_REQ_012

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: ${exigences_cas_1}
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 2
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT9_REQ_092 SSS_FCT9_REQ_016
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Contrôler les journaux 3
    Documentation    @requirements: ${exigences_cas_3}
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 4
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT9_REQ_013
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 5
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_5}
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Lancer le scénario nominal
    Couper puis rétablir la liaison    ${DELAI}

Rejouer la séquence opérateur 6
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT9_REQ_075 SSS_FCT9_REQ_025
    ...    @comment: dépend du simulateur
    Contrôler les journaux
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux

Couper puis rétablir la liaison 7
    Documentation    @requirements: SSS_FCT9_REQ_100
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}
    Provoquer le cas dégradé
    Contrôler les journaux

Provoquer le cas dégradé 8
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_8}
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Contrôler les journaux

Provoquer le cas dégradé 9
    Documentation    @requirements: SSS_FCT9_REQ_089 SSS_FCT9_REQ_051
    ...    @author: L. Petit
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 10
    Documentation    @requirements: SSS_FCT9_REQ_051
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 11
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT9_REQ_025
    ...    @comment: cas limite
    Lancer le scénario nominal
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 12
    Documentation    @requirements: SSS_FCT9_REQ_032
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison
    Contrôler les journaux
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 13
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT9_REQ_016
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 14
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_14}
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 15
    Documentation    @requirements: ${exigences_cas_15}
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Couper puis rétablir la liaison
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
