*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT6_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_4}    SSS_FCT6_REQ_120,SSS_FCT6_REQ_040,SSS_FCT6_REQ_003
${exigences_cas_6}    SSS_FCT6_REQ_063
${base_cas_8}    SSS_FCT6_REQ_039
${exigences_cas_8}    ${base_cas_8}
${exigences_cas_9}    SSS_FCT6_REQ_121
${exigences_cas_10}    SSS_FCT6_REQ_019,SSS_FCT6_REQ_115

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT6_REQ_107 SSS_FCT6_REQ_023 SSS_FCT6_REQ_116 SSS_FCT6_REQ_077
    Couper puis rétablir la liaison    ${DELAI}
    Provoquer le cas dégradé
    Lancer le scénario nominal

Lancer le scénario nominal 2
    Documentation    @requirements: SSS_FCT6_REQ_115 SSS_FCT6_REQ_053
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Lancer le scénario nominal 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT6_REQ_003 SSS_FCT6_REQ_016
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Provoquer le cas dégradé 4
    Documentation    @requirements: ${exigences_cas_4}
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Rejouer la séquence opérateur 5
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT6_REQ_077 SSS_FCT6_REQ_116
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM

Lancer le scénario nominal 6
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_6} SSS_FCT6_REQ_045
    Contrôler les journaux

Vérifier l'affichage de l'IHM 7
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT6_REQ_011
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé    ${DELAI}

Contrôler les journaux 8
    Documentation    @requirements: ${exigences_cas_8} SSS_FCT6_REQ_016
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 9
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_9}
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 10
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_10}
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
