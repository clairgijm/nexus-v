*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME2_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_2}    SSS_TOME2_REQ_072
${exigences_cas_5}    SSS_TOME2_REQ_019

*** Test Cases ***
Lancer le scénario nominal 1
    Documentation    @requirements: SSS_TOME2_REQ_032
    ...    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Rejouer la séquence opérateur

Couper puis rétablir la liaison 2
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_2}
    ...    @writingStatus: en cours
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_TOME2_REQ_038
    Provoquer le cas dégradé
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @requirements: SSS_TOME2_REQ_031 SSS_TOME2_REQ_032
    Contrôler les journaux
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 5
    Documentation    @requirements: ${exigences_cas_5} SSS_TOME2_REQ_110
    ...    @author: P. Durand
    ...    @writingStatus: validé
    Couper puis rétablir la liaison
    Lancer le scénario nominal

Couper puis rétablir la liaison 6
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME2_REQ_090
    ...    @writingStatus: brouillon
    ...    @comment: repris de la campagne V1
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison

Rejouer la séquence opérateur 7
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME2_REQ_121
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}

Contrôler les journaux 8
    Documentation    @requirements: SSS_TOME2_REQ_052 SSS_TOME2_REQ_019
    ...    @author: J. Martin
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur    ${DELAI}

Couper puis rétablir la liaison 9
    Documentation    @author: P. Durand
    ...    @writingStatus: en cours
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_TOME2_REQ_097
    Rejouer la séquence opérateur    ${DELAI}

Lancer le scénario nominal 10
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME2_REQ_110
    ...    @comment: repris de la campagne V1
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
