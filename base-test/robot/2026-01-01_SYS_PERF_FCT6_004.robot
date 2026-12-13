*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT6_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_4}    SSS_FCT6_REQ_070
${exigences_cas_5}    SSS_FCT6_REQ_115
${exigences_cas_7}    SSS_FCT6_REQ_079
${exigences_cas_12}    SSS_FCT6_REQ_015

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT6_REQ_086 SSS_FCT6_REQ_046
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_FCT6_REQ_034
    Provoquer le cas dégradé
    Lancer le scénario nominal

Contrôler les journaux 3
    Documentation    @requirements: SSS_FCT6_REQ_026
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @requirements: ${exigences_cas_4}
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Contrôler les journaux 5
    Documentation    @requirements: ${exigences_cas_5} SSS_FCT6_REQ_079
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 6
    Documentation    @requirements: SSS_FCT6_REQ_076
    Lancer le scénario nominal
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Provoquer le cas dégradé 7
    Documentation    @requirements: ${exigences_cas_7} SSS_FCT6_REQ_086
    ...    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

Lancer le scénario nominal 8
    Documentation    @author: J. Martin
    ...    @requirements: SSS_FCT6_REQ_046
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 9
    Documentation    @requirements: SSS_FCT6_REQ_063
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 10
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT6_REQ_039 SSS_FCT6_REQ_034
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 11
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_FCT6_REQ_067
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 12
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_12}
    Rejouer la séquence opérateur

Contrôler les journaux 13
    Documentation    @requirements: SSS_FCT6_REQ_019
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Couper puis rétablir la liaison 14
    Documentation    @requirements: SSS_FCT6_REQ_048
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    ${DELAI}

Couper puis rétablir la liaison 15
    Documentation    @requirements: SSS_FCT6_REQ_028
    Lancer le scénario nominal    ${DELAI}

Lancer le scénario nominal 16
    Documentation    @requirements: SSS_FCT6_REQ_112 SSS_FCT6_REQ_048
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
