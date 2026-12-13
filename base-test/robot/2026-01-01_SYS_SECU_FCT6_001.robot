*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT6_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_3}    SSS_FCT6_REQ_003
${exigences_cas_5}    SSS_FCT6_REQ_063,SSS_FCT6_REQ_040
${exigences_cas_11}    SSS_FCT6_REQ_053,SSS_FCT6_REQ_115

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT6_REQ_121 SSS_FCT6_REQ_120 SSS_FCT6_REQ_040
    ...    @writingStatus: relu
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Contrôler les journaux 2
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT6_REQ_009 SSS_FCT6_REQ_077
    ...    @writingStatus: en cours
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: ${exigences_cas_3} SSS_FCT6_REQ_107
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Contrôler les journaux 4
    Documentation    @requirements: SSS_FCT6_REQ_045 SSS_FCT6_REQ_039 SSS_FCT6_REQ_121
    ...    @author: M. Moreau
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 5
    Documentation    @requirements: ${exigences_cas_5}
    Lancer le scénario nominal

Couper puis rétablir la liaison 6
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT6_REQ_011 SSS_FCT6_REQ_016
    ...    @writingStatus: relu
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 7
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT6_REQ_116 SSS_FCT6_REQ_009
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 8
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT6_REQ_115
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}
    Contrôler les journaux

Contrôler les journaux 9
    Documentation    @requirements: SSS_FCT6_REQ_023
    ...    @author: L. Petit
    ...    @writingStatus: validé
    Contrôler les journaux

Couper puis rétablir la liaison 10
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT6_REQ_019 SSS_FCT6_REQ_063
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 11
    Documentation    @requirements: ${exigences_cas_11}
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
