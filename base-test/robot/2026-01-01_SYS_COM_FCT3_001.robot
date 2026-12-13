*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT3_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_2}    SSS_FCT3_REQ_115
${exigences_cas_3}    SSS_FCT3_REQ_078
${exigences_cas_4}    SSS_FCT3_REQ_098
${exigences_cas_6}    SSS_FCT3_REQ_092
${exigences_cas_10}    SSS_FCT3_REQ_112
${exigences_cas_12}    SSS_FCT3_REQ_122
${exigences_cas_17}    SSS_FCT3_REQ_016
${exigences_cas_18}    SSS_FCT3_REQ_053, SSS_FCT3_REQ_078

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @requirements: SSS_FCT3_REQ_119
    Couper puis rétablir la liaison    ${DELAI}
    Contrôler les journaux    ${DELAI}
    Contrôler les journaux

Contrôler les journaux 2
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_2} SSS_FCT3_REQ_010
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 3
    Documentation    @requirements: ${exigences_cas_3}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 4
    Documentation    @requirements: ${exigences_cas_4}
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 5
    Documentation    @author: P. Durand
    ...    @requirements: SSS_FCT3_REQ_012
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @comment: à rejouer après chaque livraison
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT3_REQ_110
    ...    @writingStatus: brouillon
    Rejouer la séquence opérateur

Contrôler les journaux 8
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT3_REQ_046
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Lancer le scénario nominal

Couper puis rétablir la liaison 9
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: SSS_FCT3_REQ_079
    ...    @comment: cas limite
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 10
    Documentation    @requirements: ${exigences_cas_10}
    ...    @author: L. Petit
    ...    @writingStatus: relu
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Provoquer le cas dégradé 11
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT3_REQ_133 SSS_FCT3_REQ_092
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 12
    Documentation    @requirements: ${exigences_cas_12}
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 13
    Documentation    @requirements: SSS_FCT3_REQ_004 SSS_FCT3_REQ_016
    ...    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 14
    Documentation    @requirements: SSS_FCT3_REQ_003
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Contrôler les journaux 15
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_FCT3_REQ_010 SSS_FCT3_REQ_133
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur

Lancer le scénario nominal 16
    Documentation    @requirements: SSS_FCT3_REQ_077
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

Vérifier l'affichage de l'IHM 17
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    ...    @requirements: ${exigences_cas_17}
    Provoquer le cas dégradé

Provoquer le cas dégradé 18
    Documentation    @requirements: ${exigences_cas_18}
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
