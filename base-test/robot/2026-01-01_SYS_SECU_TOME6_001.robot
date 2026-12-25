*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME6_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_5}    SSS_TOME6_REQ_024
${exigences_cas_7}    SSS_TOME6_REQ_006,SSS_TOME6_REQ_019,SSS_TOME6_REQ_004
${base_cas_9}    SSS_TOME6_REQ_135
${exigences_cas_9}    ${base_cas_9}

*** Test Cases ***
Vérifier l'affichage de l'IHM 1
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_029
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 2
    Documentation    @requirements: SSS_TOME6_REQ_106
    Contrôler les journaux
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Provoquer le cas dégradé 3
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME6_REQ_077
    ...    @writingStatus: en cours
    Provoquer le cas dégradé
    Rejouer la séquence opérateur

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_TOME6_REQ_031
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM
    Lancer le scénario nominal

Provoquer le cas dégradé 5
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_5}
    Provoquer le cas dégradé    ${DELAI}
    Lancer le scénario nominal    ${DELAI}

Provoquer le cas dégradé 6
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME6_REQ_127
    ...    @writingStatus: relu
    Lancer le scénario nominal

Lancer le scénario nominal 7
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: ${exigences_cas_7}
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Lancer le scénario nominal 8
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME6_REQ_078
    ...    @writingStatus: en cours
    Contrôler les journaux

Couper puis rétablir la liaison 9
    Documentation    @requirements: ${exigences_cas_9}
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 10
    Documentation    @requirements: SSS_TOME6_REQ_019
    ...    @author: L. Petit
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé    ${DELAI}
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 11
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    ...    @requirements: SSS_TOME6_REQ_110
    Couper puis rétablir la liaison
    Provoquer le cas dégradé
    Vérifier l'affichage de l'IHM

Rejouer la séquence opérateur 12
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_108 SSS_TOME6_REQ_135
    ...    @comment: dépend du simulateur
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 13
    Documentation    @author: P. Durand
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_004 SSS_TOME6_REQ_031
    Vérifier l'affichage de l'IHM
    Contrôler les journaux

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
