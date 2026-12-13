*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_FCT3_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_5}    SSS_FCT3_REQ_055
${exigences_cas_7}    SSS_FCT3_REQ_045
${exigences_cas_14}    SSS_FCT3_REQ_058
${exigences_cas_15}    SSS_FCT3_REQ_122
${exigences_cas_16}    SSS_FCT3_REQ_021

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT3_REQ_095 SSS_FCT3_REQ_058
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}

Provoquer le cas dégradé 2
    Documentation    @requirements: SSS_FCT3_REQ_120
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 3
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT3_REQ_068
    Lancer le scénario nominal
    Contrôler les journaux

Contrôler les journaux 4
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT3_REQ_144
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 5
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_5}
    Contrôler les journaux
    Contrôler les journaux
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 6
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT3_REQ_023 SSS_FCT3_REQ_061
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}

Lancer le scénario nominal 7
    Documentation    @requirements: ${exigences_cas_7}
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}
    Lancer le scénario nominal

Rejouer la séquence opérateur 8
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT3_REQ_039
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 9
    Documentation    @requirements: SSS_FCT3_REQ_061
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur    ${DELAI}
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 10
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT3_REQ_049 SSS_FCT3_REQ_133 SSS_FCT3_REQ_039
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 11
    Documentation    @requirements: SSS_FCT3_REQ_026 SSS_FCT3_REQ_049
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Contrôler les journaux
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 12
    Documentation    @requirements: SSS_FCT3_REQ_015
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 13
    Documentation    @requirements: SSS_FCT3_REQ_133
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé
    Lancer le scénario nominal

Lancer le scénario nominal 14
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_14}
    ...    @comment: cas limite
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 15
    Documentation    @requirements: ${exigences_cas_15}
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Lancer le scénario nominal 16
    Documentation    @requirements: ${exigences_cas_16}
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé
    Contrôler les journaux
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
