*** Settings ***
Documentation    Fiche Robot du test SYS_COM_TOME6_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME6_REQ_101 SSS_TOME6_REQ_072
${exigences_cas_3}    SSS_TOME6_REQ_031

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @requirements: ${exigences_cas_1}
    ...    @comment: cas limite
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé    ${DELAI}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 2
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME6_REQ_072
    Lancer le scénario nominal    ${DELAI}
    Contrôler les journaux
    Provoquer le cas dégradé

Couper puis rétablir la liaison 3
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_3}
    ...    @writingStatus: relu
    Contrôler les journaux
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 4
    Documentation    @author: P. Durand
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME6_REQ_119
    Contrôler les journaux
    Provoquer le cas dégradé
    Lancer le scénario nominal

Rejouer la séquence opérateur 5
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME6_REQ_037
    ...    @writingStatus: relu
    Lancer le scénario nominal
    Provoquer le cas dégradé

Rejouer la séquence opérateur 6
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME6_REQ_086
    Lancer le scénario nominal    ${DELAI}
    Provoquer le cas dégradé    ${DELAI}
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 7
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME6_REQ_046 SSS_TOME6_REQ_128
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé    ${DELAI}

Rejouer la séquence opérateur 8
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME6_REQ_001
    ...    @comment: dépend du simulateur
    Lancer le scénario nominal    ${DELAI}

Couper puis rétablir la liaison 9
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME6_REQ_093
    Contrôler les journaux    ${DELAI}
    Rejouer la séquence opérateur
    Rejouer la séquence opérateur

Contrôler les journaux 10
    Documentation    @requirements: SSS_TOME6_REQ_011 SSS_TOME6_REQ_093
    Provoquer le cas dégradé

Rejouer la séquence opérateur 11
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME6_REQ_128
    ...    @writingStatus: relu
    Couper puis rétablir la liaison
    Lancer le scénario nominal
    Contrôler les journaux    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
