*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME4_005.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME4_REQ_025
${exigences_cas_3}    SSS_TOME4_REQ_035
${exigences_cas_4}    SSS_TOME4_REQ_092, SSS_TOME4_REQ_120
${exigences_cas_5}    SSS_TOME4_REQ_118
${exigences_cas_6}    SSS_TOME4_REQ_015
${exigences_cas_8}    SSS_TOME4_REQ_036
${exigences_cas_9}    SSS_TOME4_REQ_014

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: SSS_TOME4_REQ_080
    ...    @author: M. Moreau
    ...    @writingStatus: en cours
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 2
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 3
    Documentation    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    ...    @requirements: ${exigences_cas_3}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Provoquer le cas dégradé 4
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_4}
    Lancer le scénario nominal
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: ${exigences_cas_5}
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Rejouer la séquence opérateur 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: P. Durand
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_TOME4_REQ_098
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 8
    Documentation    @requirements: ${exigences_cas_8}
    ...    @author: J. Martin
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 9
    Documentation    @requirements: ${exigences_cas_9}
    Lancer le scénario nominal    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Couper puis rétablir la liaison

Provoquer le cas dégradé 10
    Documentation    @requirements: SSS_TOME4_REQ_120 SSS_TOME4_REQ_118
    ...    @author: J. Martin
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 11
    Documentation    @requirements: SSS_TOME4_REQ_048
    Couper puis rétablir la liaison
    Contrôler les journaux    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}

Vérifier l'affichage de l'IHM 12
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME4_REQ_136 SSS_TOME4_REQ_092 SSS_TOME4_REQ_036
    Lancer le scénario nominal

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
