*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME6_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    500 ms
${exigences_cas_1}    SSS_TOME6_REQ_077,SSS_TOME6_REQ_110
${exigences_cas_2}    SSS_TOME6_REQ_106,SSS_TOME6_REQ_051
${exigences_cas_8}    SSS_TOME6_REQ_019
${base_cas_9}    SSS_TOME6_REQ_108
${exigences_cas_9}    ${base_cas_9}

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @requirements: ${exigences_cas_1}
    Rejouer la séquence opérateur
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: ${exigences_cas_2}
    Couper puis rétablir la liaison
    Vérifier l'affichage de l'IHM
    Provoquer le cas dégradé

Contrôler les journaux 3
    Documentation    @requirements: SSS_TOME6_REQ_078
    Contrôler les journaux
    Lancer le scénario nominal

Lancer le scénario nominal 4
    Documentation    @requirements: SSS_TOME6_REQ_006 SSS_TOME6_REQ_110 SSS_TOME6_REQ_108
    ...    @author: L. Petit
    ...    @writingStatus: validé
    Provoquer le cas dégradé
    Lancer le scénario nominal    ${DELAI}
    Couper puis rétablir la liaison    ${DELAI}

Vérifier l'affichage de l'IHM 5
    Documentation    @requirements: SSS_TOME6_REQ_127
    Provoquer le cas dégradé
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Couper puis rétablir la liaison 6
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @comment: cas limite
    ...    @requirements: SSS_TOME6_REQ_029
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 7
    Documentation    @author: M. Moreau
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME6_REQ_004
    Rejouer la séquence opérateur
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 8
    Documentation    @author: L. Petit
    ...    @requirements: ${exigences_cas_8}
    ...    @writingStatus: relu
    ...    @comment: cas limite
    Contrôler les journaux    ${DELAI}
    Vérifier l'affichage de l'IHM

Contrôler les journaux 9
    Documentation    @author: L. Petit
    ...    @writingStatus: en cours
    ...    @requirements: ${exigences_cas_9}
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux

Rejouer la séquence opérateur 10
    Documentation    @author: J. Martin
    ...    @requirements: SSS_TOME6_REQ_135 SSS_TOME6_REQ_078
    ...    @writingStatus: validé
    Contrôler les journaux
    Vérifier l'affichage de l'IHM    ${DELAI}

Rejouer la séquence opérateur 11
    Documentation    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME6_REQ_024
    ...    @comment: cas limite
    Lancer le scénario nominal

Contrôler les journaux 12
    Documentation    @author: C. Bernard
    ...    @writingStatus: en cours
    ...    @requirements: SSS_TOME6_REQ_031 SSS_TOME6_REQ_004
    Rejouer la séquence opérateur    ${DELAI}
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
