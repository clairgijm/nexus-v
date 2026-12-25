*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME3_002.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    100 ms
${exigences_cas_1}    SSS_TOME3_REQ_075
${exigences_cas_4}    SSS_TOME3_REQ_065
${base_cas_6}    SSS_TOME3_REQ_010
${exigences_cas_6}    ${base_cas_6}
${exigences_cas_10}    SSS_TOME3_REQ_070
${exigences_cas_12}    SSS_TOME3_REQ_080
${exigences_cas_13}    SSS_TOME3_REQ_071,SSS_TOME3_REQ_080

*** Test Cases ***
Couper puis rétablir la liaison 1
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_1} SSS_TOME3_REQ_070
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Lancer le scénario nominal

Provoquer le cas dégradé 2
    Documentation    @author: C. Bernard
    ...    @requirements: SSS_TOME3_REQ_082
    ...    @writingStatus: en cours
    Vérifier l'affichage de l'IHM
    Couper puis rétablir la liaison

Contrôler les journaux 3
    Documentation    @requirements: SSS_TOME3_REQ_049
    Vérifier l'affichage de l'IHM    ${DELAI}
    Provoquer le cas dégradé

Provoquer le cas dégradé 4
    Documentation    @requirements: ${exigences_cas_4}
    Rejouer la séquence opérateur
    Vérifier l'affichage de l'IHM

Provoquer le cas dégradé 5
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME3_REQ_061
    ...    @writingStatus: en cours
    Lancer le scénario nominal

Rejouer la séquence opérateur 6
    Documentation    @author: P. Durand
    ...    @writingStatus: validé
    ...    @requirements: ${exigences_cas_6}
    Couper puis rétablir la liaison    ${DELAI}
    Rejouer la séquence opérateur    ${DELAI}

Rejouer la séquence opérateur 7
    Documentation    @requirements: SSS_TOME3_REQ_091 SSS_TOME3_REQ_071
    ...    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison

Contrôler les journaux 8
    Documentation    @author: L. Petit
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME3_REQ_007
    ...    @comment: à rejouer après chaque livraison
    Vérifier l'affichage de l'IHM    ${DELAI}
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur

Vérifier l'affichage de l'IHM 9
    Documentation    @requirements: SSS_TOME3_REQ_009 SSS_TOME3_REQ_091
    ...    @author: P. Durand
    ...    @writingStatus: brouillon
    Provoquer le cas dégradé

Provoquer le cas dégradé 10
    Documentation    @author: L. Petit
    ...    @writingStatus: validé
    ...    @comment: à rejouer après chaque livraison
    ...    @requirements: ${exigences_cas_10}
    Vérifier l'affichage de l'IHM
    Rejouer la séquence opérateur    ${DELAI}
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Documentation    @author: C. Bernard
    ...    @writingStatus: relu
    ...    @requirements: SSS_TOME3_REQ_118
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Couper puis rétablir la liaison

Provoquer le cas dégradé 12
    Documentation    @requirements: ${exigences_cas_12}
    ...    @author: P. Durand
    ...    @writingStatus: en cours
    Lancer le scénario nominal    ${DELAI}
    Lancer le scénario nominal

Couper puis rétablir la liaison 13
    Documentation    @author: C. Bernard
    ...    @requirements: ${exigences_cas_13}
    ...    @writingStatus: relu
    ...    @comment: dépend du simulateur
    Vérifier l'affichage de l'IHM    ${DELAI}

Provoquer le cas dégradé 14
    Documentation    @requirements: SSS_TOME3_REQ_095
    Rejouer la séquence opérateur    ${DELAI}
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
