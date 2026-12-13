*** Settings ***
Documentation    Fiche Robot du test SYS_PERF_FCT7_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_FCT7_REQ_022
${exigences_cas_5}    SSS_FCT7_REQ_108
${exigences_cas_6}    SSS_FCT7_REQ_072
${exigences_cas_7}    SSS_FCT7_REQ_120
${exigences_cas_8}    SSS_FCT7_REQ_073,SSS_FCT7_REQ_032
${exigences_cas_9}    SSS_FCT7_REQ_103
${exigences_cas_10}    SSS_FCT7_REQ_036
${exigences_cas_13}    SSS_FCT7_REQ_100
${exigences_cas_14}    SSS_FCT7_REQ_021
${exigences_cas_15}    SSS_FCT7_REQ_045

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT7_REQ_052 SSS_FCT7_REQ_100
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Contrôler les journaux
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 2
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT7_REQ_117
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 4
    Documentation    @requirements: SSS_FCT7_REQ_053
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux

Contrôler les journaux 5
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_5}
    Rejouer la séquence opérateur
    Contrôler les journaux

Couper puis rétablir la liaison 6
    Documentation    @requirements: ${exigences_cas_6} SSS_FCT7_REQ_017
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Provoquer le cas dégradé

Contrôler les journaux 7
    Documentation    @requirements: ${exigences_cas_7} SSS_FCT7_REQ_045
    Couper puis rétablir la liaison

Lancer le scénario nominal 8
    Documentation    @requirements: ${exigences_cas_8}
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Lancer le scénario nominal 9
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_9}
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal

Couper puis rétablir la liaison 10
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_10}
    ...    @writingStatus: relu
    Contrôler les journaux
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 11
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_FCT7_REQ_017
    Contrôler les journaux
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Lancer le scénario nominal 12
    Documentation    @requirements: SSS_FCT7_REQ_032 SSS_FCT7_REQ_108
    Rejouer la séquence opérateur

Contrôler les journaux 13
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_13}
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}

Vérifier l'affichage de l'IHM 14
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_14}
    Provoquer le cas dégradé

Couper puis rétablir la liaison 15
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_15}
    ...    @writingStatus: validé
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 16
    Documentation    @author: J. Martin
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT7_REQ_023
    ...    @comment: cas limite
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
