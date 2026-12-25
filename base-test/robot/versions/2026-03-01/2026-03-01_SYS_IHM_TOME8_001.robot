*** Settings ***
Documentation    Fiche Robot du test SYS_IHM_TOME8_001.
Library    OperatingSystem
Resource    ../commun/mots_cles.resource

*** Variables ***
${DELAI}    200 ms
${exigences_cas_1}    SSS_TOME8_REQ_112
${exigences_cas_2}    SSS_TOME8_REQ_063
${exigences_cas_5}    SSS_TOME8_REQ_013
${exigences_cas_6}    SSS_TOME8_REQ_102,SSS_TOME8_REQ_066
${base_cas_8}    SSS_TOME8_REQ_096
${exigences_cas_8}    ${base_cas_8}
${exigences_cas_9}    SSS_TOME8_REQ_084
${exigences_cas_12}    SSS_TOME8_REQ_071 SSS_TOME8_REQ_044

*** Test Cases ***
Contrôler les journaux 1
    Documentation    @requirements: ${exigences_cas_1} SSS_TOME8_REQ_094
    ...    @author: M. Moreau
    ...    @writingStatus: validé
    ...    @comment: dépend du simulateur
    Provoquer le cas dégradé
    Couper puis rétablir la liaison

Vérifier l'affichage de l'IHM 2
    Documentation    @author: M. Moreau
    ...    @requirements: ${exigences_cas_2} SSS_TOME8_REQ_059
    ...    @writingStatus: validé
    Provoquer le cas dégradé

Provoquer le cas dégradé 3
    Documentation    @author: L. Petit
    ...    @requirements: SSS_TOME8_REQ_059
    ...    @writingStatus: relu
    Rejouer la séquence opérateur
    Provoquer le cas dégradé

Contrôler les journaux 4
    Documentation    @author: J. Martin
    ...    @writingStatus: brouillon
    ...    @requirements: SSS_TOME8_REQ_002
    Lancer le scénario nominal
    Lancer le scénario nominal

Contrôler les journaux 5
    Documentation    @author: J. Martin
    ...    @requirements: ${exigences_cas_5}
    ...    @writingStatus: validé
    ...    @comment: cas limite
    Couper puis rétablir la liaison
    Couper puis rétablir la liaison

Lancer le scénario nominal 6
    Documentation    @requirements: ${exigences_cas_6}
    ...    @author: L. Petit
    ...    @writingStatus: relu
    ...    @comment: repris de la campagne V1
    Contrôler les journaux

Couper puis rétablir la liaison 7
    Documentation    @requirements: SSS_TOME8_REQ_066
    ...    @author: M. Moreau
    ...    @writingStatus: relu
    Lancer le scénario nominal
    Lancer le scénario nominal

Rejouer la séquence opérateur 8
    Documentation    @requirements: ${exigences_cas_8}
    Vérifier l'affichage de l'IHM    ${DELAI}
    Rejouer la séquence opérateur

Rejouer la séquence opérateur 9
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_9}
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Lancer le scénario nominal
    Provoquer le cas dégradé
    Couper puis rétablir la liaison    ${DELAI}

Couper puis rétablir la liaison 10
    Documentation    @requirements: SSS_TOME8_REQ_119
    ...    @author: P. Durand
    ...    @writingStatus: validé
    ...    @comment: repris de la campagne V1
    Contrôler les journaux    ${DELAI}
    Couper puis rétablir la liaison
    Contrôler les journaux

Vérifier l'affichage de l'IHM 11
    Documentation    @author: M. Moreau
    ...    @requirements: SSS_TOME8_REQ_044 SSS_TOME8_REQ_119
    ...    @writingStatus: validé
    Rejouer la séquence opérateur

Contrôler les journaux 12
    Documentation    @author: P. Durand
    ...    @requirements: ${exigences_cas_12}
    ...    @writingStatus: en cours
    ...    @comment: repris de la campagne V1
    Couper puis rétablir la liaison
    Lancer le scénario nominal

Lancer le scénario nominal 13
    Documentation    @author: C. Bernard
    ...    @writingStatus: validé
    ...    @requirements: SSS_TOME8_REQ_131
    ...    @comment: repris de la campagne V1
    Provoquer le cas dégradé
    Rejouer la séquence opérateur
    Provoquer le cas dégradé    ${DELAI}

Couper puis rétablir la liaison 14
    Documentation    @requirements: SSS_TOME8_REQ_014
    Couper puis rétablir la liaison    ${DELAI}
    Vérifier l'affichage de l'IHM

*** Keywords ***
Lancer le scénario nominal
    Log    scénario nominal
