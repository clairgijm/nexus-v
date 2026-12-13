*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT6_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_FCT6_REQ_107
${exigences_cas_11}    SSS_FCT6_REQ_121
${exigences_cas_12}    SSS_FCT6_REQ_016

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @requirements: SSS_FCT6_REQ_053 SSS_FCT6_REQ_116 SSS_FCT6_REQ_003
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 2
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_FCT6_REQ_023 SSS_FCT6_REQ_009
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison    ${DELAI}
    Lancer le scénario nominal

Rejouer la séquence opérateur 3
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT6_REQ_115 SSS_FCT6_REQ_019
    ...    @writingStatus: brouillon
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 4
    Documentation    @requirements: SSS_FCT6_REQ_039 SSS_FCT6_REQ_040
    Couper puis rétablir la liaison

Lancer le scénario nominal 5
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_5}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 6
    Documentation    @requirements: SSS_FCT6_REQ_011 SSS_FCT6_REQ_063
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 7
    Documentation    @requirements: SSS_FCT6_REQ_077
    Couper puis rétablir la liaison

Contrôler les journaux 8
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT6_REQ_120
    Lancer le scénario nominal

Provoquer le cas dégradé 9
    Documentation    @requirements: SSS_FCT6_REQ_063
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 10
    Documentation    @requirements: SSS_FCT6_REQ_003 SSS_FCT6_REQ_116 SSS_FCT6_REQ_077
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 11
    Documentation    @requirements: ${exigences_cas_11}
    Couper puis rétablir la liaison
    Contrôler les journaux

Couper puis rétablir la liaison 12
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_12}
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Provoquer le cas dégradé 13
    Documentation    @requirements: SSS_FCT6_REQ_045 SSS_FCT6_REQ_053
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
