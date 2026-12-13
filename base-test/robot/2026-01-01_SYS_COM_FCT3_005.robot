*** Settings ***
Documentation    Fiche Robot du test SYS_COM_FCT3_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_FCT3_REQ_101
${exigences_cas_4}    SSS_FCT3_REQ_021
${base_cas_6}    SSS_FCT3_REQ_068
${exigences_cas_6}    ${base_cas_6}
${exigences_cas_7}    SSS_FCT3_REQ_127
${exigences_cas_9}    SSS_FCT3_REQ_111
${exigences_cas_14}    SSS_FCT3_REQ_059,SSS_FCT3_REQ_094

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: J. Martin
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_1} SSS_FCT3_REQ_012
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM    ${DELAI}

Contrôler les journaux 2
    Documentation    @author: L. Petit
    ...    @requirements: SSS_FCT3_REQ_104 SSS_FCT3_REQ_008 SSS_FCT3_REQ_141
    ...    @writingStatus: en cours
    Rejouer la séquence opérateur
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 3
    Documentation    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @requirements: SSS_FCT3_REQ_019 SSS_FCT3_REQ_025
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal
    Lancer le scénario nominal
    Contrôler les journaux

Vérifier l'affichage de l'IHM 4
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: ${exigences_cas_4} SSS_FCT3_REQ_017 SSS_FCT3_REQ_041
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Lancer le scénario nominal 5
    Documentation    @requirements: SSS_FCT3_REQ_141
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 6
    Documentation    @requirements: ${exigences_cas_6}
    Lancer le scénario nominal

Couper puis rétablir la liaison 7
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_7}
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 8
    Documentation    @requirements: SSS_FCT3_REQ_132
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Couper puis rétablir la liaison 9
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_9}
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Contrôler les journaux

Provoquer le cas dégradé 10
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_FCT3_REQ_041
    ...    @writingStatus: validé
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 11
    Documentation    @requirements: SSS_FCT3_REQ_082 SSS_FCT3_REQ_019
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé

Couper puis rétablir la liaison 12
    Documentation    @requirements: SSS_FCT3_REQ_094
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 13
    Documentation    @requirements: SSS_FCT3_REQ_009 SSS_FCT3_REQ_111
    ...    @author: J. Martin
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison
    Rejouer la séquence opérateur

Provoquer le cas dégradé 14
    Documentation    @requirements: ${exigences_cas_14}
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
