*** Settings ***
Documentation    Fiche Robot du test SYS_SECU_TOME3_004.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_3}    SSS_TOME3_REQ_096 SSS_TOME3_REQ_024
${base_cas_8}    SSS_TOME3_REQ_061
${exigences_cas_8}    ${base_cas_8}

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @author: M. Moreau
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME3_REQ_047 SSS_TOME3_REQ_102
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison    ${DELAI}
    Couper puis rétablir la liaison
    Lancer le scénario nominal    ${DELAI}

Vérifier l'affichage de l'IHM 2
    Documentation    @requirements: SSS_TOME3_REQ_074 SSS_TOME3_REQ_114
    ...    @author: C. Bernard
    ...    @writingStatus: brouillon
    ...    @comment: à rejouer après chaque livraison
    Contrôler les journaux
    Vérifier l'affichage de l'IHM
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 3
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_3} SSS_TOME3_REQ_047
    Contrôler les journaux

Provoquer le cas dégradé 4
    Documentation    @requirements: SSS_TOME3_REQ_039 SSS_TOME3_REQ_031 SSS_TOME3_REQ_130
    ...    @author: C. Bernard
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM

Vérifier l'affichage de l'IHM 5
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: SSS_TOME3_REQ_081 SSS_TOME3_REQ_130 SSS_TOME3_REQ_090
    Provoquer le cas dégradé

Vérifier l'affichage de l'IHM 6
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME3_REQ_078 SSS_TOME3_REQ_123
    ...    @comment: cas limite
    Lancer le scénario nominal
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 7
    Documentation    @requirements: SSS_TOME3_REQ_037
    ...    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Rejouer la séquence opérateur

Contrôler les journaux 8
    Documentation    @requirements: ${exigences_cas_8}
    ...    @author: J. Martin
    ...    @writingStatus: validé
    Lancer le scénario nominal

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: SSS_TOME3_REQ_090 SSS_TOME3_REQ_123
    Contrôler les journaux
    Couper puis rétablir la liaison    ${DELAI}

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
