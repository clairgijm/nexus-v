*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT7_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_4}    SSS_FCT7_REQ_089
${exigences_cas_5}    SSS_FCT7_REQ_129
${exigences_cas_7}    SSS_FCT7_REQ_114
${base_cas_9}    SSS_FCT7_REQ_125
${exigences_cas_9}    ${base_cas_9}, SSS_FCT7_REQ_004
${base_cas_17}    SSS_FCT7_REQ_004
${exigences_cas_17}    ${base_cas_17}
${exigences_cas_18}    SSS_FCT7_REQ_120
${exigences_cas_19}    SSS_FCT7_REQ_037
${base_cas_20}    SSS_FCT7_REQ_136
${exigences_cas_20}    ${base_cas_20}

*** Test Cases ***
Provoquer le cas dégradé 1
    Documentation    @requirements: SSS_FCT7_REQ_008
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_FCT7_REQ_046 SSS_FCT7_REQ_116
    ...    @author: J. Martin
    ...    @writingStatus: relu
    Provoquer le cas dégradé
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_FCT7_REQ_050 SSS_FCT7_REQ_114
    Rejouer la séquence opérateur

Lancer le scénario nominal 4
    Documentation    @requirements: ${exigences_cas_4}
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Contrôler les journaux 5
    Documentation    @requirements: ${exigences_cas_5}
    Lancer le scénario nominal
    Lancer le scénario nominal
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 6
    Documentation    @requirements: SSS_FCT7_REQ_061
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    Contrôler les journaux

Provoquer le cas dégradé 7
    Documentation    @requirements: ${exigences_cas_7}
    Rejouer la séquence opérateur
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_FCT7_REQ_040
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison    ${DELAI}

Provoquer le cas dégradé 9
    Documentation    @requirements: ${exigences_cas_9} SSS_FCT7_REQ_066
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 10
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_FCT7_REQ_066 SSS_FCT7_REQ_136
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 11
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT7_REQ_036
    Contrôler les journaux
    Vérifier l'affichage de l'IHM

Contrôler les journaux 12
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_FCT7_REQ_116 SSS_FCT7_REQ_025
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 13
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_FCT7_REQ_019
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 14
    Documentation    @requirements: SSS_FCT7_REQ_071
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux    ${DELAI}

Contrôler les journaux 15
    Documentation    @author: L. Petit
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_FCT7_REQ_025
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM

Couper puis rétablir la liaison 16
    Documentation    @requirements: SSS_FCT7_REQ_047
    Provoquer le cas dégradé

Provoquer le cas dégradé 17
    Documentation    @requirements: ${exigences_cas_17}
    Couper puis rétablir la liaison

Lancer le scénario nominal 18
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_18}
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé

Provoquer le cas dégradé 19
    Documentation    @requirements: ${exigences_cas_19}
    Provoquer le cas dégradé
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 20
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_20}
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}
    Rejouer la séquence opérateur

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
