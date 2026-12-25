*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME10_003.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_2}    SSS_TOME10_REQ_108
${exigences_cas_4}    SSS_TOME10_REQ_030
${exigences_cas_8}    SSS_TOME10_REQ_045
${exigences_cas_10}    SSS_TOME10_REQ_076
${exigences_cas_12}    SSS_TOME10_REQ_088

*** Test Cases ***
Rejouer la séquence opérateur 1
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME10_REQ_085 SSS_TOME10_REQ_073
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM

Contrôler les journaux 2
    Documentation    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_2}
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Lancer le scénario nominal    ${DELAI}
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 3
    Documentation    @requirements: SSS_TOME10_REQ_016
    Contrôler les journaux

Provoquer le cas dégradé 4
    Documentation    @requirements: ${exigences_cas_4}
    Rejouer la séquence opérateur    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME10_REQ_095 SSS_TOME10_REQ_045
    ...    @comment: à rejouer après chaque livraison
    Provoquer le cas dégradé

Lancer le scénario nominal 6
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    ...    @requirements: SSS_TOME10_REQ_035 SSS_TOME10_REQ_030
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_TOME10_REQ_049
    ...    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Couper puis rétablir la liaison    ${DELAI}

Contrôler les journaux 8
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_8}
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: SSS_TOME10_REQ_101
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    Lancer le scénario nominal

Lancer le scénario nominal 10
    Documentation    @requirements: ${exigences_cas_10}
    Contrôler les journaux    ${DELAI}

Lancer le scénario nominal 11
    Documentation    @requirements: SSS_TOME10_REQ_096 SSS_TOME10_REQ_085
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison
    Contrôler les journaux

Provoquer le cas dégradé 12
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_12}
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Provoquer le cas dégradé 13
    Documentation    @requirements: SSS_TOME10_REQ_073
    Lancer le scénario nominal
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
